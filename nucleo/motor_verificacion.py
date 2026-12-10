# -*- coding: utf-8 -*-
# motor_verificacion.py — MOTOR de la puerta: máquina de estados movida desde verificar.py
# La lógica de seguridad (umbrales, retos, anti-spoof, membresía, puerta) NO cambió.
# Expone procesar_cuadro(frame) -> info para consola (verificar.py) y web.
import os
import time
from collections import deque

import cv2
import numpy as np

import config
from nucleo.reconocimiento import (crear_modelos, detectar_rostro, embedding, giro_cabeza,
                                    buscar_persona, DetectorParpadeo)
from nucleo.repositorio import abrir_bd, registrar_acceso
from nucleo.membresia import membresia_vigente
from nucleo.puerta import abrir_puerta
from nucleo.antispoof import AntiSpoof, UMBRAL_SPOOF, asegurar_tabla_pruebas, registrar_prueba

ESPERANDO = "ESPERANDO"
VIDA = "VIDA"
RECONOCER = "RECONOCER"
RESULTADO = "RESULTADO"

TIEMPO_VIDA = 10
PAUSA_RETO = 1.0
TIEMPO_RESULTADO = 3

VERDE = (0, 200, 0)
ROJO = (0, 0, 220)
AMARILLO = (0, 220, 220)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (90, 90, 90)

RETOS = [
    ("giro izquierda", "GIRA A LA IZQUIERDA"),
    ("giro derecha",   "GIRA A LA DERECHA"),
    ("parpadea",       "PARPADEÁ"),
]
N_RETOS = len(RETOS)

GIRO_MIN = 0.40
GIRO_MAX = 0.60
FRENTE_MIN = 0.42
FRENTE_MAX = 0.58

MARGEN_GIRO = 0.12
FRAMES_RETO = 3
VENTANA_CAL = 10
FRENTE_TOL = 0.07
SUAVIZADO = 0.30
VENTANA_SPOOF = 3
VENTANA_MOV = 4
UMBRAL_MOV = 8.0
SPOOF_CONFIRM = 2

RESULTADOS = {
    "PERMITIDO":                   ("BIENVENIDO, {nombre}", "", VERDE),
    "DENEGADO_MEMBRESIA_VENCIDA":  ("ACCESO DENEGADO", "membresía vencida", ROJO),
    "DENEGADO_NO_REGISTRADO":      ("ACCESO DENEGADO", "persona no registrada", ROJO),
    "DENEGADO_SIN_PRUEBA_DE_VIDA": ("ACCESO DENEGADO", "sin prueba de vida", ROJO),
    "DENEGADO_FOTO":               ("ACCESO DENEGADO", "foto detectada", ROJO),
    "DENEGADO_VIDEO":              ("ACCESO DENEGADO", "video detectado", ROJO),
}


def log(msg):
    print(msg, flush=True)


class MotorVerificacion:
    """Máquina de estados de la puerta. La lógica es la de verificar.py, intacta."""

    def __init__(self):
        self.con = abrir_bd()
        self.detector, self.reconocedor = crear_modelos()
        self.parpadeador = DetectorParpadeo()
        self.asf = AntiSpoof()
        asegurar_tabla_pruebas(config.RUTA_BD)
        self.on_captura = None  # hook opcional: fn(frame, tag) para capturas headless
        self._iniciar_estado()

    def _iniciar_estado(self):
        self.estado = ESPERANDO
        self.inicio = time.time()
        self.paso = 0
        self.pausa_hasta = 0.0
        self.cont = 0
        self.ultimo_score = None
        self.ultimo_clase = "real"
        self.codigo_res = None
        self.nombre_res = ""
        self.pid = None
        self.g_suave = None
        self.g0 = None
        self.muestras_g0 = []
        self.frames_ok = 0
        self.cola_spoof = deque(maxlen=VENTANA_SPOOF)
        self.ref_face = None
        self.cola_mov_val = deque(maxlen=8)
        self.spoof_streak = 0
        self.guia = "Buscando rostro..."   # texto de la guía (para la interfaz)
        self.guia_color = "rojo"           # rojo | amarillo | verde
        self.ultimo_frame = None           # último cuadro limpio (espejado), para dibujar encima
        self.rostro_actual = None          # bbox [x,y,w,h] del rostro detectado (para la interfaz)
        self.sim = None                    # confianza (similitud coseno) del último reconocimiento
        self.t_respuesta = None            # tiempo de respuesta del reconocimiento (ms)

    def reiniciar(self):
        """Vuelve a ESPERANDO (POST /api/reiniciar)."""
        self._iniciar_estado()
        self.parpadeador.reiniciar()
        log("[MOTOR] reiniciado -> ESPERANDO")

    def _guardar(self, frame, tag):
        if self.on_captura:
            self.on_captura(frame, tag)

    def _ir_resultado(self, codigo, nombre=""):
        self.codigo_res = codigo
        self.nombre_res = nombre
        try:
            registrar_acceso(self.con, self.pid, codigo)
        except Exception as e:
            # un fallo de BD nunca debe detener el hilo de la cámara
            log(f"[BD] error al registrar acceso ({codigo}): {e}")
        self.estado, self.inicio = RESULTADO, time.time()
        log(f"[RESULTADO] {codigo}" + (f" ({nombre})" if nombre else ""))

    @staticmethod
    def _decidir_spoof(sm, mov):
        if float(sm[0]) >= float(sm[2]):
            return "DENEGADO_FOTO"
        if mov is None:
            return "DENEGADO_VIDEO"
        if mov >= UMBRAL_MOV:
            return "DENEGADO_VIDEO"
        return "DENEGADO_FOTO"

    def estado_dict(self):
        """Diccionario JSON-serializable con el estado actual."""
        retos = []
        for i, (nombre, _) in enumerate(RETOS):
            est = "completado" if i < self.paso else ("activo" if i == self.paso else "pendiente")
            retos.append({"nombre": nombre, "estado": est})
        if self.estado == VIDA:
            restante = max(0.0, TIEMPO_VIDA - (time.time() - self.inicio))
            progreso = self.paso / N_RETOS
        elif self.estado == RESULTADO:
            restante = max(0.0, TIEMPO_RESULTADO - (time.time() - self.inicio))
            progreso = 1.0
        else:
            restante = 0.0
            progreso = 0.0
        if self.codigo_res and self.codigo_res in RESULTADOS:
            l1, l2, _ = RESULTADOS[self.codigo_res]
            mensaje = l1.replace("{nombre}", self.nombre_res)
            if l2:
                mensaje = f"{mensaje} - {l2}"
        else:
            mensaje = {"ESPERANDO": "Esperando rostro...", "VIDA": "Prueba de vida",
                       "RECONOCER": "Mira de frente"}.get(self.estado, self.estado)
        return {
            "estado": self.estado,
            "reto_actual": self.paso,
            "reto_nombre": RETOS[self.paso][0] if self.paso < N_RETOS else None,
            "retos": retos,
            "progreso": round(progreso, 3),
            "tiempo_restante": round(restante, 1),
            "mensaje": mensaje,
            "resultado": self.codigo_res,
            "nombre": self.nombre_res or None,
            "guia": self.guia,
            "guia_color": self.guia_color,
            "anillo": round(max(0.0, min(1.0, restante / TIEMPO_VIDA)), 3) if self.estado == VIDA else 0.0,
            "rostro": self.rostro_actual,
            "sim": self.sim,
            "t_respuesta": self.t_respuesta,
            "id": self.pid,
        }

    def cerrar(self):
        self.parpadeador.cerrar()
        self.con.close()


    def procesar_cuadro(self, frame):
        """Procesa un cuadro BGR y devuelve SOLO el diccionario info.
        El cuadro limpio (espejado) queda en self.ultimo_frame para que la interfaz lo pinte.
        La lógica de estados es idéntica; aquí no se dibuja nada."""
        frame = cv2.flip(frame, 1)  # modo espejo
        self.ultimo_frame = frame
        rostro = detectar_rostro(self.detector, frame)
        self.rostro_actual = [int(v) for v in rostro[:4]] if rostro is not None else None
        ahora = time.time()

        # guía del óvalo para la página web (color según posición del rostro)
        h0, w0 = frame.shape[:2]
        if rostro is not None:
            x, y, bw, bh = [float(v) for v in rostro[:4]]
            fx, fy = x + bw / 2, y + bh / 2
            d = ((fx - w0 / 2) ** 2 + (fy - h0 / 2) ** 2) ** 0.5 / (min(w0, h0) / 2)
            tam = bw / w0
            if tam < 0.18:
                self.guia, self.guia_color = "Acércate", "rojo"
            elif tam > 0.55:
                self.guia, self.guia_color = "Aléjate", "rojo"
            elif d < 0.15:
                self.guia, self.guia_color = "Listo", "verde"
            elif d < 0.35:
                self.guia, self.guia_color = "Centra tu cara", "amarillo"
            else:
                self.guia, self.guia_color = "Centra tu cara", "rojo"
        else:
            self.guia, self.guia_color = "Buscando rostro...", "rojo"

        mov = None
        if rostro is not None:
            xm, ym, wm, hm = [int(v) for v in rostro[:4]]
            rec = frame[max(ym, 0):ym + hm, max(xm, 0):xm + wm]
            if rec.size > 0:
                cg = cv2.cvtColor(cv2.resize(rec, (80, 80)), cv2.COLOR_BGR2GRAY)
                cg = cv2.GaussianBlur(cg, (5, 5), 0)
                if self.ref_face is None:
                    self.ref_face = cg.copy()
                mov_rostro = float(np.mean(cv2.absdiff(cg, self.ref_face)))
                self.cola_mov_val.append(mov_rostro)
                mov = float(np.median(self.cola_mov_val))

        if self.estado == ESPERANDO:
            if rostro is not None:
                self.estado = VIDA
                self.inicio = ahora
                self.paso = 0
                self.pausa_hasta = 0.0
                self.ultimo_score = None
                self.ultimo_clase = "real"
                self.g_suave = None
                self.g0 = None
                self.muestras_g0 = []
                self.frames_ok = 0
                self.cola_spoof.clear()
                self.ref_face = None
                self.cola_mov_val.clear()
                self.spoof_streak = 0
                self.parpadeador.reiniciar()
                log("[VIDA] inicio de retos")
                self._guardar(frame, "VIDA_inicio")

        elif self.estado == VIDA:
            if rostro is None:
                self.estado = ESPERANDO
                log("[ESPERANDO] se perdió el rostro")
            else:
                self.cont += 1
                g_raw = giro_cabeza(rostro)
                self.g_suave = g_raw if self.g_suave is None else (1 - SUAVIZADO) * self.g_suave + SUAVIZADO * g_raw
                if len(self.muestras_g0) < VENTANA_CAL:
                    self.muestras_g0.append(g_raw)
                    self.g0 = float(np.median(self.muestras_g0))
                if self.g0 is None:
                    self.g0 = 0.5
                g = self.g_suave
                x, y, w, h = [int(v) for v in rostro[:4]]
                recorte = frame[max(y, 0):y + h, max(x, 0):x + w]
                if recorte.size > 0:
                    ear, n_parp = self.parpadeador.actualizar(cv2.resize(recorte, (256, 256)))
                else:
                    ear, n_parp = None, self.parpadeador.parpadeos
                if self.cont % 5 == 0:
                    _, scores = self.asf.clasificar(frame, rostro)
                    self.cola_spoof.append(scores)
                    sm = np.mean(self.cola_spoof, axis=0)
                    self.ultimo_score = float(sm[1])
                    if self.ultimo_score >= UMBRAL_SPOOF:
                        self.ultimo_clase = "real"
                        self.spoof_streak = 0
                    else:
                        self.ultimo_clase = "foto" if float(sm[0]) >= float(sm[2]) else "video"
                        self.spoof_streak += 1
                if self.ultimo_score is not None and self.ultimo_score < UMBRAL_SPOOF and self.spoof_streak >= SPOOF_CONFIRM:
                    sm_ult = np.mean(self.cola_spoof, axis=0)
                    codigo = self._decidir_spoof(sm_ult, mov)
                    try:
                        registrar_prueba(config.RUTA_BD, codigo, self.ultimo_score)
                    except Exception as e:
                        log(f"[BD] error en registrar_prueba: {e}")
                    mov_txt = "None" if mov is None else f"{mov:.1f}"
                    log(f"[ANTI-SPOOF] real={self.ultimo_score:.3f} mov={mov_txt} -> {codigo}")
                    self._ir_resultado(codigo)
                else:
                    en_pausa = self.pausa_hasta > ahora
                    if not en_pausa and self.paso < N_RETOS:
                        nombre_reto = RETOS[self.paso][0]
                        if nombre_reto == "giro izquierda":
                            cumplido = g < (self.g0 - MARGEN_GIRO) or g < GIRO_MIN - 0.05
                        elif nombre_reto == "giro derecha":
                            cumplido = g > (self.g0 + MARGEN_GIRO) or g > GIRO_MAX + 0.05
                        else:
                            cumplido = n_parp >= 1
                        if cumplido:
                            self.frames_ok += 1
                        else:
                            self.frames_ok = 0
                        if self.frames_ok >= FRAMES_RETO:
                            self.frames_ok = 0
                            self.paso += 1
                            self.pausa_hasta = ahora + PAUSA_RETO
                            log(f"[RETO {self.paso}/{N_RETOS}] '{nombre_reto}' ok (giro={g:.2f}, frontal={self.g0:.2f})")
                            self._guardar(frame, f"VIDA_reto{self.paso}_ok")
                            if self.paso >= N_RETOS:
                                self.estado = RECONOCER
                                log("[RECONOCER] retos completados")
                    if self.estado == VIDA and ahora - self.inicio > TIEMPO_VIDA and self.paso < N_RETOS:
                        log("[VIDA] tiempo agotado -> sin prueba de vida")
                        try:
                            registrar_prueba(config.RUTA_BD, "DENEGADO_SIN_PRUEBA_DE_VIDA", self.ultimo_score)
                        except Exception as e:
                            log(f"[BD] error en registrar_prueba: {e}")
                        self._ir_resultado("DENEGADO_SIN_PRUEBA_DE_VIDA")

        elif self.estado == RECONOCER:
            if rostro is None:
                self.estado = ESPERANDO
                log("[ESPERANDO] se perdió el rostro en RECONOCER")
            else:
                g_raw = giro_cabeza(rostro)
                self.g_suave = g_raw if self.g_suave is None else (1 - SUAVIZADO) * self.g_suave + SUAVIZADO * g_raw
                g = self.g_suave if self.g_suave is not None else g_raw
                self.cont += 1
                if self.cont % 5 == 0:
                    _, scores = self.asf.clasificar(frame, rostro)
                    self.cola_spoof.append(scores)
                    sm = np.mean(self.cola_spoof, axis=0)
                    self.ultimo_score = float(sm[1])
                    if self.ultimo_score >= UMBRAL_SPOOF:
                        self.ultimo_clase = "real"
                        self.spoof_streak = 0
                    else:
                        self.ultimo_clase = "foto" if float(sm[0]) >= float(sm[2]) else "video"
                        self.spoof_streak += 1
                if self.ultimo_score is not None and self.ultimo_score < UMBRAL_SPOOF and self.spoof_streak >= SPOOF_CONFIRM:
                    sm_ult = np.mean(self.cola_spoof, axis=0)
                    codigo = self._decidir_spoof(sm_ult, mov)
                    try:
                        registrar_prueba(config.RUTA_BD, codigo, self.ultimo_score)
                    except Exception as e:
                        log(f"[BD] error en registrar_prueba: {e}")
                    mov_txt = "None" if mov is None else f"{mov:.1f}"
                    log(f"[ANTI-SPOOF] en RECONOCER real={self.ultimo_score:.3f} mov={mov_txt} -> {codigo}")
                    self._ir_resultado(codigo)
                elif (FRENTE_MIN <= g <= FRENTE_MAX) or (self.g0 is not None and abs(g - self.g0) <= FRENTE_TOL):
                    t0 = time.perf_counter()
                    vec = embedding(self.reconocedor, frame, rostro)
                    encontrado = buscar_persona(self.con, vec)
                    self.t_respuesta = (time.perf_counter() - t0) * 1000  # ms de respuesta
                    if encontrado is None:
                        log(f"[RECONOCER] no registrado (sim máx < {config.UMBRAL})")
                        self._ir_resultado("DENEGADO_NO_REGISTRADO")
                    else:
                        pid, nombre, vence, activo, sim = encontrado
                        self.pid = pid
                        self.sim = round(float(sim), 4)  # confianza para la interfaz
                        if membresia_vigente(vence, activo):
                            log(f"[RECONOCER] PERMITIDO {nombre} sim={sim:.3f}")
                            self._ir_resultado("PERMITIDO", nombre)
                            abrir_puerta(1)  # abre la puerta 1 segundo, igual que hoy
                        else:
                            log(f"[RECONOCER] membresía vencida: {nombre}")
                            self._ir_resultado("DENEGADO_MEMBRESIA_VENCIDA")
        elif self.estado == RESULTADO:
            if not getattr(self, "_cap_res", False):
                self._guardar(frame, f"RESULTADO_{self.codigo_res}")
                self._cap_res = True
            if ahora - self.inicio > TIEMPO_RESULTADO:
                self.estado = ESPERANDO
                self.paso = 0
                self.codigo_res = None
                self._cap_res = False
                log("[ESPERANDO] listo para la siguiente persona")

        # el motor ya no dibuja nada: devuelve solo el diccionario de estado
        return self.estado_dict()
