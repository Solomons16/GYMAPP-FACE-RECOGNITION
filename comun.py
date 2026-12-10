# -*- coding: utf-8 -*-
# comun.py — lógica compartida de GYMAPP (detección, reconocimiento y base de datos)
# Solo se usa OpenCV (FaceDetectorYN / FaceRecognizerSF) + onnxruntime.
# NUNCA se guardan fotos de rostros: solo el vector (embedding) en SQLite.
import os
import sqlite3
import threading
from datetime import date, datetime

# Lock global para serializar escrituras a la BD desde varios hilos (cámara + HTTP)
_LOCK_BD = threading.Lock()

import cv2
import numpy as np
import onnxruntime as ort

# Motor de reconocimiento activo. Cambia a "sface" si quieres usar solo SFace.
MOTOR = "auraface"

# Una base de datos por motor, porque los vectores no son compatibles entre modelos.
BD = f"gymapp_facial_{MOTOR}.db"

# Umbral de similitud coseno por motor (calibrar después con datos reales).
UMBRALES = {"sface": 0.363, "auraface": 0.35}
UMBRAL = UMBRALES[MOTOR]

# Rutas de los modelos (carpeta modelos/ junto a este archivo)
CARPETA = os.path.dirname(os.path.abspath(__file__))
YUNET = os.path.join(CARPETA, "modelos", "face_detection_yunet_2023mar.onnx")
SFACE = os.path.join(CARPETA, "modelos", "face_recognition_sface_2021dec.onnx")
AURAFACE = os.path.join(CARPETA, "modelos", "auraface.onnx")


def abrir_bd():
    """Abre (o crea) la base de datos SQLite y devuelve la conexión.
    check_same_thread=False: la conexión se comparte entre el hilo de cámara y el del servidor HTTP."""
    con = sqlite3.connect(BD, check_same_thread=False)
    con.execute("""CREATE TABLE IF NOT EXISTS personas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        embedding BLOB NOT NULL,
        vence TEXT NOT NULL,
        activo INTEGER NOT NULL DEFAULT 1)""")
    con.execute("""CREATE TABLE IF NOT EXISTS accesos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        persona_id INTEGER,
        fecha TEXT NOT NULL,
        resultado TEXT NOT NULL)""")
    con.commit()
    return con


class ReconocedorAuraFace:
    """Reconocedor AuraFace con onnxruntime; usa SFace solo para alinear el rostro."""

    def __init__(self, alineador_sface, ruta_onnx):
        self.alineador = alineador_sface  # instancia de cv2.FaceRecognizerSF (alineación)
        self.sesion = ort.InferenceSession(ruta_onnx, providers=["CPUExecutionProvider"])
        self.entrada = self.sesion.get_inputs()[0].name  # nombre del input del modelo

    def alignCrop(self, frame, rostro):
        """Alinea y recorta el rostro a 112x112 usando SFace."""
        return self.alineador.alignCrop(frame, rostro)

    def feature(self, alineado):
        """Devuelve el vector (embedding) del rostro ya alineado."""
        img = cv2.cvtColor(alineado, cv2.COLOR_BGR2RGB)   # BGR -> RGB
        img = img.astype(np.float32)
        img = (img - 127.5) / 127.5                       # normaliza a [-1, 1]
        img = img.transpose(2, 0, 1)[np.newaxis, ...]     # HWC -> NCHW (1, 3, 112, 112)
        salida = self.sesion.run(None, {self.entrada: img})[0]
        return salida[0].astype(np.float32)              # vector de 512 floats


def crear_modelos():
    """Carga el detector YuNet y el reconocedor según MOTOR. Devuelve (detector, reconocedor)."""
    for ruta in (YUNET, SFACE) + ((AURAFACE,) if MOTOR == "auraface" else ()):
        if not os.path.exists(ruta):
            raise FileNotFoundError(f"Falta el modelo: {ruta}")
    # Detector de rostros YuNet (entrada 320x320, score 0.85, nms 0.3, top 5000)
    detector = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.85, 0.3, 5000)
    if MOTOR == "sface":
        reconocedor = cv2.FaceRecognizerSF.create(SFACE, "")
    else:
        # SFace se usa solo como alineador; el embedding lo saca AuraFace
        alineador = cv2.FaceRecognizerSF.create(SFACE, "")
        reconocedor = ReconocedorAuraFace(alineador, AURAFACE)
    return detector, reconocedor



def detectar_rostro(detector, frame):
    """Devuelve la fila (15 valores) del rostro más grande del frame, o None."""
    h, w = frame.shape[:2]
    detector.setInputSize((w, h))  # YuNet trabaja a resolución del frame
    _, rostros = detector.detect(frame)
    if rostros is None or len(rostros) == 0:
        return None
    # El más grande por área del rectángulo (x, y, w, h): fila de 15 valores
    return max(rostros, key=lambda r: r[2] * r[3])


def embedding(reconocedor, frame, rostro):
    """Alinea el rostro, saca el vector y lo normaliza a norma 1 (float32)."""
    alineado = reconocedor.alignCrop(frame, rostro)
    vec = reconocedor.feature(alineado).astype(np.float32)
    norma = float(np.linalg.norm(vec))
    if norma > 0:
        vec = vec / norma
    return vec.astype(np.float32)


def giro_cabeza(rostro):
    """Posición relativa de la nariz entre los dos ojos (0.5 = de frente).
    rostro[4:6] = ojo derecho, rostro[6:8] = ojo izquierdo, rostro[8:10] = nariz."""
    ojo_der = rostro[4:6]
    ojo_izq = rostro[6:8]
    nariz = rostro[8:10]
    distancia = float(ojo_izq[0] - ojo_der[0])
    if distancia == 0:
        return 0.5
    return float((nariz[0] - ojo_der[0]) / distancia)


def buscar_persona(con, vector):
    """Similitud coseno del vector contra todas las personas de la BD.
    Devuelve (id, nombre, vence, activo, similitud) o None si no supera el umbral."""
    v = np.asarray(vector, dtype=np.float32)
    mejor = None
    for pid, nombre, blob, vence, activo in con.execute(
            "SELECT id, nombre, embedding, vence, activo FROM personas"):
        emb = np.frombuffer(blob, dtype=np.float32)
        if emb.shape != v.shape:  # vector de otro motor (otra BD)
            continue
        sim = float(np.dot(v, emb) / (np.linalg.norm(v) * np.linalg.norm(emb) + 1e-9))
        if mejor is None or sim > mejor[4]:
            mejor = (pid, nombre, vence, activo, sim)
    if mejor is not None and mejor[4] >= UMBRAL:
        return mejor
    return None


def membresia_vigente(vence, activo):
    """True si la persona está activa y su membresía no ha vencido (fecha >= hoy)."""
    if not activo:
        return False
    try:
        return date.fromisoformat(vence) >= date.today()
    except (ValueError, TypeError):
        return False


def registrar_acceso(con, persona_id, resultado):
    """Guarda un evento de acceso en la tabla accesos (seguro entre hilos)."""
    with _LOCK_BD:
        con.execute(
            "INSERT INTO accesos (persona_id, fecha, resultado) VALUES (?, ?, ?)",
            (persona_id, datetime.now().isoformat(timespec="seconds"), resultado))
        con.commit()


# ---------------------------------------------------------------------------
# Detector de parpadeo (prueba de vida ANTI-FOTO / anti-pantalla).
# Usa MediaPipe FaceLandmarker (modelo face_landmarker.task) y mide el EAR
# (Eye Aspect Ratio) de ambos ojos: si el EAR baja de golpe y vuelve, hubo
# un parpadeo real. Una foto o una pantalla estática no parpadea.
# ---------------------------------------------------------------------------
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks_python
from mediapipe.tasks.python import vision as mp_vision

FACE_LANDMARKER = os.path.join(CARPETA, "modelos", "face_landmarker.task")

# Landmarks de párpados (FaceLandmarker, 478 puntos), 4 por ojo:
# [canto externo, párpado superior, párpado inferior, canto interno]
OJO_DER = [33, 159, 145, 133]    # ojo derecho de la persona
OJO_IZQ = [263, 386, 374, 362]   # ojo izquierdo de la persona

UMBRAL_EAR = 0.18     # ojo cerrado si el EAR baja de esto
UMBRAL_BLINK = 0.5    # o si el blendshape eyeBlink supera esto (0=abierto, 1=cerrado)
FRAMES_CERRADO = 2    # frames seguidos con ojo cerrado para confirmar el parpadeo


def ear(puntos4):
    """EAR simple de un ojo con 4 puntos [ext, sup, inf, int]: |sup-inf| / |ext-int|.
    Ojo abierto ~0.25-0.45; ojo cerrado ~0.0-0.1."""
    p = np.asarray(puntos4, dtype=np.float32)
    horizontal = np.linalg.norm(p[0] - p[3])
    if horizontal == 0:
        return 0.0
    return float(np.linalg.norm(p[1] - p[2]) / horizontal)


class DetectorParpadeo:
    """Detecta parpadeos reales con MediaPipe FaceLandmarker (anti foto/pantalla)."""

    def __init__(self, umbral_ear=UMBRAL_EAR, frames_cerrado=FRAMES_CERRADO):
        if not os.path.exists(FACE_LANDMARKER):
            raise FileNotFoundError(f"Falta el modelo: {FACE_LANDMARKER}")
        self.umbral = umbral_ear
        self.frames_cerrado = frames_cerrado
        base = mp_tasks_python.BaseOptions(model_asset_path=FACE_LANDMARKER)
        opciones = mp_vision.FaceLandmarkerOptions(
            base_options=base, running_mode=mp_vision.RunningMode.IMAGE, num_faces=1,
            output_face_blendshapes=True)
        self.landmarker = mp_vision.FaceLandmarker.create_from_options(opciones)
        self.parpadeos = 0      # parpadeos detectados desde el último reinicio
        self._cerrado = 0       # frames seguidos con el ojo cerrado
        self.ear_actual = None
        self.blink_actual = None

    def reiniciar(self):
        """Pone a cero el contador (llamar al entrar a la prueba de vida)."""
        self.parpadeos = 0
        self._cerrado = 0
        self.ear_actual = None
        self.blink_actual = None

    def actualizar(self, frame_bgr):
        """Procesa un frame BGR y devuelve (ear_actual, parpadeos_totales)."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        res = self.landmarker.detect(imagen)
        if not res.face_landmarks:
            self._cerrado = 0
            return None, self.parpadeos
        lm = res.face_landmarks[0]
        h, w = frame_bgr.shape[:2]

        def pts(idxs):
            return [(lm[i].x * w, lm[i].y * h) for i in idxs]

        e = (ear(pts(OJO_DER)) + ear(pts(OJO_IZQ))) / 2.0
        self.ear_actual = e
        blink = None
        if res.face_blendshapes:
            scores = {c.category_name: c.score for c in res.face_blendshapes[0]}
            blink = (scores.get("eyeBlinkLeft", 0.0) + scores.get("eyeBlinkRight", 0.0)) / 2.0
            self.blink_actual = blink
        # Ojo cerrado si el EAR cae O el blendshape de parpadeo sube
        cerrado = (e < self.umbral) or (blink is not None and blink > UMBRAL_BLINK)
        if cerrado:
            self._cerrado += 1
        else:
            if self._cerrado >= self.frames_cerrado:
                self.parpadeos += 1  # se cerró y volvió a abrir -> parpadeo real
            self._cerrado = 0
        return e, self.parpadeos

    def cerrar(self):
        self.landmarker.close()
