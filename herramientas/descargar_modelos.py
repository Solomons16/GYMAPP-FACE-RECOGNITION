# -*- coding: utf-8 -*-
# PASO 1b: descarga los 3 modelos ONNX a la carpeta modelos/
#  - YuNet  (detector de rostros, OpenCV)
#  - SFace  (alineador/reconocedor base de OpenCV)
#  - AuraFace glintr100 (reconocimiento, licencia Apache-2.0, uso comercial OK)
import os
import shutil
from huggingface_hub import hf_hub_download

os.makedirs("modelos", exist_ok=True)


def descarga(repo, archivo, destino):
    print(f"Descargando {repo}/{archivo} ...", flush=True)
    ruta = hf_hub_download(repo_id=repo, filename=archivo, local_dir="modelos")
    # Asegura el nombre final exacto dentro de modelos/
    if os.path.abspath(ruta) != os.path.abspath(destino):
        shutil.move(ruta, destino)
    print(f"  OK -> {destino} ({os.path.getsize(destino)/1e6:.2f} MB)", flush=True)


descarga("opencv/face_detection_yunet", "face_detection_yunet_2023mar.onnx",
         "modelos/face_detection_yunet_2023mar.onnx")
descarga("opencv/face_recognition_sface", "face_recognition_sface_2021dec.onnx",
         "modelos/face_recognition_sface_2021dec.onnx")
descarga("fal/AuraFace-v1", "glintr100.onnx", "modelos/auraface.onnx")

print("\nVERIFICACION FINAL:")
for f in ["modelos/face_detection_yunet_2023mar.onnx",
          "modelos/face_recognition_sface_2021dec.onnx",
          "modelos/auraface.onnx"]:
    existe = os.path.exists(f)
    tam = os.path.getsize(f) if existe else 0
    print(f"  {f}: existe={existe}, {tam/1e6:.2f} MB, mas_de_1MB={tam > 1024*1024}")
print("DESCARGA_TERMINADA")
