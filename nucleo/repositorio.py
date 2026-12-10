# -*- coding: utf-8 -*-
# repositorio.py — base de datos SQLite de GYMAPP (tablas personas y accesos).
# Solo se guardan vectores (embedding) en SQLite; NUNCA fotos de rostros.
import os
import sqlite3
import threading
from datetime import datetime

import config  # la raíz del proyecto está en sys.path al ejecutar desde la raíz

# Lock global para serializar escrituras a la BD desde varios hilos (cámara + HTTP)
_LOCK_BD = threading.Lock()

# Una base de datos por motor, porque los vectores no son compatibles entre modelos.
BD = config.RUTA_BD  # datos/gymapp_facial_<motor>.db (relativo a la raíz del proyecto)


def abrir_bd():
    """Abre (o crea) la base de datos SQLite y devuelve la conexión.
    check_same_thread=False: la conexión se comparte entre el hilo de cámara y el del servidor HTTP.
    Modo WAL: escrituras seguras en concurrencia (journal_mode=WAL)."""
    os.makedirs(os.path.dirname(BD), exist_ok=True)
    con = sqlite3.connect(BD, check_same_thread=False)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS personas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        embedding BLOB NOT NULL,
        vence TEXT NOT NULL,
        activo INTEGER NOT NULL DEFAULT 1)""")
    con.execute("""CREATE TABLE IF NOT EXISTS accesos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        persona_id INTEGER,
        fecha TEXT NOT NULL,
        resultado TEXT NOT NULL)""")
    con.commit()
    return con


def registrar_acceso(con, persona_id, resultado):
    """Guarda un evento de acceso en la tabla accesos (seguro entre hilos)."""
    with _LOCK_BD:
        con.execute(
            "INSERT INTO accesos (persona_id, fecha, resultado) VALUES (?, ?, ?)",
            (persona_id, datetime.now().isoformat(timespec="seconds"), resultado))
        con.commit()
