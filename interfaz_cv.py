# -*- coding: utf-8 -*-
# interfaz_cv.py — ventana OpenCV de verificar.py (paneles laterales + barra inferior).
# Solo cv2 (sin Pillow). Colores como constantes BGR al inicio.
# Esquema de colores por proceso: gris = en proceso, verde = éxito, rojo = fallo.
import os
import time
from datetime import datetime

import cv2

# ---------- Colores (BGR) ----------
FONDO = (13, 17, 23)
CIAN = (255, 200, 60)       # acento (guía del rostro)
BORDE = (255, 200, 60)      # AZUL (BGR): bordes de TODOS los recuadros
VERDE = (80, 220, 100)      # éxito
ROJO = (70, 70, 235)        # fallo
GRIS = (120, 130, 140)      # en proceso / sin estado definido
BLANCO = (235, 240, 245)
AMARILLO = (0, 210, 255)
PANEL_ALPHA = 0.72

# Fuente: freetype si existe, si no Hershey
_FT = None
try:
    if hasattr(cv2, "freetype"):
        _FT = cv2.freetype.createFreeType2()
        _FT.loadFontData(r"C:\Windows\Fonts\arial.ttf", 0)
except Exception:
    _FT = None

_T0 = None  # instante del primer cuadro (para saber si el sistema aún arranca)


def texto(frame, txt, x, y, pix, color, grosor=2):
    if _FT is not None:
        _FT.putText(frame, str(txt), (int(x), int(y)), int(pix), color, grosor, cv2.LINE_AA)
    else:
        cv2.putText(frame, str(txt), (int(x), int(y)), cv2.FONT_HERSHEY_SIMPLEX,
                    pix / 40.0, color, grosor, cv2.LINE_AA)


def panel(frame, x, y, w, h, titulo=None):
    """Recuadro oscuro semitransparente (addWeighted solo sobre el recorte) con borde BORDE (azul)."""
    w = max(20, int(w)); h = max(20, int(h))
    roi = frame[y:y + h, x:x + w]
    overlay = roi.copy()
    cv2.rectangle(overlay, (0, 0), (w - 1, h - 1), FONDO, -1)
    cv2.addWeighted(overlay, PANEL_ALPHA, roi, 1 - PANEL_ALPHA, 0, roi)
    cv2.rectangle(frame, (x, y), (x + w - 1, y + h - 1), BORDE, 1, cv2.LINE_AA)
    if titulo:
        texto(frame, titulo, x + 10, y + 20, 14, CIAN, 2)


def punto(frame, x, y, color, r=5):
    cv2.circle(frame, (x, y), r, color, -1, cv2.LINE_AA)


def marca_check(frame, x, y, color, s=12, g=3):
    cv2.line(frame, (x, y), (x + int(s * 0.4), y + int(s * 0.5)), color, g, cv2.LINE_AA)
    cv2.line(frame, (x + int(s * 0.4), y + int(s * 0.5)), (x + s, y - int(s * 0.6)), color, g, cv2.LINE_AA)


def marca_x(frame, x, y, color, s=12, g=3):
    cv2.line(frame, (x, y), (x + s, y + s), color, g, cv2.LINE_AA)
    cv2.line(frame, (x + s, y), (x, y + s), color, g, cv2.LINE_AA)


def corchetes(frame, x, y, w, h, color, grosor=3, brazo=18):
    for cx, cy, dx, dy in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]:
        cv2.line(frame, (cx, cy), (cx + dx * brazo, cy), color, grosor, cv2.LINE_AA)
        cv2.line(frame, (cx, cy), (cx, cy + dy * brazo), color, grosor, cv2.LINE_AA)


def anillo(frame, cx, cy, radio, frac, color=CIAN):
    cv2.ellipse(frame, (cx, cy), (radio, radio), 0, 0, 360, GRIS, 2, cv2.LINE_AA)
    if frac > 0:
        cv2.ellipse(frame, (cx, cy), (radio, radio), 0, -90, -90 + int(360 * frac), color, 4, cv2.LINE_AA)


def dibujar(frame, info):
    """Ventana completa: video de fondo + corchetes/anillo en el rostro + paneles laterales.
    Colores por proceso: gris = en proceso, verde = éxito, rojo = fallo."""
    global _T0
    if _T0 is None:
        _T0 = time.time()
    arrancando = (time.time() - _T0) < 1.5  # gris mientras el sistema abre

    h, w = frame.shape[:2]
    estado = info.get("estado", "ESPERANDO")
    resultado = info.get("resultado")
    rostro = info.get("rostro")

    # ---- centro: corchetes + anillo (cian en proceso) ----
    if rostro:
        x, y, bw, bh = rostro
        corchetes(frame, x - 8, y - 8, bw + 16, bh + 16, CIAN)
        cx, cy = x + bw // 2, y + bh // 2
        radio = int(max(bw, bh) * 0.75) + 14
        frac = info.get("anillo", 0.0) if estado == "VIDA" else 0.0
        anillo(frame, cx, cy, radio, frac)
        texto(frame, info.get("guia", ""), cx - 55, max(92, y - 14), 17, CIAN, 2)
    else:
        anillo(frame, w // 2, h // 2, 60, 0.0)

    # ---- chip central arriba: estado (gris/verderojo según resultado) ----
    pw = min(430, w - 32)
    if resultado == "PERMITIDO":
        chip_color = VERDE
    elif resultado:
        chip_color = ROJO
    else:
        chip_color = GRIS
    panel(frame, (w - pw) // 2, 14, pw, 64, None)
    texto(frame, estado, (w - pw) // 2 + 14, 40, 24, chip_color, 2)
    texto(frame, info.get("mensaje", ""), (w - pw) // 2 + 14, 66, 18, BLANCO, 2)

    # ---- izquierda: ESTADO DEL SISTEMA ----
    # cámara: gris mientras abre, verde si activa (rojo si no abre: no llegan cuadros)
    # sistema: gris mientras arranca, verde si listo
    cam_color = GRIS if arrancando else VERDE
    sis_color = GRIS if arrancando else VERDE
    lw = 185
    panel(frame, 10, 88, lw, 128, "ESTADO DEL SISTEMA")
    lineas = [("CAMARA", cam_color, "ACTIVA" if cam_color == VERDE else "ABRIENDO"),
              ("SISTEMA", sis_color, "LISTO" if sis_color == VERDE else "INICIANDO")]
    if estado == "VIDA":
        lineas.append(("PROCESANDO", GRIS, "VIDA"))
    elif estado == "RECONOCER":
        lineas.append(("VERIFICANDO", GRIS, "ID"))
    yy = 88 + 46
    for nombre, color, val in lineas:
        punto(frame, 24, yy - 5, color)
        texto(frame, nombre, 36, yy, 13, BLANCO, 1)
        texto(frame, val, 135, yy, 13, color, 1)
        yy += 26

    # ---- izquierda: RETOS (gris en proceso, verde completado, rojo fallido) ----
    fallo = bool(resultado) and resultado != "PERMITIDO"  # timeout/denegado => los pendientes fallaron
    panel(frame, 10, 228, lw, 122, "RETOS")
    yy = 228 + 44
    for i, r in enumerate(info.get("retos", [])):
        est = r.get("estado")
        if est == "completado":
            color = VERDE
            marca_check(frame, 20, yy - 10, color)
        elif est == "activo" and fallo:
            color = ROJO
            marca_x(frame, 20, yy - 10, color)
        elif fallo and est != "completado":
            color = ROJO
            marca_x(frame, 20, yy - 10, color)
        else:
            color = GRIS  # pendiente o activo: gris
            punto(frame, 25, yy - 5, color)
        texto(frame, f"{i+1}. {r['nombre']}", 38, yy, 14, color, 2 if color != GRIS else 1)
        yy += 26

    # ---- derecha: RESULTADO (gris analizando, verde PERMITIDO, rojo DENEGADO) ----
    # solo resultado + nombre (sin ID en pantalla: sigue en info/BD para el registro de accesos)
    pw2 = 185
    px, py = w - pw2 - 10, 88
    # alto según lo dibujado (sin la línea del ID): DENEGADO lleva mensaje extra
    ph = (180 if resultado != "PERMITIDO" else 156) if resultado else 200
    panel(frame, px, py, pw2, ph, "RESULTADO")
    if resultado == "PERMITIDO":
        color = VERDE
    elif resultado:
        color = ROJO
    else:
        color = GRIS
    if resultado:
        cx, cy = px + pw2 // 2, py + 62
        cv2.circle(frame, (cx, cy), 34, color, 3, cv2.LINE_AA)
        if resultado == "PERMITIDO":
            marca_check(frame, cx - 15, cy - 2, color, s=30, g=5)
            texto(frame, "PERMITIDO", cx - 58, cy + 56, 20, color, 2)
        else:
            marca_x(frame, cx - 15, cy - 15, color, s=30, g=5)
            texto(frame, "DENEGADO", cx - 46, cy + 56, 20, color, 2)
            texto(frame, str(info.get("mensaje", resultado))[:34], px + 10, cy + 80, 13, BLANCO, 1)
        texto(frame, f"Nombre: {info.get('nombre') or '---'}", px + 12, cy + 80 if resultado == "PERMITIDO" else cy + 104, 16, BLANCO, 2)
    else:
        texto(frame, "EN ESPERA", px + 45, py + 80, 17, GRIS, 2)

    # ---- abajo: barra con hora (12 h) y fecha (sin FPS) ----
    bh = 34
    panel(frame, 0, h - bh, w, bh, None)
    ahora = datetime.now()
    texto(frame, ahora.strftime("%I:%M:%S %p"), 16, h - 11, 18, BLANCO, 2)
    texto(frame, ahora.strftime("%Y-%m-%d"), 170, h - 11, 18, GRIS, 2)
    return frame
