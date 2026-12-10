# -*- coding: utf-8 -*-
# ver_bd.py — muestra el contenido de la base de datos GYMAPP
import sqlite3

import comun

con = sqlite3.connect(comun.BD)
print("BD:", comun.BD, "| MOTOR:", comun.MOTOR, "| UMBRAL:", comun.UMBRAL)
print("\n-- personas --")
for pid, nombre, blob, vence, activo in con.execute(
        "SELECT id, nombre, embedding, vence, activo FROM personas"):
    print(f"  id={pid} nombre={nombre!r} vence={vence} activo={activo} "
          f"embedding={len(blob)} bytes ({len(blob)//4} floats)")
print("\n-- accesos --")
for fila in con.execute("SELECT id, persona_id, fecha, resultado FROM accesos ORDER BY id"):
    print("  ", fila)
n = con.execute("SELECT COUNT(*) FROM accesos").fetchone()[0]
print(f"\ntotal accesos: {n}")
con.close()
