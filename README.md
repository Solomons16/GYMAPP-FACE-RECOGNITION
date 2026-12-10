# GYMAPP — Control de acceso facial para gimnasio (prototipo)

Reconocimiento facial con **OpenCV (YuNet + SFace)** y **AuraFace (onnxruntime)** +
**MediaPipe FaceLandmarker** para la prueba de vida. Solo se guardan **vectores
(embeddings) en SQLite**, nunca fotos de rostros.

## Estructura
```
README.md           -> este documento
requirements.txt    -> dependencias (pip freeze del venv)
.gitignore          -> datos/, modelos grandes, venv/, __pycache__/, *.pyc, capturas...
config.py           -> configuración y RUTAS relativas a la raíz (RAIZ, RUTA_MODELOS,
                       RUTA_BD, RUTA_CAPTURAS, MOTOR, UMBRAL, CAMARA_INDICE, RESOLUCION)
verificar.py        -> PUNTO DE ENTRADA: pantalla de acceso en consola (cámara)
comandos.txt        -> comandos rápidos de uso
nucleo/             -> lógica del sistema (paquete):
                       reconocimiento.py     (detección YuNet, embedding SFace/AuraFace, similitud, parpadeo)
                       repositorio.py        (BD SQLite en datos/, WAL + Lock: abrir_bd, registrar_acceso)
                       membresia.py          (membresia_vigente)
                       motor_verificacion.py (máquina de estados de la puerta)
                       antispoof.py          (MiniFASNetV2: real / foto / video)
                       puerta.py             (relé GPIO 17 en Raspberry; [SIMULADO] en PC)
interfaces/         -> interfaz_cv.py (ventana OpenCV / HUD de verificar.py)
herramientas/       -> registrar.py, registrar_foto.py, ver_bd.py, prueba_antispoof.py
                       + diagnóstico y (re)descarga de modelos (ejecutar desde la raíz):
                       verificar_modelos.py, prueba_camara.py, listar_camaras.py,
                       check_versiones.py, listar_auraface.py, descargar_modelos.py,
                       descargar_face_landmarker.py, descargar_anti_spoof.py, licencias_paquetes.py
modelos/            -> auraface.onnx, face_detection_yunet_2023mar.onnx,
                       face_recognition_sface_2021dec.onnx, face_landmarker.task,
                       anti_spoof/ (silentface.tflite + minifasnet_v2.onnx, apache-2.0)
licencias/          -> LICENCIAS_GYMAPP.pdf, LICENCIAS_MODELOS.md, auraface_readme.txt,
                       evidencia_minivision/ (LICENSE_minivision.txt + peso original .pth)
datos/              -> NO SE COMPARTE NI SE VERSIONA (ver .gitignore): la BD
                       gymapp_facial_<motor>.db (vectores = dato biométrico) y capturas/
docs/               -> documentación adicional
venv/               -> entorno virtual (Python 3.11)
```

## Uso
### Consola (cámara) — ejecutar SIEMPRE desde la RAÍZ del proyecto
```bat
cd c:\xampp\htdocs\GYMAPP-FACE-RECOGNITION
venv\Scripts\activate

python verificar.py                              :: PUNTO DE ENTRADA: control de acceso en vivo (webcam índice 0; otra: python verificar.py <índice>)
python verificar.py video.mp4                    :: prueba con un archivo de video
python verificar.py video.mp4 --headless DIR     :: sin ventana: guarda PNG en DIR (por defecto datos\capturas\)
python herramientas\registrar.py                 :: registrar socio con la cámara (ESPACIO x5, ESC cancela)
python herramientas\registrar_foto.py            :: registrar socio desde foto (ruta, nombre, AAAA-MM-DD)
python herramientas\ver_bd.py                    :: ver la BD (datos\gymapp_facial_<motor>.db)

# Diagnóstico (desde la raíz, con el venv activo):
python herramientas\verificar_modelos.py         :: verifica que todos los modelos cargan (debe terminar en TODO OK)
python herramientas\prueba_camara.py              :: webcam en vivo + tiempos por cuadro (Q sale)
python herramientas\prueba_camara.py <archivo>   :: prueba con una foto/video (Q sale)
python herramientas\listar_camaras.py             :: índices de cámara disponibles
python herramientas\prueba_antispoof.py          :: prueba del anti-spoof (fotos públicas temporales + webcam 8 s)
```

> **datos/ no se comparte ni se sube a ningún repositorio**: contiene la BD con los
> vectores (dato biométrico) y las capturas del modo headless. Está en `.gitignore`;
> al ejecutar el sistema se crea sola una BD nueva si no existe.

## Interfaz de puerta (verificar.py)
Pantalla con **panel de retos** abajo (3 retos en orden: 1. giro izquierda, 2. giro derecha,
3. parpadeo) con checkbox que pasa de `[ ]` a check verde al completar, **pausa de 1 s** entre
retos, instrucción grande arriba del reto activo y **temporizador** de 10 s. Si se acaba el
tiempo, se cancela el intento.

Al terminar, **mensaje final grande 3 s** con color según el motivo (cada uno es un código
distinto en la tabla `accesos`):

| Código en `accesos` | Pantalla | Color |
|---|---|---|
| `PERMITIDO` | `BIENVENIDO, <nombre>` (abre la puerta) | verde |
| `DENEGADO_MEMBRESIA_VENCIDA` | `ACCESO DENEGADO / membresía vencida` | rojo |
| `DENEGADO_NO_REGISTRADO` | `ACCESO DENEGADO / persona no registrada` | rojo |
| `DENEGADO_SIN_PRUEBA_DE_VIDA` | `ACCESO DENEGADO / sin prueba de vida` | rojo |
| `DENEGADO_FOTO` | `ACCESO DENEGADO / foto detectada` | rojo |
| `DENEGADO_VIDEO` | `ACCESO DENEGADO / video detectado` | rojo |

## Prueba de vida (anti foto/pantalla/video)
En el motor (`nucleo/motor_verificacion.py`, usado por `verificar.py`) hay **DOS capas** de detección de vida:

1. **Reto activo** (estado VIDA, panel de retos): girar a la izquierda, a la derecha
   **y parpadear 1 vez** (EAR + blendshape eyeBlink con MediaPipe FaceLandmarker).
   Si pasan 10 s sin completar los 3 -> `DENEGADO_SIN_PRUEBA_DE_VIDA`.

   **Robustez del giro** (fix de falsos positivos): `giro_cabeza()` en una cara de frente
   mide entre 0.39 y 0.67 según la persona, así que al entrar a VIDA se calibra el
   frontal `g0` (mediana de los primeros 10 frames) y los retos se cumplen con un
   **margen relativo** (`g < g0 - 0.12` / `g > g0 + 0.12`), el giro suavizado (EMA 0.30)
   y **3 frames seguidos** cumpliendo la condición. En RECONOCER se acepta "de frente"
   si `|giro - g0| <= 0.07` o la ventana fija 0.42-0.58. Constantes en `nucleo/motor_verificacion.py`:
   `MARGEN_GIRO`, `FRAMES_RETO`, `VENTANA_CAL`, `FRENTE_TOL`, `SUAVIZADO`.

2. **Anti-spoof pasivo** (MiniFASNetV2, cada 5 frames, promediando las últimas 3
   ejecuciones; se rechaza solo tras `SPOOF_CONFIRM=2` chequeos seguidos con `score_real < 0.5`).
   Decisión **foto vs video** (`decidir_spoof`):
   - `s[0] >= s[2]` (clase impresa domina) -> `DENEGADO_FOTO` ("foto detectada"): foto impresa en papel
   - si domina `s[2]` (replay de pantalla), se mide el **movimiento acumulado del rostro**
     respecto al primer frame del intento (recorte 80x80 en gris con blur 5x5, mediana de las
     últimas 8 muestras): `mov >= UMBRAL_MOV (8.0)` -> `DENEGADO_VIDEO` ("video detectado");
     si no -> `DENEGADO_FOTO` ("foto detectada", foto estática en pantalla aunque tiemble la mano,
     porque el blur absorbe la traslación pequeña). Sin historial aún -> VIDEO (conservador).
   Constantes en `nucleo/motor_verificacion.py`: `UMBRAL_MOV`, `SPOOF_CONFIRM`, `VENTANA_SPOOF`.
   - Modelo: `modelos/anti_spoof/minifasnet_v2.onnx` (índice 1 = real/viva)
   - **Preprocesamiento CRÍTICO**: BGR float32 en rango **[0..255] SIN dividir entre 255**
   - Umbral: `UMBRAL_SPOOF = 0.5` (en `nucleo/antispoof.py`)

Luego, de frente (giro 0.42-0.58), compara el embedding contra la BD (umbral en
`config.py`): `PERMITIDO` (verde, abre puerta 1 s) / `DENEGADO_NO_REGISTRADO` /
`DENEGADO_MEMBRESIA_VENCIDA` (rojo). Todo queda en la tabla `accesos` (en `datos/`). Q sale.

### Modo headless (pruebas sin ventana, p.ej. con un video grabado)
```bat
python verificar.py mi_video.mp4 --headless datos\capturas
:: guarda un PNG por transición de estado en datos\capturas\ (o en DIR) y log en consola; al acabar imprime accesos
```
(La interfaz es la ventana de consola de `verificar.py`: panel de retos, óvalo guía, anillo de tiempo y mensaje final grande.)

## Configuración (config.py, en la raíz)
- `MOTOR = "auraface"` (cámbialo a `"sface"` para usar solo SFace; usa otra BD).
- `UMBRALES = {"sface": 0.363, "auraface": 0.35}` (similitud coseno; calibrar con datos reales).
- `RUTA_BD = datos/gymapp_facial_<motor>.db` y `RUTA_CAPTURAS = datos/capturas/` (relativas a la raíz vía `os.path`).
- `RUTA_MODELOS = modelos/`, `CAMARA_INDICE`, `RESOLUCION`, `SONIDO_ACTIVO`.
- `UMBRAL_EAR = 0.18`, `UMBRAL_BLINK = 0.5` (detección de parpadeo, en `nucleo/reconocimiento.py`).

## Modelos y licencias
- YuNet (`opencv/face_detection_yunet`): MIT (HF) / BSD-3-Clause (repo del autor). SFace (`opencv/face_recognition_sface`): Apache-2.0. Detalles en `licencias/LICENCIAS_MODELOS.md`.
- AuraFace (`fal/AuraFace-v1`, archivo `glintr100.onnx` -> `modelos/auraface.onnx`):
  licencia **apache-2.0**, uso comercial permitido (ver `licencias/auraface_readme.txt`).
- `face_landmarker.task`: modelo oficial de MediaPipe (Google).

## Reponer modelos (si se borran)
Desde la raíz del proyecto:
```bat
venv\Scripts\python.exe herramientas\descargar_modelos.py
venv\Scripts\python.exe herramientas\descargar_face_landmarker.py
venv\Scripts\python.exe herramientas\descargar_anti_spoof.py
venv\Scripts\python.exe herramientas\verificar_modelos.py   :: comprobar que cargan (TODO OK)
```
