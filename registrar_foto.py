# -*- coding: utf-8 -*-
# registrar_foto.py — registra un socio a partir de UNA foto.
# Solo se guarda el vector (embedding) en SQLite; NUNCA la imagen.
from datetime import date
import os

import cv2

import comun
from comun import abrir_bd, crear_modelos, detectar_rostro, embedding, giro_cabeza


def main():
    ruta = input("Ruta de la foto (ej. foto.jpg): ").strip().strip('"')
    nombre = input("Nombre del socio: ").strip()
    vence = input("Fecha de vencimiento (AAAA-MM-DD): ").strip()

    # Validaciones: no vacíos, archivo existe, fecha válida
    if not nombre or not vence:
        print("ERROR: nombre y fecha son obligatorios.")
        return
    if not ruta or not os.path.isfile(ruta):
        print("ERROR: la foto no existe:", ruta)
        return
    try:
        date.fromisoformat(vence)
    except ValueError:
        print("ERROR: la fecha debe tener formato AAAA-MM-DD.")
        return

    img = cv2.imread(ruta)
    if img is None:
        print("ERROR: no se pudo leer la imagen.")
        return

    detector, reconocedor = crear_modelos()
    rostro = detectar_rostro(detector, img)
    if rostro is None:
        print("ERROR: no se detectó ningún rostro en la foto.")
        return
    print(f"Rostro detectado: score={float(rostro[14]):.3f}  giro={giro_cabeza(rostro):.2f}")

    # Vector 512-d normalizado a norma 1 (solo esto se guarda)
    vec = embedding(reconocedor, img, rostro)

    con = abrir_bd()
    con.execute("DELETE FROM personas WHERE nombre = ?", (nombre,))  # reemplaza si ya existe
    con.execute("INSERT INTO personas (nombre, embedding, vence, activo) VALUES (?,?,?,1)",
                (nombre, vec.astype("float32").tobytes(), vence))
    con.commit()
    pid = con.execute("SELECT id FROM personas WHERE nombre = ?", (nombre,)).fetchone()[0]
    con.close()
    print(f"OK: '{nombre}' registrado desde foto (id={pid}, vector {vec.shape[0]}-d, "
          f"vence {vence}). Motor={comun.MOTOR} | BD={comun.BD}")


if __name__ == "__main__":
    main()
