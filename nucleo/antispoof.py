# -*- coding: utf-8 -*-
# antispoof.py — anti-spoofing pasivo con MiniFASNetV2 (Silent-Face-Anti-Spoofing, Apache-2.0)
# Modelo: modelos/anti_spoof/minifasnet_v2.onnx (garciafido, sha256 verificado)
# Entrada: [1,3,80,80] NCHW, BGR, float32 en rango [0..255] (SIN dividir entre 255).
#   ¡OJO! El modelo espera píxeles crudos 0-255, no normalizados a 0-1.
# Salida: (1,3) -> índice 1 = "real" (viva); 0 = impresa, 2 = replay de pantalla.
#   Orden confirmado por test.py de Minivision (`if label == 1: Real Face`)
#   y por implementaciones que funcionan (UpTeams/face-recognition).
import os
import sqlite3
from datetime import datetime

import cv2
import numpy as np
import onnxruntime as ort

import config  # la raíz del proyecto está en sys.path al ejecutar desde la raíz
MODELO = os.path.join(config.RUTA_MODELOS, "anti_spoof", "minifasnet_v2.onnx")
UMBRAL_SPOOF = 0.5      # puntaje mínimo de "real" (índice 1) para pasar; 0.5 según impl. referencia
ESCALA_RECORTE = 2.7    # margen alrededor del rectángulo de YuNet (escala 2.7 según Minivision)
TAM = 80                # el modelo espera 80x80


class AntiSpoof:
    def __init__(self, ruta=MODELO):
        self.sesion = ort.InferenceSession(ruta, providers=["CPUExecutionProvider"])
        self.entrada = self.sesion.get_inputs()[0].name

    def recortar_cara(self, frame, rostro):
        """Recorte cuadrado alrededor del rectángulo de YuNet con escala 2.7, a 80x80."""
        x, y, w, h = [float(v) for v in rostro[:4]]
        cx, cy = x + w / 2.0, y + h / 2.0
        lado = max(w, h) * ESCALA_RECORTE / 2.0
        x0 = int(max(0, cx - lado))
        y0 = int(max(0, cy - lado))
        x1 = int(min(frame.shape[1], cx + lado))
        y1 = int(min(frame.shape[0], cy + lado))
        recorte = frame[y0:y1, x0:x1]
        return cv2.resize(recorte, (TAM, TAM))

    def scores(self, frame, rostro):
        """Devuelve los 3 scores softmax [0,1,2]; el índice 1 es 'real' (viva)."""
        crop = self.recortar_cara(frame, rostro)
        img = crop.astype(np.float32)                  # BGR, rango [0..255] ¡SIN dividir!
        img = img.transpose(2, 0, 1)[np.newaxis, ...]  # HWC -> NCHW (1,3,80,80)
        sal = self.sesion.run(None, {self.entrada: img})[0][0]
        e = np.exp(sal - sal.max())
        sm = e / e.sum()
        return sm.astype(np.float32)

    def score_real(self, frame, rostro):
        """Puntaje de 'real' (índice 1). Alto (>0.5) = persona viva; bajo = foto/pantalla."""
        return float(self.scores(frame, rostro)[1])

    def clasificar(self, frame, rostro):
        """Clasifica el rostro: 'real', 'foto' (impresa, índice 0) o 'video' (replay, índice 2).
        Devuelve (clase, scores). Si score_real >= UMBRAL_SPOOF -> 'real'.
        Si es spoof, decide foto vs video comparando las DOS clases spoof (s[0] vs s[2]),
        no el argmax global (que podría ser el índice 1)."""
        s = self.scores(frame, rostro)
        if float(s[1]) >= UMBRAL_SPOOF:
            return "real", s
        return ("foto" if float(s[0]) >= float(s[2]) else "video"), s


def asegurar_tabla_pruebas(bd_path):
    """Crea la tabla pruebas_vida si no existe (no toca el resto del nucleo)."""
    con = sqlite3.connect(bd_path)
    con.execute("""CREATE TABLE IF NOT EXISTS pruebas_vida (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        resultado TEXT NOT NULL,
        score_real REAL)""")
    con.commit()
    con.close()


def registrar_prueba(bd_path, resultado, score_real):
    """Guarda un intento de prueba de vida con su puntaje."""
    con = sqlite3.connect(bd_path)
    con.execute("INSERT INTO pruebas_vida (fecha, resultado, score_real) VALUES (?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), resultado, score_real))
    con.commit()
    con.close()


def es_vivo(frame, rostro, umbral=UMBRAL_SPOOF):
    """Atajo: devuelve (es_vivo, score_real, scores_completos)."""
    asf = AntiSpoof()
    s = asf.scores(frame, rostro)
    return float(s[1]) >= umbral, float(s[1]), s


def clasificar_frame(frame, rostro):
    """Atajo estático: clasifica un frame como 'real', 'foto' o 'video'.
    Devuelve (clase, scores_completos)."""
    asf = AntiSpoof()
    return asf.clasificar(frame, rostro)
