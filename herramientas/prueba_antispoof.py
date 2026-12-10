# -*- coding: utf-8 -*-
# Prueba del anti-spoof MiniFASNetV2: scores sobre foto (lena), cara pública y webcam en vivo.
# Ejecutar desde la RAÍZ:  venv\Scripts\python.exe herramientas\prueba_antispoof.py
import os
import sys
import time
import urllib.request

import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config
from nucleo.antispoof import AntiSpoof, UMBRAL_SPOOF


def descarga(url, p):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r, open(p, "wb") as f:
        f.write(r.read())


asf = AntiSpoof()
det = cv2.FaceDetectorYN.create(os.path.join(config.RUTA_MODELOS, "face_detection_yunet_2023mar.onnx"),
                                "", (320, 320), 0.85, 0.3, 5000)


def probar_imagen(ruta, nombre):
    img = cv2.imread(ruta)
    if img is None:
        print(nombre, ": no se pudo leer la imagen")
        return
    h, w = img.shape[:2]
    det.setInputSize((w, h))
    _, rs = det.detect(img)
    if rs is None or len(rs) == 0:
        print(nombre, ": sin rostro detectado")
        return
    r = max(rs, key=lambda x: x[2] * x[3])  # fila de 15 valores
    s = asf.scores(img, r)
    print(f"{nombre}: scores[0,1,2]={[round(float(v), 3) for v in s]} -> real(indice 1)={float(s[1]):.3f} (umbral {UMBRAL_SPOOF})")


descarga("https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/lena.jpg", "_lena.jpg")
descarga("https://randomuser.me/api/portraits/women/0.jpg", "_cara.jpg")
probar_imagen("_lena.jpg", "lena.jpg (foto -> deberia ser SPOOF)")
probar_imagen("_cara.jpg", "cara frontal publica (foto)")
for f in ["_lena.jpg", "_cara.jpg"]:
    if os.path.exists(f):
        os.remove(f)

# Webcam en vivo 8 s: promedio de score_real cuando hay rostro
cam = cv2.VideoCapture(0)
if cam.isOpened():
    print("webcam 8 s: midiendo score_real en vivo (pon tu cara frente a la camara)...")
    t0 = time.time()
    vals = []
    while time.time() - t0 < 8:
        ok, frame = cam.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        det.setInputSize((w, h))
        _, rs = det.detect(frame)
        if rs is not None and len(rs) > 0:
            r = max(rs, key=lambda x: x[2] * x[3])  # fila de 15 valores
            vals.append(asf.score_real(frame, r))
        cv2.waitKey(1)
    cam.release()
    if vals:
        print(f"webcam EN VIVO: {len(vals)} muestras | score_real medio={sum(vals)/len(vals):.3f} max={max(vals):.3f} min={min(vals):.3f}")
    else:
        print("webcam: no se detectó rostro en 8 s (normal si no hay nadie delante)")
else:
    print("sin webcam (índice 0)")
print("PRUEBA ANTISPOOF OK")
