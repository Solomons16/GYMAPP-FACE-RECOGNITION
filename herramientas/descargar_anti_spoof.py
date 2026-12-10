# -*- coding: utf-8 -*-
# Descarga los modelos anti-spoofing (licencia apache-2.0) a modelos/anti_spoof/
# Ejecutar desde la RAÍZ del proyecto:  venv\Scripts\python.exe herramientas\descargar_anti_spoof.py
import os
import sys
from huggingface_hub import hf_hub_download

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raíz del proyecto
import config

DEST = os.path.join(config.RUTA_MODELOS, "anti_spoof")

# Silent-Face-Anti-Spoofing (version LiteRT/tflite, apache-2.0)
p1 = hf_hub_download("litert-community/Silent-Face-Anti-Spoofing-LiteRT",
                     "silentface.tflite", local_dir=DEST)
print("OK:", p1)

# MiniFASNet v2 en ONNX (apache-2.0), usable con onnxruntime
p2 = hf_hub_download("garciafido/minifasnet-v2-anti-spoofing-onnx",
                     "minifasnet_v2.onnx", local_dir=DEST)
print("OK:", p2)
print("DESCARGA ANTI-SPOOF OK (ambos apache-2.0)")
