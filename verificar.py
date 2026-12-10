# -*- coding: utf-8 -*-
# verificar.py — punto de entrada de CONSOLA: pantalla de acceso (usa nucleo/motor_verificacion.py).
# Toda la lógica de seguridad vive en nucleo/; aquí solo cámara/ventana/teclado.
# Uso:
#   python verificar.py                          # cámara 0, ventana
#   python verificar.py 1                        # cámara índice 1
#   python verificar.py video.mp4                # archivo de video
#   python verificar.py video.mp4 --headless DIR # sin ventana: guarda frames en DIR + log
import os
import sys
import time

import cv2

import config
from interfaces import interfaz_cv
from nucleo.motor_verificacion import MotorVerificacion, log
from nucleo.repositorio import registrar_acceso


def parsear_args():
    args = sys.argv[1:]
    headless = False
    dir_cap = None
    if "--headless" in args:
        i = args.index("--headless")
        headless = True
        dir_cap = args[i + 1] if i + 1 < len(args) else config.RUTA_CAPTURAS
        del args[i:i + 2]
    fuente = 0
    if args:
        fuente = int(args[0]) if args[0].isdigit() else args[0]
    if headless:
        os.makedirs(dir_cap, exist_ok=True)
    return fuente, headless, dir_cap


def main():
    fuente, headless, dir_cap = parsear_args()

    motor = MotorVerificacion()
    n = [0]

    def guardar(frame, tag):
        """Guarda un PNG del cuadro ya dibujado (solo en modo headless)."""
        if not headless:
            return
        n[0] += 1
        ruta = os.path.join(dir_cap, f"{n[0]:02d}_{tag}.png")
        cv2.imwrite(ruta, frame)
        log(f"  [captura] {ruta}")

    cam = cv2.VideoCapture(fuente)
    if isinstance(fuente, int) and config.RESOLUCION:
        cam.set(cv2.CAP_PROP_FRAME_WIDTH, config.RESOLUCION[0])
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, config.RESOLUCION[1])
    if not cam.isOpened():
        log(f"ERROR: no se pudo abrir la fuente de video: {fuente}")
        motor.cerrar()
        return

    # fps de la consola (para la barra inferior del HUD)
    t_ventana = [time.time(), 0]
    fps = [0.0]
    last_estado = [None]

    while True:
        ok, frame = cam.read()
        if not ok:
            if motor.estado == "VIDA" and motor.paso < 3:
                registrar_acceso(motor.con, None, "DENEGADO_SIN_PRUEBA_DE_VIDA")
                log("[FIN] Fuente terminada durante VIDA -> sin prueba de vida")
            log("Fin de la fuente de video.")
            break
        info = motor.procesar_cuadro(frame)          # el motor solo devuelve el diccionario
        # fps (media de la última ventana de 1 s)
        ahora = time.time()
        t_ventana[1] += 1
        if ahora - t_ventana[0] >= 1.0:
            fps[0] = t_ventana[1] / (ahora - t_ventana[0])
            t_ventana[0] = ahora
            t_ventana[1] = 0
        info["fps"] = round(fps[0], 1)
        out = interfaz_cv.dibujar(motor.ultimo_frame, info)  # la interfaz pinta el HUD
        if headless and (info["estado"] != last_estado[0] or info.get("resultado")):
            last_estado[0] = info["estado"]
            guardar(out, info["estado"] + ("_" + str(info.get("resultado")) if info.get("resultado") else ""))
        if not headless:
            cv2.imshow("GYMAPP - Puerta", out)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla in (ord("q"), 27):
                break

    cam.release()
    if not headless:
        cv2.destroyAllWindows()
    motor.cerrar()
    log("Verificación terminada.")

    import sqlite3
    con2 = sqlite3.connect(config.RUTA_BD)
    log("\n-- accesos (últimos 10) --")
    for fila in con2.execute("SELECT id, persona_id, fecha, resultado FROM accesos ORDER BY id DESC LIMIT 10"):
        log(f"  {fila}")
    con2.close()


if __name__ == "__main__":
    main()
