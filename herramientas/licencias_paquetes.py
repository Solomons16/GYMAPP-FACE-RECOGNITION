# -*- coding: utf-8 -*-
# licencias_paquetes.py — licencia de cada paquete de requirements.txt,
# leyendo el METADATA / archivo LICENSE local instalado en venv (fuente del paquete).
# Ejecutar desde la RAÍZ:  venv\Scripts\python.exe herramientas\licencias_paquetes.py
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # raíz del proyecto
sys.path.insert(0, RAIZ)  # por si este script importara módulos del proyecto
SP = os.path.join(RAIZ, "venv", "Lib", "site-packages")


def licencia_de(distinfo):
    lic = None
    meta = os.path.join(distinfo, "METADATA")
    if os.path.exists(meta):
        txt = open(meta, encoding="utf-8", errors="replace").read(6000)
        m = re.search(r"^License-Expression:\s*(.+)$", txt, re.M)
        if m:
            lic = "License-Expression: " + m.group(1).strip()
        else:
            m = re.search(r"^License:\s*(.+)$", txt, re.M)
            if m:
                lic = "License: " + m.group(1).strip()[:120]
    licfile = None
    for f in sorted(os.listdir(distinfo)):
        p = os.path.join(distinfo, f)
        if f.upper().startswith(("LICENSE", "COPYING")) and os.path.isfile(p):
            licfile = p
            break
        if f.upper() in ("LICENSES", "LICENSE") and os.path.isdir(p):  # carpeta licenses/
            for g in sorted(os.listdir(p)):
                if g.upper().startswith(("LICENSE", "COPYING")):
                    licfile = os.path.join(p, g)
                    break
            if licfile:
                break
    head = ""
    if licfile:
        lineas = [l.strip() for l in open(licfile, encoding="utf-8", errors="replace").read(300).splitlines() if l.strip()]
        head = " | ".join(lineas[:2])
    return lic, licfile, head


reqs = open(os.path.join(RAIZ, "requirements.txt"), encoding="utf-8").read().splitlines()
print(f"{'paquete':26s} {'version':10s} {'licencia (METADATA local)':45s} archivo-LICENSE :: primera línea")
print("-" * 140)
for linea in reqs:
    linea = linea.strip()
    if not linea or linea.startswith("#"):
        continue
    nombre = re.split(r"[=<>!~; ]", linea)[0].strip()
    version = linea.split("==")[1] if "==" in linea else "?"
    clave = nombre.lower().replace("-", "_")
    cand = [d for d in os.listdir(SP) if d.lower().endswith(".dist-info") and d.lower().startswith(clave + "-")]
    if not cand:
        cand = [d for d in os.listdir(SP) if d.lower().endswith(".dist-info") and clave in d.lower()]
    if not cand:
        print(f"{nombre:26s} {version:10s} {'NO ENCONTRADO EN VENV':45s}")
        continue
    distinfo = os.path.join(SP, cand[0])
    lic, licfile, head = licencia_de(distinfo)
    print(f"{nombre:26s} {version:10s} {str(lic)[:45]:45s} {os.path.basename(licfile) if licfile else '-'} :: {head[:70]}")
