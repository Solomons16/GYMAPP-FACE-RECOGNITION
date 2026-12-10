# -*- coding: utf-8 -*-
# Descarga el modelo face_landmarker.task (MediaPipe Tasks) a modelos/
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config

URLS = [
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
]

destino = os.path.join(config.RUTA_MODELOS, "face_landmarker.task")
os.makedirs(config.RUTA_MODELOS, exist_ok=True)

for url in URLS:
    try:
        print("Intentando:", url, flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(destino, "wb") as f:
            f.write(r.read())
        tam = os.path.getsize(destino)
        print(f"OK descargado: {destino} ({tam/1e6:.2f} MB)")
        break
    except Exception as e:
        print("Fallo:", e)
else:
    raise SystemExit("No se pudo descargar face_landmarker.task")

if os.path.getsize(destino) < 1_000_000:
    raise SystemExit("El archivo descargado es muy chico, probablemente un error")
print("DESCARGA TASK OK")
