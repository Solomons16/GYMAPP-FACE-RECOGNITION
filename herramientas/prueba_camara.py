# -*- coding: utf-8 -*-
# prueba_camara.py — abre la webcam, detecta rostro con YuNet y calcula el vector
# con SFace (128) y AuraFace (512), mostrando en pantalla la dimensión y los
# tiempos de cada cálculo por cuadro. Q para salir.
import os
import sys
import time

import cv2
import numpy as np
import onnxruntime as ort

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config


def imagen_prueba():
    """Imagen con rostro para el benchmark: si hay una foto local en la raíz la usa;
    si no, descarga una pública temporal (se borra al final)."""
    cand = os.path.join(config.RAIZ, "salomon.jpeg")
    if os.path.exists(cand):
        return cv2.imread(cand)
    import urllib.request
    tmp = os.path.join(config.RAIZ, "_lena_tmp.jpg")
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/lena.jpg",
        tmp)
    return cv2.imread(tmp)

YUNET = os.path.join(config.RUTA_MODELOS, "face_detection_yunet_2023mar.onnx")
SFACE = os.path.join(config.RUTA_MODELOS, "face_recognition_sface_2021dec.onnx")
AURA = os.path.join(config.RUTA_MODELOS, "auraface.onnx")

det = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.85, 0.3, 5000)
sf = cv2.FaceRecognizerSF.create(SFACE, "")
ses = ort.InferenceSession(AURA, providers=["CPUExecutionProvider"])
entrada = ses.get_inputs()[0].name


def aura_feature(alineado):
    """Mismo preprocesado que nucleo.reconocimiento.ReconocedorAuraFace.feature."""
    img = cv2.cvtColor(alineado, cv2.COLOR_BGR2RGB).astype(np.float32)
    img = (img - 127.5) / 127.5
    img = img.transpose(2, 0, 1)[np.newaxis, ...]
    return ses.run(None, {entrada: img})[0][0]


# Benchmark con una cara real para medir tiempos de embedding
img0 = imagen_prueba()
if img0 is not None:
    det.setInputSize((img0.shape[1], img0.shape[0]))
    _, rs = det.detect(img0)
    if rs is not None and len(rs) > 0:
        rostro = max(rs, key=lambda r: r[2] * r[3])  # fila de 15 valores
        t0 = time.time(); al = sf.alignCrop(img0, rostro); t1 = time.time()
        f1 = sf.feature(al); t2 = time.time()
        f2 = aura_feature(al); t3 = time.time()
        print(f"BENCHMARK salomon.jpeg: alignCrop={1000*(t1-t0):.1f} ms | "
              f"SFace {f1.size}-d = {1000*(t2-t1):.1f} ms | "
              f"AuraFace {f2.shape[0]}-d = {1000*(t3-t2):.1f} ms")

fuente = sys.argv[1] if len(sys.argv) > 1 else 0  # 0 = webcam; o ruta de video/foto
if str(fuente).isdigit():
    fuente = int(fuente)
cam = cv2.VideoCapture(fuente)
if not cam.isOpened():
    print(f"ERROR: no se pudo abrir la fuente de video: {fuente}")
else:
    print(f"Fuente abierta: {fuente}. Q para salir.")
    cont = 0
    while True:
        ok, frame = cam.read()
        if not ok:
            print("ERROR: no se leyó frame")
            break
        h, w = frame.shape[:2]
        t0 = time.time()
        det.setInputSize((w, h))
        _, rostros = det.detect(frame)
        t_det = (time.time() - t0) * 1000
        msg = f"YuNet: {t_det:.1f} ms | sin rostro"
        if rostros is not None and len(rostros) > 0:
            r = max(rostros, key=lambda x: x[2] * x[3])  # fila de 15 valores
            x, y, bw, bh = [int(v) for v in r[:4]]
            cv2.rectangle(frame, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
            t0 = time.time()
            al = sf.alignCrop(frame, r)
            f1 = sf.feature(al)
            t1 = time.time()
            f2 = aura_feature(al)
            t2 = time.time()
            msg = (f"YuNet {t_det:.0f} ms | SFace {f1.size}-d {1000*(t1-t0):.1f} ms | "
                   f"AuraFace {f2.shape[0]}-d {1000*(t2-t1):.1f} ms")
        cont += 1
        if cont % 5 == 0:
            print("frame", cont, ":", msg, flush=True)
        cv2.putText(frame, msg, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        cv2.imshow("GYMAPP - prueba_camara (Q sale)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cam.release()
    cv2.destroyAllWindows()
_tmp = os.path.join(config.RAIZ, "_lena_tmp.jpg")
if os.path.exists(_tmp):
    os.remove(_tmp)
print("fin prueba_camara")
