# -*- coding: utf-8 -*-
# listar_camaras.py — lista las cámaras disponibles (índices 0..7) con resolución.
# Uso:  venv\Scripts\python.exe herramientas\listar_camaras.py
import os
import sys
import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto

print("Cámaras detectadas por OpenCV:")
for i in range(8):
    cam = cv2.VideoCapture(i)
    if not cam.isOpened():
        print(f"  índice {i}: no disponible")
        continue
    ok, frame = cam.read()
    if ok:
        h, w = frame.shape[:2]
        print(f"  índice {i}: OK  frame {w}x{h}")
    else:
        print(f"  índice {i}: abre pero no entrega frame")
    cam.release()

print("\nPara usar una cámara concreta:")
print("  venv\\Scripts\\python.exe verificar.py <índice>")
print("  venv\\Scripts\\python.exe herramientas\\prueba_camara.py <índice>")
