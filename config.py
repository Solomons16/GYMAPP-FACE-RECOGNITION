# -*- coding: utf-8 -*-
# config.py — configuración local de GYMAPP (vive en la raíz del proyecto).
# Todas las rutas se resuelven respecto a ESTE archivo (os.path), para que
# el sistema funcione igual ejecutándose desde cualquier carpeta.
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))   # raíz del proyecto

CAMARA_INDICE = 0          # índice de la cámara (ver herramientas/listar_camaras.py)
RESOLUCION = (640, 480)    # (ancho, alto) del cuadro de la cámara
SONIDO_ACTIVO = False      # sin sonidos (entorno de gimnasio con ruido)

# Motor de reconocimiento activo. Cambia a "sface" si quieres usar solo SFace.
MOTOR = "auraface"

# Umbral de similitud coseno por motor (calibrar después con datos reales).
UMBRALES = {"sface": 0.363, "auraface": 0.35}
UMBRAL = UMBRALES[MOTOR]

# Rutas del proyecto (relativas a la raíz vía os.path)
RUTA_MODELOS = os.path.join(RAIZ, "modelos")
RUTA_BD = os.path.join(RAIZ, "datos", f"gymapp_facial_{MOTOR}.db")  # una BD por motor
RUTA_CAPTURAS = os.path.join(RAIZ, "datos", "capturas")              # modo --headless de verificar.py
