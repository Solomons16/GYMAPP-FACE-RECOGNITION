---
layout: default
title: "Uso y Comandos"
description: "Modos de uso, comandos y controles de GYMAPP-FACE-RECOGNITION"
permalink: /uso/
---

<div class="page-header">
  <h1>🎮 Uso y Comandos</h1>
  <p>Todos los comandos se ejecutan desde la raíz del proyecto con el entorno virtual activo.</p>
</div>

<div class="section">
  <h2>Control de Acceso (Principal)</h2>
  <table>
    <thead><tr><th>Comando</th><th>Descripción</th></tr></thead>
    <tbody>
      <tr><td><code>python verificar.py</code></td><td>Cámara por defecto (índice 0), ventana interactiva</td></tr>
      <tr><td><code>python verificar.py 1</code></td><td>Cámara específica (índice 1, 2, etc.)</td></tr>
      <tr><td><code>python verificar.py video.mp4</code></td><td>Procesar archivo de video</td></tr>
      <tr><td><code>python verificar.py video.mp4 --headless datos/capturas</code></td><td>Modo headless: sin ventana, guarda frames en carpeta</td></tr>
    </tbody>
  </table>
  <h3>Controles en Ventana</h3>
  <ul>
    <li><kbd>Q</kbd> o <kbd>ESC</kbd> — Salir</li>
  </ul>
</div>

<div class="section">
  <h2>Registro de Socios</h2>
  <table>
    <thead><tr><th>Comando</th><th>Descripción</th></tr></thead>
    <tbody>
      <tr><td><code>python herramientas/registrar.py</code></td><td>Cámara: 5 capturas (ESPACIO), ESC cancela</td></tr>
      <tr><td><code>python herramientas/registrar_foto.py</code></td><td>Desde archivo: pide ruta, nombre, fecha (AAAA-MM-DD)</td></tr>
    </tbody>
  </table>
  <p>Guarda <strong>solo el vector promedio</strong> (norma 1) en SQLite. Nunca imágenes.</p>
</div>

<div class="section">
  <h2>Diagnóstico y Utilidades</h2>
  <table>
    <thead><tr><th>Comando</th><th>Descripción</th></tr></thead>
    <tbody>
      <tr><td><code>python herramientas/ver_bd.py</code></td><td>Ver personas y accesos en BD</td></tr>
      <tr><td><code>python herramientas/prueba_camara.py</code></td><td>Test cámara + FPS (Q sale)</td></tr>
      <tr><td><code>python herramientas/listar_camaras.py</code></td><td>Índices de cámara disponibles</td></tr>
      <tr><td><code>python herramientas/prueba_antispoof.py</code></td><td>Test anti-spoof (fotos + webcam 8s)</td></tr>
      <tr><td><code>python herramientas/check_versiones.py</code></td><td>Versiones de paquetes instalados</td></tr>
      <tr><td><code>python herramientas/listar_auraface.py</code></td><td>Info del modelo AuraFace</td></tr>
      <tr><td><code>python herramientas/verificar_modelos.py</code></td><td>Verifica carga de todos los modelos (TODO OK)</td></tr>
      <tr><td><code>python herramientas/descargar_modelos.py</code></td><td>Descarga YuNet, SFace, AuraFace</td></tr>
      <tr><td><code>python herramientas/descargar_face_landmarker.py</code></td><td>Descarga MediaPipe FaceLandmarker</td></tr>
      <tr><td><code>python herramientas/descargar_anti_spoof.py</code></td><td>Descarga MiniFASNetV2</td></tr>
      <tr><td><code>python herramientas/licencias_paquetes.py</code></td><td>Genera tabla licencias dependencias</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Interfaz HUD (verificar.py)</h2>
  <h3>Estados Visuales</h3>
  <ul>
    <li><strong>ESPERANDO</strong> (gris): Buscando rostro...</li>
    <li><strong>VIDA</strong> (amarillo): Retos activos — giro izq/der + parpadeo</li>
    <li><strong>RECONOCER</strong> (azul): Verificando identidad</li>
    <li><strong>RESULTADO</strong>: Verde (PERMITIDO) / Rojo (DENEGADO_*)</li>
  </ul>
  
  <h3>Códigos de Resultado</h3>
  <table>
    <thead><tr><th>Código</th><th>Significado</th><th>Color</th></tr></thead>
    <tbody>
      <tr><td>PERMITIDO</td><td>Acceso concedido, puerta 1s</td><td>Verde</td></tr>
      <tr><td>DENEGADO_MEMBRESIA_VENCIDA</td><td>Socio registrado, membresía vencida</td><td>Rojo</td></tr>
      <tr><td>DENEGADO_NO_REGISTRADO</td><td>Rostro no coincide con nadie</td><td>Rojo</td></tr>
      <tr><td>DENEGADO_SIN_PRUEBA_DE_VIDA</td><td>Timeout 10s en retos</td><td>Rojo</td></tr>
      <tr><td>DENEGADO_FOTO</td><td>Anti-spoof detecta foto/pantalla estática</td><td>Rojo</td></tr>
      <tr><td>DENEGADO_VIDEO</td><td>Anti-spoof detecta video/replay</td><td>Rojo</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Modo Headless (Automatización)</h2>
  <pre><code>python verificar.py video.mp4 --headless datos/capturas</code></pre>
  <ul>
    <li>Guarda PNG por transición de estado en carpeta indicada</li>
    <li>Log en consola con timestamps</li>
    <li>Al final imprime últimos 10 accesos de la BD</li>
    <li>Útil para testing con videos grabados</li>
  </ul>
</div>

<style>
.page-header { text-align: center; margin-bottom: 2rem; padding-bottom: 1rem; border-bottom: 1px solid #30363d; }
.page-header h1 { margin: 0 0 0.5rem; color: #e6edf3; }
.page-header p { color: #8b949e; margin: 0; }
.section { margin-bottom: 3rem; }
.section h2 { color: #e6edf3; margin-bottom: 1rem; }
.section h3 { color: #c9d1d9; margin: 1.5rem 0 0.5rem; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: 0.9rem; }
th, td { border: 1px solid #30363d; padding: 0.75rem; text-align: left; }
th { background: #21262d; color: #e6edf3; }
td { background: #161b22; color: #c9d1d9; }
pre { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 1rem; overflow-x: auto; }
code { color: #e6edf3; font-family: 'SF Mono', 'Fira Code', monospace; font-size: 0.875rem; }
kbd { background: #21262d; border: 1px solid #30363d; border-radius: 4px; padding: 0.125rem 0.375rem; font-family: monospace; }
ul { color: #c9d1d9; line-height: 1.8; padding-left: 1.25rem; }
</style>