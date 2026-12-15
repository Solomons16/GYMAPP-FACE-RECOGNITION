---
layout: default
title: "Arquitectura del Sistema"
description: "Arquitectura modular del sistema GYMAPP-FACE-RECOGNITION"
permalink: /arquitectura/
---

<div class="page-header">
  <h1>🏗️ Arquitectura del Sistema</h1>
  <p>Diseño modular con separación de responsabilidades: núcleo (lógica), interfaces (UI), herramientas (utilidades).</p>
</div>

<div class="architecture-diagram">
  <h2>Diagrama de Alto Nivel</h2>
  <div class="mermaid">
graph TD
    subgraph "Entrada"
        CAM[📷 Cámara / Video]
    end

    subgraph "Núcleo - Procesamiento"
        YUNET[YuNet Detector<br/>face_detection_yunet.onnx]
        SFACE[SFace Alineador<br/>face_recognition_sface.onnx]
        AURA[AuraFace Embedding<br/>auraface.onnx]
        SQLITE[(SQLite BD<br/>Vectores 512-d)]
        PIPE[MediaPipe FaceLandmarker<br/>face_landmarker.task]
        MINIFAS[MiniFASNetV2 Anti-Spoof<br/>minifasnet_v2.onnx]
    end

    subgraph "Lógica de Negocio"
        MOTOR[Motor Verificación<br/>Máquina de Estados]
        RETOS[Retos Vida Activa<br/>Giro Izq/Der + Parpadeo]
        ANTI[Anti-Spoof Pasivo<br/>Score Real/Foto/Video]
        MEMB[Membresía<br/>Vigencia + Activo]
    end

    subgraph "Salida"
        RELE[🚪 Relé Puerta GPIO 17]
        HUD[HUD OpenCV<br/>interfaz_cv.py]
        LOG[Logs + BD Accesos]
    end

    CAM --> YUNET
    YUNET --> SFACE
    YUNET --> PIPE
    YUNET --> MINIFAS
    SFACE --> AURA
    AURA --> SQLITE
    SQLITE --> MOTOR
    PIPE --> RETOS
    MINIFAS --> ANTI
    RETOS --> MOTOR
    ANTI --> MOTOR
    MEMB --> MOTOR
    MOTOR --> RELE
    MOTOR --> HUD
    MOTOR --> LOG
  </div>
</div>

<div class="modules">
  <h2>Módulos Principales</h2>
  
  <div class="module-grid">
    <div class="module-card">
      <h3>🔬 nucleo/reconocimiento.py</h3>
      <ul>
        <li>Detección YuNet (ONNX)</li>
        <li>Embeddings SFace/AuraFace</li>
        <li>Similitud coseno + búsqueda BD</li>
        <li>Parpadeo: EAR + blendshape MediaPipe</li>
        <li>Giro cabeza: calibración frontal dinámica</li>
      </ul>
    </div>

    <div class="module-card">
      <h3>💾 nucleo/repositorio.py</h3>
      <ul>
        <li>SQLite WAL mode (concurrencia)</li>
        <li>Thread-safe Lock global</li>
        <li>Tablas: personas, accesos, pruebas_vida</li>
        <li>Solo BLOB vectores float32 norma 1</li>
      </ul>
    </div>

    <div class="module-card">
      <h3>🚪 nucleo/motor_verificacion.py</h3>
      <ul>
        <li>Máquina de estados: ESPERANDO → VIDA → RECONOCER → RESULTADO</li>
        <li>Timeout 10s en retos de vida</li>
        <li>Anti-spoof cada 5 frames (ventana 3)</li>
        <li>Decisión foto vs video por movimiento facial</li>
      </ul>
    </div>

    <div class="module-card">
      <h3>🛡️ nucleo/antispoof.py</h3>
      <ul>
        <li>MiniFASNetV2 ONNX (80x80, BGR 0-255 sin normalizar)</li>
<div class="data-flow">
  <h2>Flujo de Datos (Frame a Frame)</h2>
  <ol class="flow-steps">
    <li><strong>Captura:</strong> OpenCV VideoCapture → frame BGR 640x480</li>
    <li><strong>Espejo:</strong> cv2.flip(frame, 1) para vista natural</li>
    <li><strong>Detección:</strong> YuNet setInputSize → detect → bbox mayor</li>
    <li><strong>Guía visual:</strong> Posición/tamaño rostro → color óvalo (rojo/amarillo/verde)</li>
    <li><strong>Anti-spoof (cada 5 frames):</strong> MiniFASNetV2 recorte 2.7x → scores [foto, real, video]</li>
    <li><strong>Prueba vida (estado VIDA):</strong> MediaPipe FaceLandmarker → EAR + blendshape + giro</li>
    <li><strong>Reconocimiento (estado RECONOCER):</strong> SFace alignCrop → AuraFace feature → coseno vs BD</li>
    <li><strong>Decisión:</strong> Umbral 0.35 (AuraFace) → PERMITIDO / DENEGADO_*</li>
    <li><strong>Acción:</strong> Relé GPIO 1s (PERMITIDO) + log BD accesos</li>
    <li><strong>Render:</strong> interfaz_cv.dibujar(frame, info) → cv2.imshow</li>
  </ol>
</div>

<div class="state-machine">
  <h2>Máquina de Estados</h2>
  <div class="mermaid">
stateDiagram-v2
    [*] --> ESPERANDO
    ESPERANDO --> VIDA : Rostro detectado
    VIDA --> ESPERANDO : Rostro perdido / Timeout 10s
    VIDA --> RECONOCER : 3 retos completados
    RECONOCER --> ESPERANDO : Rostro perdido
    RECONOCER --> RESULTADO : Match / No match / Membresía vencida / Spoof
    RESULTADO --> ESPERANDO : 3s transcurridos
    
    state VIDA {
        [*] --> RETO_GIRO_IZQ
        RETO_GIRO_IZQ --> RETO_GIRO_DER : 3 frames OK + pausa 1s
        RETO_GIRO_DER --> RETO_PARPADEO : 3 frames OK + pausa 1s
        RETO_PARPADEO --> [*] : 1 parpadeo detectado
    }
  </div>
</div>

<style>
.page-header { text-align: center; margin-bottom: 2rem; padding-bottom: 1rem; border-bottom: 1px solid #30363d; }
.page-header h1 { margin: 0 0 0.5rem; color: #e6edf3; }
.page-header p { color: #8b949e; margin: 0; }

.architecture-diagram { margin-bottom: 3rem; }
.architecture-diagram h2 { color: #e6edf3; margin-bottom: 1rem; }
.mermaid { background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 1.5rem; overflow-x: auto; }

.modules { margin-bottom: 3rem; }
.modules h2 { color: #e6edf3; margin-bottom: 1.5rem; }
.module-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem; }
.module-card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1.5rem; }
.module-card h3 { margin: 0 0 1rem; color: #e6edf3; font-size: 1.1rem; }
.module-card ul { margin: 0; padding-left: 1.25rem; color: #8b949e; line-height: 1.8; }
.module-card li { margin-bottom: 0.5rem; }

.data-flow { margin-bottom: 3rem; }
.data-flow h2 { color: #e6edf3; margin-bottom: 1rem; }
.flow-steps { padding-left: 1.25rem; color: #c9d1d9; line-height: 2; }
.flow-steps strong { color: #e6edf3; }

.state-machine { margin-bottom: 3rem; }
.state-machine h2 { color: #e6edf3; margin-bottom: 1rem; }
</style>
        <li>Salida 3 clases: Real(1) / Foto(0) / Video(2)</li>
        <li>Umbral real ≥ 0.5, confirmación 2 checks</li>
        <li>Recorte escala 2.7 alrededor bbox YuNet</li>
      </ul>
    </div>

    <div class="module-card">
      <h3>🖥️ interfaces/interfaz_cv.py</h3>
      <ul>
        <li>HUD OpenCV: corchetes, anillo, paneles laterales</li>
        <li>Colores por estado: gris/verde/rojo</li>
        <li>Barra inferior: hora + fecha</li>
        <li>FreeType para texto nítido</li>
      </ul>
    </div>

    <div class="module-card">
      <h3>🔧 herramientas/</h3>
      <ul>
        <li>registrar.py — 5 muestras cámara + promedio</li>
        <li>registrar_foto.py — 1 foto → embedding</li>
        <li>ver_bd.py — inspector BD</li>
        <li>descargar_*.py — modelos ONNX/TFLite</li>
        <li>verificar_modelos.py — test carga completa</li>
      </ul>
    </div>
  </div>
</div>