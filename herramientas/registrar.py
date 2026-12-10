# -*- coding: utf-8 -*-
# registrar.py — registra un nuevo socio en GYMAPP.
# Pide nombre y fecha de vencimiento, captura 5 muestras del rostro con la cámara
# (ESPACIO captura, ESC cancela) y guarda SOLO el vector promedio en SQLite.
# Nunca guarda fotos de rostros.
# Ejecutar desde la RAÍZ:  python herramientas/registrar.py
from datetime import date

import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config
from nucleo.reconocimiento import crear_modelos, detectar_rostro, embedding
from nucleo.repositorio import abrir_bd

MUESTRAS = 5  # número de muestras que se promedian


def pedir_datos():
    """Pide nombre y fecha de vencimiento (AAAA-MM-DD); valida que no estén vacíos."""
    nombre = input("Nombre del socio: ").strip()
    while not nombre:
        nombre = input("El nombre no puede estar vacío. Nombre del socio: ").strip()
    vence = input("Fecha de vencimiento (AAAA-MM-DD): ").strip()
    while not vence:
        vence = input("La fecha no puede estar vacía (AAAA-MM-DD): ").strip()
    try:
        date.fromisoformat(vence)  # valida formato AAAA-MM-DD
    except ValueError:
        print(f"AVISO: '{vence}' no es AAAA-MM-DD válido; se guarda tal cual.")
    return nombre, vence


def main():
    nombre, vence = pedir_datos()
    con = abrir_bd()
    detector, reconocedor = crear_modelos()

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("ERROR: no se pudo abrir la cámara (índice 0).")
        return

    muestras = []
    print("Mira a la cámara. ESPACIO = capturar muestra. ESC = cancelar.")
    while len(muestras) < MUESTRAS:
        ok, frame = cam.read()
        if not ok:
            print("ERROR: no se pudo leer un frame de la cámara.")
            break
        frame = cv2.flip(frame, 1)  # modo espejo (la imagen se ve como al mirarse)
        rostro = detectar_rostro(detector, frame)
        if rostro is not None:
            x, y, w, h = [int(v) for v in rostro[:4]]
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)  # recuadro verde
        cv2.putText(frame, f"Muestras {len(muestras)}/{MUESTRAS}  [ESPACIO] captura  [ESC] cancela",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.imshow("GYMAPP - Registrar socio", frame)
        tecla = cv2.waitKey(1) & 0xFF
        if tecla == 27:  # ESC: cancela
            print("Registro cancelado por el usuario.")
            break
        if tecla == 32 and rostro is not None:  # ESPACIO: captura solo si hay rostro
            muestras.append(embedding(reconocedor, frame, rostro))
            print(f"Muestra {len(muestras)}/{MUESTRAS} capturada.")

    cam.release()
    cv2.destroyAllWindows()

    if len(muestras) < MUESTRAS:
        print(f"Solo hay {len(muestras)}/{MUESTRAS} muestras. No se guardó nada.")
        con.close()
        return

    # Promedio de los vectores, normalizado a norma 1, guardado como BLOB
    promedio = np.mean(muestras, axis=0).astype(np.float32)
    promedio /= np.linalg.norm(promedio)
    con.execute(
        "INSERT INTO personas (nombre, embedding, vence, activo) VALUES (?, ?, ?, 1)",
        (nombre, promedio.tobytes(), vence))
    con.commit()
    con.close()
    print(f"OK: '{nombre}' registrado con {MUESTRAS} muestras. Vence: {vence}. "
          f"Motor: {config.MOTOR} | BD: {config.RUTA_BD}")


if __name__ == "__main__":
    main()
