# -*- coding: utf-8 -*-
# PASO 1a: lista los archivos del repo fal/AuraFace-v1 (con tamaños)
# y descarga su README para revisar la licencia ANTES de descargar el modelo.
import os
import sys
from huggingface_hub import HfApi, hf_hub_download

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config

REPO = "fal/AuraFace-v1"

api = HfApi()
info = api.repo_info(REPO, files_metadata=True)

print("ARCHIVOS DEL REPO", REPO)
for s in sorted(info.siblings, key=lambda s: -(s.size or 0)):
    print(f"  {s.rfilename:55s} {(s.size or 0)/1e6:10.2f} MB")

# Descarga el README y lo guarda para revisarlo
readme_path = hf_hub_download(REPO, "README.md")
with open(readme_path, encoding="utf-8", errors="replace") as f:
    texto = f.read()

os.makedirs(os.path.join(config.RAIZ, "licencias"), exist_ok=True)
with open(os.path.join(config.RAIZ, "licencias", "auraface_readme.txt"), "w", encoding="utf-8") as f:
    f.write(texto)

print("\n--- README (primeros 3500 caracteres) ---")
print(texto[:3500])
