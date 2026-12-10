# LICENCIAS DE MODELOS Y DEPENDENCIAS — GYMAPP-FACE-RECOGNITION

Fecha: 2026-11-30. Regla usada: solo se declara licencia cuando hay **fuente oficial**
(URL o archivo local) con texto literal. Si no hay fuente clara, el estado es **PENDIENTE**.

> ✅ **DATOS BIOMÉTRICOS RETIRADOS** (2026-11-30): esta carpeta ya no contiene fotos ni BD.
> La BD con vectores se movió a respaldo externo: `c:\xampp\htdocs\_gymapp_datos_biometricos_RESPALDO\`.
> Al ejecutar el sistema se crea una BD nueva vacía (`gymapp_facial_<motor>.db`); antes de
> compartir/entregar, sácalа de nuevo (está en `.gitignore`).

## PASO 1 — Inventario de modelos/

| Archivo | Tamaño |
|---|---|
| `modelos/face_detection_yunet_2023mar.onnx` | 232,589 bytes (0.22 MB) |
| `modelos/face_recognition_sface_2021dec.onnx` | 38,696,353 bytes (36.90 MB) |
| `modelos/auraface.onnx` (= `glintr100.onnx`) | 260,694,151 bytes (248.62 MB) |
| `modelos/face_landmarker.task` | 3,758,596 bytes (3.58 MB) |
| `modelos/anti_spoof/minifasnet_v2.onnx` | 1,744,116 bytes (1.66 MB) |
| `modelos/anti_spoof/silentface.tflite` | 1,850,744 bytes (1.77 MB) |
| (evidencia de licencia) `licencias/evidencia_minivision/LICENSE_minivision.txt` y `licencias/evidencia_minivision/2.7_80x80_MiniFASNetV2.pth` | 11,340 B y 1,849,453 B |

## PASO 2+3 — Tabla de licencias de modelos

| Modelo | Archivo | Fuente (URL exacta) | Licencia | Uso comercial | Estado |
|---|---|---|---|---|---|
| YuNet (detector) | `modelos/face_detection_yunet_2023mar.onnx` | HF OpenCV: huggingface.co/opencv/face_detection_yunet (archivo LICENSE); repo original del autor: github.com/ShiqiYu/libfacedetection (LICENSE) | MIT (HF OpenCV) / BSD-3-Clause (repo del autor) — ver nota abajo | SÍ (ambas) | CONFIRMADO |
| SFace (alineador) | `modelos/face_recognition_sface_2021dec.onnx` | HF: huggingface.co/opencv/face_recognition_sface (LICENSE); repo oficial: github.com/opencv/opencv_zoo (LICENSE) | Apache-2.0 | SÍ | CONFIRMADO |
| AuraFace (reconocimiento 512-d) | `modelos/auraface.onnx` | HF: huggingface.co/fal/AuraFace-v1 (cardData + LICENSE.md); copia local del README: `auraface_readme.txt` | Apache-2.0 | SÍ (el README afirma uso comercial) | CONFIRMADO |
| MediaPipe FaceLandmarker (parpadeo) | `modelos/face_landmarker.task` | Modelo oficial: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task ; Model Cards oficiales (bucket mediapipe-assets) de los 3 componentes del bundle .task: Face Mesh V2 → https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf ; Blendshape V2 → https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Blendshape%20V2.pdf ; BlazeFace Short Range → https://storage.googleapis.com/mediapipe-assets/MediaPipe%20BlazeFace%20Model%20Card%20(Short%20Range).pdf ; código: https://github.com/google-ai-edge/mediapipe (LICENSE Apache-2.0) | Apache-2.0 (explícita en los Model Cards del modelo) | SÍ (Apache-2.0 permite uso comercial) | CONFIRMADO — fragmento literal del Model Card oficial: "LICENSED UNDER Apache License, Version 2.0" (autores: Geng Yan, Ivan Grishchenko, Google) |
| MiniFASNetV2 anti-spoof (ONNX) | `modelos/anti_spoof/minifasnet_v2.onnx` | Conversión de tercero: huggingface.co/garciafido/minifasnet-v2-anti-spoofing-onnx (LICENSE); **base original verificada**: github.com/minivision-ai/Silent-Face-Anti-Spoofing (spdx_id Apache-2.0; LICENSE archivado en `licencias/evidencia_minivision/LICENSE_minivision.txt`); el peso original está en el repositorio oficial de Minivision, cubierto por su LICENSE Apache-2.0 (spdx_id confirmado por la API de GitHub) | Apache-2.0 | SÍ | CONFIRMADO |
| Silent-Face Anti-Spoofing (TFLite) | `modelos/anti_spoof/silentface.tflite` | Conversión de tercero: huggingface.co/litert-community/Silent-Face-Anti-Spoofing-LiteRT (cardData + README); **base original verificada**: github.com/minivision-ai/Silent-Face-Anti-Spoofing (igual que la fila anterior): el peso original está en el repositorio oficial de Minivision, cubierto por su LICENSE Apache-2.0 (spdx_id confirmado por la API de GitHub) | Apache-2.0 | SÍ | CONFIRMADO |

### Textos literales citados (fuentes exactas)
- YuNet, HF OpenCV (`.../opencv/face_detection_yunet/raw/main/LICENSE`): `"MIT License"` + `"Copyright (c) 2020 Shiqi Yu <shiqi.yu@gmail.com>"`
- YuNet, repo del autor (`raw.githubusercontent.com/ShiqiYu/libfacedetection/master/LICENSE`): `"License Agreement For libfacedetection (3-clause BSD License)"` + `"Copyright (c) 2015-2019, Shiqi Yu"`
- SFace (`.../opencv/face_recognition_sface/raw/main/LICENSE` y `opencv/opencv_zoo/main/LICENSE`): `"Apache License"` + `"Version 2.0, January 2004"` + `"http://www.apache.org/licenses/"`
- AuraFace: API `huggingface.co/api/models/fal/AuraFace-v1` → `"license": "apache-2.0"` en cardData; `.../fal/AuraFace-v1/raw/main/LICENSE.md` → `"Apache License / Version 2.0, January 2004 / http://www.apache.org/licenses/"`; `auraface_readme.txt` (local) línea 8: `license: apache-2.0` y texto `"...to enable its usage in commercial setting"`
- FaceLandmarker: `raw.githubusercontent.com/google-ai-edge/mediapipe/master/LICENSE` → `"Apache License / Version 2.0, January 2004"`; doc oficial dice `"code samples are licensed under the Apache 2.0 License"`; modelo descargado de `storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task`
- Conversión MiniFASNet (`huggingface.co/garciafido/.../raw/main/LICENSE`): `"Apache License / Version 2.0 ... Copyright 2020 Minivision"`; repo Minivision vía API `api.github.com/repos/minivision-ai/Silent-Face-Anti-Spoofing` → `"spdx_id": "Apache-2.0"`; su `LICENSE` (branch master): `"Apache License ... Copyright 2020 Minivision"`
- Conversión Silent-Face (`huggingface.co/litert-community/.../raw/main/README.md`): `"Weights: minivision-ai/Silent-Face-Anti-Spoofing (2.7_80x80_MiniFASNetV2) · Apache-2.0"` y `"## License\n\nApache-2.0 (Silent-Face-Anti-Spoofing / minivision-ai)."`
- **Verificación directa de la base original Minivision** (2026-11-30): API GitHub `api.github.com/repos/minivision-ai/Silent-Face-Anti-Spoofing` → `"license": {"spdx_id": "Apache-2.0"}`; pesos originales en el repo: `resources/anti_spoof_models/2.7_80x80_MiniFASNetV2.pth` (1,849,453 B) y `4_0_0_80x80_MiniFASNetV1SE.pth` (1,856,130 B); LICENSE archivado en `licencias/evidencia_minivision/LICENSE_minivision.txt`; el peso original está en el repositorio oficial de Minivision, cubierto por su LICENSE Apache-2.0 (spdx_id confirmado por la API de GitHub). Copia local del peso original: `licencias/evidencia_minivision/2.7_80x80_MiniFASNetV2.pth`.

## PASO 4 — Licencias de las dependencias de código (requirements.txt)

Fuente local oficial: `venv\Lib\site-packages\<paquete>-<ver>.dist-info\METADATA` (campos `License:` / `License-Expression:`) y su archivo `LICENSE*`.
Tabla completa generada con: `venv\Scripts\python.exe herramientas\licencias_paquetes.py`

| Paquete | Versión | Licencia (METADATA local) | Uso comercial |
|---|---|---|---|
| opencv-python / opencv-contrib-python | 5.1.0.95 | Apache 2.0 | SÍ |
| mediapipe | 1.2.3 | Apache 2.0 | SÍ |
| onnxruntime | 1.32.0 | MIT License | SÍ |
| numpy | 2.4.6 | BSD-3-Clause AND 0BSD | SÍ |
| huggingface_hub | 2.5.0 | Apache-2.0 | SÍ |
| matplotlib | 3.11.2 | propia de matplotlib (tipo PSF) | SÍ |
| pillow | 13.0.0 | MIT-CMU (PIL) | SÍ |
| protobuf | 7.36.2 | 3-Clause BSD | SÍ |
| absl-py | 2.5.1 | Apache-2.0 | SÍ |
| resto de requirements.txt | varias | MIT / BSD-2/3 / Apache-2.0 / MPL-2.0 / PSF-2.0 (ver script) | SÍ |
| conversiones .onnx / .tflite | — | Apache-2.0 (base Minivision verificada; ver tabla de modelos) | SÍ |

## Notas importantes

1. **Estados**: los **6 modelos CONFIRMADO**, con licencia original verificada y válida para vender el software (Apache-2.0 / MIT / BSD-3-Clause). Los anti-spoof se confirmaron verificando directamente la base original de Minivision: repo con `spdx_id: Apache-2.0`, LICENSE archivado en `licencias/evidencia_minivision/LICENSE_minivision.txt`; el peso original está en el repositorio oficial de Minivision, cubierto por su LICENSE Apache-2.0 (spdx_id confirmado por la API de GitHub).
2. YuNet tiene doble fuente documentada: MIT en el HF de OpenCV y BSD-3-Clause en el repo del autor (ShiqiYu); ambas permiten uso comercial.
3. Todas las licencias de paquetes (requirements.txt) son permisivas (Apache-2.0 / MIT / BSD / MPL / PSF) → uso comercial OK. Fuente local: METADATA/LICENSE en `venv\Lib\site-packages`. Regenerar tabla: `venv\Scripts\python.exe herramientas\licencias_paquetes.py`
4. `gpiozero` (solo Raspberry Pi, import opcional en `puerta.py`) = MIT; no está en requirements.txt porque en PC no se usa.
5. **Privacidad / entrega**: los datos biométricos ya se retiraron de esta carpeta (la BD con vectores se movió a `c:\xampp\htdocs\_gymapp_datos_biometricos_RESPALDO\`; no quedan fotos). La BD solo guarda vectores, nunca fotos. Si al ejecutar se crea una BD nueva, sácalа antes de entregar la carpeta (ver `.gitignore`).
6. Este documento no modifica el código del prototipo.
7. Al distribuir el software o una imagen con los modelos, incluir los avisos de licencia Apache-2.0 y MIT. Si un proyecto tiene archivo NOTICE, incluirlo también. Para uso interno o prototipo no es obligatorio.
8. Para una entrega comercial, se recomienda reemplazar los archivos .onnx y .tflite de terceros por una conversión propia del peso .pth oficial, para tener la cadena de licencia completa.

