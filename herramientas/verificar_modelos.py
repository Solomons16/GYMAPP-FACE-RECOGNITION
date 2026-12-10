# -*- coding: utf-8 -*-
# verificar_modelos.py — verifica que los modelos de GYMAPP existen, cargan y responden.
# Muestra [OK]/[FALLO] por punto. NO modifica comun/registrar/verificar/puerta.
import os
import sys
import time

# Log opcional a archivo UTF-8 (evita problemas de consola): --log ruta
if "--log" in sys.argv:
    i = sys.argv.index("--log")
    _l = open(sys.argv[i + 1], "w", encoding="utf-8")
    class _T:
        def write(self, s): sys.__stdout__.write(s); _l.write(s); _l.flush()
        def flush(self): sys.__stdout__.flush(); _l.flush()
    sys.stdout = _T()
    del sys.argv[i:i + 2]

import cv2
import numpy as np
import onnxruntime as ort

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config

M = config.RUTA_MODELOS  # carpeta modelos/ de la raíz del proyecto
YUNET = os.path.join(M, "face_detection_yunet_2023mar.onnx")
SFACE = os.path.join(M, "face_recognition_sface_2021dec.onnx")
AURA = os.path.join(M, "auraface.onnx")
TASK = os.path.join(M, "face_landmarker.task")
ANTISPOOF_TFLITE = os.path.join(M, "anti_spoof", "silentface.tflite")
ANTISPOOF_ONNX = os.path.join(M, "anti_spoof", "minifasnet_v2.onnx")


def imagen_prueba():
    """Imagen con rostro para las pruebas: salomon.jpeg si existe en la raíz;
    si no (datos biométricos fuera de la carpeta), descarga una pública temporal."""
    ruta_local = os.path.join(config.RAIZ, "salomon.jpeg")
    if os.path.exists(ruta_local):
        return cv2.imread(ruta_local)
    import urllib.request
    tmp = os.path.join(config.RAIZ, "_lena_tmp.jpg")
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/lena.jpg",
        tmp)
    return cv2.imread(tmp)

resultados = []


def check(nombre, ok, detalle=""):
    resultados.append((nombre, bool(ok)))
    print(f"[{'OK' if ok else 'FALLO'}] {nombre}" + (f"  -> {detalle}" if detalle else ""))


# a) YuNet: carga + detect sobre imagen sintética 640x480 (sin cara -> None, sin error)
try:
    det = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.85, 0.3, 5000)
    img = np.zeros((480, 640, 3), np.uint8)
    det.setInputSize((640, 480))
    _, r = det.detect(img)
    check("a) YuNet FaceDetectorYN.create + detect(640x480)", True,
          f"rostros devueltos = {0 if r is None else len(r)} (esperado 0, sin cara)")
except Exception as e:
    check("a) YuNet", False, repr(e))

# b) SFace: alignCrop + feature sobre cara real (salomon.jpeg) -> vector 128
try:
    sf = cv2.FaceRecognizerSF.create(SFACE, "")
    img = imagen_prueba()
    det2 = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.85, 0.3, 5000)
    h, w = img.shape[:2]
    det2.setInputSize((w, h))
    _, rostros = det2.detect(img)
    assert rostros is not None and len(rostros) > 0, "no se detectó cara en salomon.jpeg"
    rostro = max(rostros, key=lambda r: r[2] * r[3])  # fila de 15 valores
    al = sf.alignCrop(img, rostro)      # alineado 112x112
    feat = sf.feature(al)               # vector
    check("b) SFace alignCrop+feature (cara real)", al.shape == (112, 112, 3) and feat.size == 128,
          f"alineado={al.shape}, vector shape={feat.shape} = {feat.size} valores (esperado 128)")
except Exception as e:
    check("b) SFace", False, repr(e))

# c) AuraFace: sesión onnxruntime CPU + inferencia con ceros (1,3,112,112) -> 512
try:
    ses = ort.InferenceSession(AURA, providers=["CPUExecutionProvider"])
    inp = ses.get_inputs()[0]
    out = ses.get_outputs()[0]
    x = np.zeros((1, 3, 112, 112), np.float32)
    t0 = time.time()
    y = ses.run(None, {inp.name: x})[0]
    ms = (time.time() - t0) * 1000
    check("c) AuraFace InferenceSession(CPU)", y.shape[-1] == 512,
          f"entrada {inp.name}{inp.shape} | salida {out.name}{out.shape} = {y.shape[-1]} valores | ceros: {ms:.1f} ms")
except Exception as e:
    check("c) AuraFace", False, repr(e))

# d) MediaPipe: usa la API disponible en la versión instalada
try:
    import mediapipe as mp
    ver = mp.__version__
    img = imagen_prueba()
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    if hasattr(mp, "solutions"):  # API legacy (mediapipe < 1.0)
        fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1)
        res = fm.process(rgb)
        n = len(res.multi_face_landmarks[0].landmark) if res.multi_face_landmarks else 0
        fm.close()
        check("d) MediaPipe FaceMesh (mp.solutions)", n == 478, f"mediapipe {ver}, landmarks={n}")
    else:  # mediapipe >= 1.0: Tasks API con face_landmarker.task
        from mediapipe.tasks import python as mp_py
        from mediapipe.tasks.python import vision as mp_vis
        base = mp_py.BaseOptions(model_asset_path=TASK)
        lm = mp_vis.FaceLandmarker.create_from_options(mp_vis.FaceLandmarkerOptions(
            base_options=base, running_mode=mp_vis.RunningMode.IMAGE, num_faces=1))
        res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
        n = len(res.face_landmarks[0]) if res.face_landmarks else 0
        lm.close()
        check("d) MediaPipe FaceLandmarker (tasks API)", n == 478,
              f"mediapipe {ver} (sin mp.solutions; uso tasks+face_landmarker.task), landmarks={n}")
except Exception as e:
    check("d) MediaPipe", False, repr(e))

# e) Anti-spoofing en modelos/anti_spoof/
# NOTA CRÍTICA: el modelo espera BGR float32 en [0..255] SIN dividir entre 255.
# Índice de salida 1 = "real/viva" (confirmado por test.py de Minivision y UpTeams/face-recognition).
try:
    if not (os.path.exists(ANTISPOOF_TFLITE) or os.path.exists(ANTISPOOF_ONNX)):
        check("e) anti_spoof en modelos/anti_spoof/", False, "no existe")
    else:
        if os.path.exists(ANTISPOOF_ONNX):
            s2 = ort.InferenceSession(ANTISPOOF_ONNX, providers=["CPUExecutionProvider"])
            i2 = s2.get_inputs()[0]
            forma = [d if isinstance(d, int) else 1 for d in i2.shape]
            # Prueba con valores 0-255 (rango correcto), no con ceros normalizados
            prueba = np.random.randint(0, 256, forma).astype(np.float32)
            y2 = s2.run(None, {i2.name: prueba})[0]
            e = np.exp(y2[0] - y2[0].max())
            sm = e / e.sum()
            check("e) anti-spoof ONNX minifasnet_v2 (BGR 0-255, índice 1=real)", True,
                  f"entrada={i2.shape} salida={y2.shape} softmax_ejemplo={sm.round(3).tolist()} (índice 1 = viva)")
        else:
            t = os.path.getsize(ANTISPOOF_TFLITE)
            check("e) anti-spoof silentface.tflite (apache-2.0)", True,
                  f"{t/1024:.0f} KB, formato LiteRT/tflite (requiere tflite-runtime, no onnxruntime)")
except Exception as e:
    check("e) anti_spoof", False, repr(e))

_tmp = os.path.join(config.RAIZ, "_lena_tmp.jpg")
if os.path.exists(_tmp):  # limpia la imagen pública temporal de prueba
    os.remove(_tmp)

print("\n=== RESUMEN ===")
for n, ok in resultados:
    print(f"  [{'OK' if ok else 'FALLO'}] {n}")
print("TODO OK" if all(ok for _, ok in resultados) else "*** HAY FALLOS ***")
