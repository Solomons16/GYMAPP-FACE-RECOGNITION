# -*- coding: utf-8 -*-
# puerta.py — control del relé de la puerta.
# En Raspberry Pi usa gpiozero (GPIO 17, relé activo en bajo).
# En cualquier otro equipo (PC/Windows) entra en modo simulado e imprime por consola.
import time

try:
    from gpiozero import OutputDevice
    puerta = OutputDevice(17, active_high=False)  # relé activo en bajo
    SIMULADO = False
    print("Puerta real (GPIO 17) lista.")
except Exception:
    # No es Raspberry (o no hay gpiozero): modo simulado
    puerta = None
    SIMULADO = True
    print("Modo SIMULADO: no hay GPIO (no es Raspberry).")


def abrir_puerta(segundos=5):
    """Activa la puerta (on), espera 'segundos' y la desactiva (off)."""
    if SIMULADO:
        print("[SIMULADO] Puerta abierta")
    else:
        puerta.on()
        print("Puerta abierta")
    time.sleep(segundos)
    if SIMULADO:
        print("[SIMULADO] Puerta cerrada")
    else:
        puerta.off()
        print("Puerta cerrada")
