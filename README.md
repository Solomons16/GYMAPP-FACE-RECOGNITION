# GYMAPP-FACE-RECOGNITION

Sistema de control de acceso facial para gimnasios. Prototipo funcional desarrollado como proyecto de grado.

## Descripcion

Implementacion de reconocimiento facial con deteccion de vida (liveness detection) y anti-spoofing pasivo. El sistema utiliza una arquitectura modular en Python con los siguientes componentes principales:

- **Deteccion facial**: YuNet (OpenCV)
- **Extraccion de embeddings**: SFace (OpenCV) o AuraFace (ONNX Runtime)
- **Prueba de vida activa**: MediaPipe FaceLandmarker (deteccion de parpadeo y giros de cabeza)
- **Anti-spoofing pasivo**: MiniFASNetV2 (clasificacion foto/video/persona real)
- **Base de datos**: SQLite local (solo vectores de embeddings, nunca imagenes)
- **Interfaz**: Consola con HUD OpenCV

## Estructura del Proyecto

```
GYMAPP-FACE-RECOGNITION/
├── README.md                 # Este documento
├── LICENSE                   # Licencia de uso restringido
├── requirements.txt          # Dependencias Python
├── config.py                 # Configuracion central (rutas, umbrales, camara)
├── verificar.py              # Punto de entrada: control de acceso en vivo
├── .gitignore                # Exclusiones: datos/, modelos grandes, venv/, __pycache__/
├── nucleo/                   # Logica del sistema (paquete Python)
│   ├── __init__.py
│   ├── reconocimiento.py     # Deteccion, embeddings, similitud, parpadeo
│   ├── repositorio.py        # BD SQLite (WAL, thread-safe)
│   ├── membresia.py          # Vigencia de membresias
│   ├── motor_verificacion.py # Maquina de estados de la puerta
│   ├── antispoof.py          # MiniFASNetV2 (anti-spoofing pasivo)
│   └── puerta.py             # Control de rele GPIO (simulado en PC)
├── interfaces/
│   └── interfaz_cv.py        # Ventana OpenCV / HUD
```
├── herramientas/             # Scripts de utilidad (ejecutar desde la raiz)
│   ├── registrar.py          # Registro de socio con camara (5 muestras)
│   ├── registrar_foto.py     # Registro desde archivo de imagen
│   ├── ver_bd.py             # Visualizar contenido de la BD
│   ├── prueba_antispoof.py   # Test de anti-spoofing
│   ├── verificar_modelos.py  # Verifica carga de todos los modelos
│   ├── prueba_camara.py      # Test de camara con tiempos
│   ├── listar_camaras.py     # Indices de camara disponibles
│   ├── check_versiones.py    # Versiones de dependencias
│   ├── listar_auraface.py    # Info del modelo AuraFace
│   ├── descargar_modelos.py  # Descarga modelos ONNX
│   ├── descargar_face_landmarker.py
│   ├── descargar_anti_spoof.py
│   └── licencias_paquetes.py # Genera tabla de licencias de dependencias
├── modelos/                  # Modelos ONNX/TFLite (NO versionados)
│   ├── face_detection_yunet_2023mar.onnx
│   ├── face_recognition_sface_2021dec.onnx
│   ├── auraface.onnx
│   ├── face_landmarker.task
│   └── anti_spoof/
│       ├── minifasnet_v2.onnx
│       └── silentface.tflite
├── licencias/                # Documentacion de licencias
│   ├── LICENCIAS_MODELOS.md  # Tabla detallada de licencias de modelos
│   ├── auraface_readme.txt   # Ficha tecnica AuraFace (Apache-2.0)
│   └── evidencia_minivision/ # Licencia original MiniFASNetV2
└── datos/                    # NO SE VERSIONA (ver .gitignore)
    ├── gymapp_facial_<motor>.db  # BD SQLite con embeddings
    └── capturas/             # Frames modo headless
```

## Requisitos

- Python 3.11+
- Windows / Linux / Raspberry Pi OS
- Camara web (indice 0 por defecto)

Dependencias principales (ver `requirements.txt`):
- opencv-contrib-python >= 4.8
- mediapipe >= 1.2
- onnxruntime >= 1.16
- numpy >= 1.24

## Instalacion

```bash
# Clonar repositorio
git clone <url-del-repositorio>
cd GYMAPP-FACE-RECOGNITION

# Crear entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# Instalar dependencias
pip install -r requirements.txt

# Descargar modelos (requerido antes del primer uso)
python herramientas/descargar_modelos.py
python herramientas/descargar_face_landmarker.py
python herramientas/descargar_anti_spoof.py

# Verificar que todos los modelos cargan correctamente
python herramientas/verificar_modelos.py
# Debe salir: TODO OK
```

## Uso

### Control de acceso (punto de entrada principal)

```bash
# Camara por defecto (indice 0), ventana interactiva
python verificar.py

# Camara especifica
python verificar.py 1

# Archivo de video
python verificar.py video.mp4

# Modo headless (sin ventana, guarda frames en datos/capturas/)
python verificar.py video.mp4 --headless datos/capturas
```

Controles en ventana:
- `Q` o `ESC`: Salir

### Registro de socios

```bash
# Con camara (5 capturas con ESPACIO, ESC cancela)
python herramientas/registrar.py

# Desde archivo de foto
python herramientas/registrar_foto.py
# Pide: ruta_foto, nombre, fecha_vencimiento (AAAA-MM-DD)
```

### Diagnostico y utilidades

```bash
python herramientas/ver_bd.py              # Ver personas y accesos en BD
python herramientas/prueba_camara.py       # Test camara + FPS
python herramientas/listar_camaras.py      # Indices disponibles
python herramientas/prueba_antispoof.py    # Test anti-spoof (fotos + webcam 8s)
python herramientas/check_versiones.py     # Versiones de paquetes instalados
```
## Configuracion (`config.py`)

| Variable | Descripcion | Valor por defecto |
|----------|-------------|-------------------|
| `MOTOR` | Motor de embeddings: `"auraface"` o `"sface"` | `"auraface"` |
| `UMBRALES` | Similitud coseno por motor | `{"sface": 0.363, "auraface": 0.35}` |
| `CAMARA_INDICE` | Indice de camara (ver `listar_camaras.py`) | `0` |
| `RESOLUCION` | Ancho, alto del frame | `(640, 480)` |
| `RUTA_MODELOS` | Carpeta de modelos ONNX | `modelos/` |
| `RUTA_BD` | Base de datos SQLite | `datos/gymapp_facial_<motor>.db` |
| `RUTA_CAPTURAS` | Carpeta frames headless | `datos/capturas/` |
| `UMBRAL_EAR` | Umbral Eye Aspect Ratio (parpadeo) | `0.18` |
| `UMBRAL_BLINK` | Umbral blendshape eyeBlink | `0.5` |

## Modelo de Datos (SQLite)

**Tabla `personas`**
- `id` INTEGER PK
- `nombre` TEXT
- `embedding` BLOB (vector float32 512-d, norma 1)
- `vence` TEXT (AAAA-MM-DD)
- `activo` INTEGER (0/1)

**Tabla `accesos`**
- `id` INTEGER PK
- `persona_id` INTEGER (FK, NULL si no reconocido)
- `fecha` TEXT ISO8601
- `resultado` TEXT (codigos abajo)

**Tabla `pruebas_vida`** (anti-spoof)
- `id` INTEGER PK
- `fecha` TEXT ISO8601
- `resultado` TEXT
- `score_real` REAL

### Codigos de resultado en `accesos`

| Codigo | Significado |
|--------|-------------|
| `PERMITIDO` | Acceso concedido, puerta abre 1s |
| `DENEGADO_MEMBRESIA_VENCIDA` | Socio registrado pero membresia vencida |
| `DENEGADO_NO_REGISTRADO` | Rostro no coincide con ningun socio |
| `DENEGADO_SIN_PRUEBA_DE_VIDA` | Timeout en retos de vida (10s) |
| `DENEGADO_FOTO` | Anti-spoof detecta foto impresa/pantalla estatica |
| `DENEGADO_VIDEO` | Anti-spoof detecta video/replay en pantalla |

## Prueba de Vida (Liveness Detection)

Dos capas independientes:

1. **Reto activo** (estado `VIDA`, 10s maximo):
   - Giro a la izquierda (relativo a frontal calibrado)
   - Giro a la derecha
   - Parpadeo (EAR + blendshape MediaPipe)
   - Cada reto requiere 3 frames consecutivos + pausa 1s

2. **Anti-spoof pasivo** (MiniFASNetV2, cada 5 frames):
   - Promedio ultimas 3 ejecuciones
   - Rechaza tras 2 chequeos consecutivos con `score_real < 0.5`
   - Clasifica: `real` (indice 1) vs `foto` (indice 0) vs `video` (indice 2)
   - Decision foto/video: compara scores indices 0 y 2 + movimiento facial acumulado

## Modelos y Licencias

Todos los modelos tienen licencias permisivas (uso comercial permitido):

| Modelo | Licencia | Fuente |
|--------|----------|--------|
| YuNet (detector) | MIT / BSD-3-Clause | OpenCV / Shiqi Yu |
| SFace (alineador) | Apache-2.0 | OpenCV Zoo |
| AuraFace (embedding) | Apache-2.0 | fal/AuraFace-v1 (HuggingFace) |
| MediaPipe FaceLandmarker | Apache-2.0 | Google MediaPipe |
| MiniFASNetV2 (anti-spoof) | Apache-2.0 | minivision-ai/Silent-Face-Anti-Spoofing |

Ver `licencias/LICENCIAS_MODELOS.md` para detalle completo con URLs y textos literales.

## Nota Importante: Datos Biometricos

**La carpeta `datos/` NO se comparte ni se versiona.**

- Contiene la base de datos SQLite con vectores de embeddings (dato biométrico sensible)
- Contiene capturas del modo `--headless`
- Esta en `.gitignore` explicitamente
- Al ejecutar el sistema por primera vez, se crea una BD vacia automaticamente
- Antes de cualquier entrega o comparticion, elimine la carpeta `datos/` completa

## Licencia del Proyecto

Ver archivo `LICENSE`. **Uso restringido: solo propositos academicos y evaluacion del proyecto de grado. Prohibido uso comercial, redistribucion o modificacion sin autorizacion expresa del autor.**

## Autor

Proyecto de grado — **Salomon Camargo Duran** — **UDI (Universidad de Investigacion y Desarrollo)** — **2026**

Repositorio: https://github.com/Solomons16
LinkedIn: https://www.linkedin.com/in/salom%C3%B3n-camargo-duran-586054456/