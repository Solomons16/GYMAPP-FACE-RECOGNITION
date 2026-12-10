# -*- coding: utf-8 -*-
# Verifica que las librerías se importan y muestra sus versiones.
import os
import sys
import importlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto

for nombre in ["cv2", "numpy", "onnxruntime", "mediapipe", "huggingface_hub"]:
    try:
        m = importlib.import_module(nombre)
        print(f"{nombre:18s} {getattr(m, '__version__', 'sin __version__')}")
    except Exception as e:
        print(f"{nombre:18s} ERROR AL IMPORTAR: {type(e).__name__}: {e}")

import cv2
print("cv2.FaceDetectorYN   :", hasattr(cv2, "FaceDetectorYN"))
print("cv2.FaceRecognizerSF :", hasattr(cv2, "FaceRecognizerSF"))
