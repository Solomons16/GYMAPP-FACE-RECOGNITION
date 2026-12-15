---
layout: default
title: "Licencias"
description: "Licencias del proyecto y de terceros en GYMAPP-FACE-RECOGNITION"
permalink: /licencias/
---

<div class="page-header">
  <h1>⚖️ Licencias</h1>
  <p>Este proyecto combina una licencia restrictiva académica propia con licencias permisivas de terceros.</p>
</div>

<div class="section">
  <h2>Licencia del Proyecto (GYMAPP-FACE-RECOGNITION)</h2>
  <div class="license-box">
    <h3>LICENCIA DE USO RESTRINGIDO — Académico</h3>
    <ul>
      <li><strong>Titular:</strong> Salomon Camargo Duran</li>
      <li><strong>Institución:</strong> UDI - Universidad de Investigación y Desarrollo</li>
      <li><strong>Año:</strong> 2026</li>
      <li><strong>Semillero:</strong> SIONT</li>
    </ul>
    
    <h4>Uso Permitido</h4>
    <ul>
      <li>Evaluación del proyecto de grado por tribunal académico</li>
      <li>Revisión por docentes y pares del programa</li>
      <li>Archivo institucional de la universidad</li>
      <li>Lectura y estudio del código con fines educativos</li>
      <li>Ejecución local para verificación del prototipo</li>
      <li>Citaciones académicas con atribución completa</li>
    </ul>
    
    <h4>Restricciones Expresas</h4>
    <ul>
      <li>❌ Uso comercial, productivo o en entornos reales</li>
      <li>❌ Redistribución total o parcial (copia, forks públicos, subida a otros repos)</li>
      <li>❌ Modificación, adaptación o obras derivadas</li>
      <li>❌ Ingeniería inversa, descompilación o extracción de modelos/algoritmos</li>
      <li>❌ Eliminación de avisos de copyright y esta licencia</li>
      <li>❌ Uso de datos biométricos (embeddings) fuera de evaluación</li>
    </ul>
  </div>
</div>
<div class="section">
  <h2>Licencia del Proyecto (continuación)</h2>
  <div class="license-box">
    <h4>Datos Biométricos y Privacidad</h4>
    <ul>
      <li>El sistema almacena solo vectores matemáticos (embeddings), nunca imágenes faciales</li>
      <li>La BD SQLite (<code>datos/gymapp_facial_*.db</code>) contiene datos personales sensibles</li>
      <li>Prohibido extraer, copiar o procesar vectores fuera del contexto de evaluación</li>
      <li>El autor no cede derechos sobre datos biométricos generados durante pruebas</li>
    </ul>
    
    <h4>Contacto para Autorizaciones</h4>
    <p>Salomon Camargo Duran<br>
    GitHub: <a href="https://github.com/Solomons16" target="_blank">@Solomons16</a><br>
    LinkedIn: <a href="https://www.linkedin.com/in/salom%C3%B3n-camargo-duran-586054456/" target="_blank">salomón-camargo-duran</a><br>
    UDI - Universidad de Investigación y Desarrollo</p>
    
    <p><strong>Copyright (c) 2026 Salomon Camargo Duran. Todos los derechos reservados.</strong></p>
  </div>
  
  <p><a href="https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION/blob/main/LICENSE" target="_blank">Ver LICENSE completo en GitHub →</a></p>
</div>

<div class="section">
  <h2>Licencias de Modelos de Terceros</h2>
  <p>Todos los modelos incluidos/descargados tienen licencias permisivas (uso comercial permitido):</p>
  
  <table>
    <thead><tr><th>Modelo</th><th>Licencia</th><th>Uso Comercial</th></tr></thead>
    <tbody>
      <tr><td>YuNet</td><td>MIT / BSD-3-Clause</td><td>✅ Sí</td></tr>
      <tr><td>SFace</td><td>Apache-2.0</td><td>✅ Sí</td></tr>
      <tr><td>AuraFace</td><td>Apache-2.0</td><td>✅ Sí</td></tr>
      <tr><td>MediaPipe FaceLandmarker</td><td>Apache-2.0</td><td>✅ Sí</td></tr>
      <tr><td>MiniFASNetV2</td><td>Apache-2.0</td><td>✅ Sí</td></tr>
      <tr><td>SilentFace TFLite</td><td>Apache-2.0</td><td>✅ Sí</td></tr>
    </tbody>
  </table>
  
  <h3>Fuentes Verificadas</h3>
  <ul>
    <li>YuNet: HF OpenCV (MIT) / repo Shiqi Yu (BSD-3-Clause)</li>
    <li>SFace: OpenCV Zoo (Apache-2.0)</li>
    <li>AuraFace: fal/AuraFace-v1 HF (Apache-2.0)</li>
    <li>FaceLandmarker: Google MediaPipe (Apache-2.0)</li>
    <li>MiniFASNetV2: minivision-ai (Apache-2.0, SPDX verificado en GitHub API)</li>
  </ul>
  
  <p>Ver detalle completo en <code>licencias/LICENCIAS_MODELOS.md</code> del repositorio.</p>
</div>

<div class="section">
  <h2>Licencias de Dependencias Python</h2>
  <p>Todas las dependencias de <code>requirements.txt</code> tienen licencias permisivas:</p>
  
  <table>
    <thead><tr><th>Paquete</th><th>Licencia</th></tr></thead>
    <tbody>
      <tr><td>opencv-python / opencv-contrib-python</td><td>Apache-2.0</td></tr>
      <tr><td>mediapipe</td><td>Apache-2.0</td></tr>
      <tr><td>onnxruntime</td><td>MIT</td></tr>
      <tr><td>numpy</td><td>BSD-3-Clause AND 0BSD</td></tr>
      <tr><td>huggingface_hub</td><td>Apache-2.0</td></tr>
      <tr><td>matplotlib</td><td>PSF-like</td></tr>
      <tr><td>pillow</td><td>MIT-CMU</td></tr>
      <tr><td>protobuf</td><td>BSD-3-Clause</td></tr>
      <tr><td>absl-py</td><td>Apache-2.0</td></tr>
      <tr><td>resto (requirements.txt)</td><td>MIT / BSD / Apache-2.0 / MPL-2.0 / PSF</td></tr>
    </tbody>
  </table>
  
  <p>Generar tabla actualizada: <code>python herramientas/licencias_paquetes.py</code></p>
</div>

<div class="section">
  <h2>Resumen de Cumplimiento</h2>
  <ul>
    <li>✅ Licencia propia restrictiva académica (archivo <code>LICENSE</code>)</li>
    <li>✅ Licencias de modelos verificadas y documentadas (<code>licencias/</code>)</li>
    <li>✅ Dependencias Python todas permisivas</li>
    <li>✅ Avisos de copyright mantenidos en código y documentación</li>
    <li>✅ Sin datos biométricos en repositorio (<code>.gitignore</code> excluye <code>datos/</code>)</li>
    <li>✅ Modelos grandes no versionados (se descargan con scripts)</li>
  </ul>
</div>

<style>
.page-header { text-align: center; margin-bottom: 2rem; padding-bottom: 1rem; border-bottom: 1px solid #30363d; }
.page-header h1 { margin: 0 0 0.5rem; color: #e6edf3; }
.page-header p { color: #8b949e; margin: 0; }
.section { margin-bottom: 3rem; }
.section h2 { color: #e6edf3; margin-bottom: 1rem; }
.section h3 { color: #c9d1d9; margin: 1.5rem 0 0.5rem; }
.license-box { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 2rem; margin-bottom: 2rem; }
.license-box h3 { margin-top: 0; color: #e6edf3; }
.license-box h4 { color: #58a6ff; margin: 1.5rem 0 0.5rem; }
.license-box ul { color: #c9d1d9; line-height: 1.8; padding-left: 1.25rem; }
.license-box a { color: #58a6ff; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: 0.9rem; }
th, td { border: 1px solid #30363d; padding: 0.75rem; text-align: left; }
th { background: #21262d; color: #e6edf3; }
td { background: #161b22; color: #c9d1d9; }
a { color: #58a6ff; }
a:hover { color: #1f6feb; }
</style>