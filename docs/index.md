---
layout: default
title: "GYMAPP-FACE-RECOGNITION"
description: "Sistema de control de acceso facial para gimnasios con liveness detection y anti-spoofing pasivo"
---

<div class="hero">
  <div class="hero-content">
    <div class="hero-badge">
      <span class="badge-udi">UDI 2026</span>
      <span class="badge-semillero">Semillero SIONT</span>
      <span class="badge-academic">Proyecto de Grado</span>
    </div>
    <h1>GYMAPP-FACE-RECOGNITION</h1>
    <p class="hero-subtitle">Control de acceso facial para gimnasios con detección de vida (liveness) y anti-spoofing pasivo</p>
    <div class="hero-tech">
      <span class="tech-tag">Python 3.11+</span>
      <span class="tech-tag">OpenCV 4.8</span>
      <span class="tech-tag">ONNX Runtime</span>
      <span class="tech-tag">MediaPipe</span>
      <span class="tech-tag">SQLite</span>
      <span class="tech-tag">Apache-2.0</span>
    </div>
    <div class="hero-actions">
      <a href="https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION" class="btn btn-primary" target="_blank">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.536-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>
        Ver en GitHub
      </a>
      <a href="{{ '/arquitectura/' | relative_url }}" class="btn btn-secondary">Ver Arquitectura</a>
      <a href="{{ '/instalacion/' | relative_url }}" class="btn btn-secondary">Instalación</a>
    </div>
  </div>
</div>

<div class="features">
  <div class="feature">
    <div class="feature-icon">🔍</div>
    <h3>Detección Facial Robusta</h3>
    <p>YuNet (OpenCV) para detección de rostros en tiempo real, optimizado para CPU.</p>
  </div>
  <div class="feature">
    <div class="feature-icon">🧠</div>
    <h3>Embeddings de Alta Calidad</h3>
    <p>AuraFace (ONNX) + SFace para vectores 512-d discriminativos y normalizados.</p>
  </div>
  <div class="feature">
    <div class="feature-icon">👁️</div>
    <h3>Prueba de Vida Activa</h3>
    <p>MediaPipe FaceLandmarker: parpadeo (EAR + blendshape) + giros de cabeza calibrados.</p>
  </div>
  <div class="feature">
    <div class="feature-icon">🛡️</div>
    <h3>Anti-Spoofing Pasivo</h3>
    <p>MiniFASNetV2 clasifica foto/video/persona real cada 5 frames con decisión robusta.</p>
  </div>
  <div class="feature">
    <div class="feature-icon">💾</div>
    <h3>Base de Datos Local Segura</h3>
    <p>SQLite con WAL + Lock thread-safe. Solo vectores (embeddings), nunca imágenes.</p>
  </div>
  <div class="feature">
    <div class="feature-icon">⚙️</div>
    <h3>Arquitectura Modular</h3>
    <p>Separación clara: núcleo, interfaces, herramientas. Fácil de extender y auditar.</p>
  </div>
</div>
<div class="screenshots">
  <h2>Interfaz de Control de Acceso</h2>
  <div class="screenshot-grid">
    <div class="screenshot-item">
      <div class="screenshot-placeholder" style="background: linear-gradient(135deg, #0d1117 0%, #161b22 100%); border: 2px solid #30363d; display: flex; align-items: center; justify-content: center; color: #8b949e; font-family: monospace; min-height: 200px;">
        [Captura HUD Permitido - Verde]
      </div>
      <p class="screenshot-caption">Acceso Permitido — Puerta Abierta</p>
    </div>
    <div class="screenshot-item">
      <div class="screenshot-placeholder" style="background: linear-gradient(135deg, #0d1117 0%, #161b22 100%); border: 2px solid #30363d; display: flex; align-items: center; justify-content: center; color: #8b949e; font-family: monospace; min-height: 200px;">
        [Captura HUD Denegado - Rojo]
      </div>
      <p class="screenshot-caption">Acceso Denegado — Foto/Video Detectado</p>
    </div>
    <div class="screenshot-item">
      <div class="screenshot-placeholder" style="background: linear-gradient(135deg, #0d1117 0%, #161b22 100%); border: 2px solid #30363d; display: flex; align-items: center; justify-content: center; color: #8b949e; font-family: monospace; min-height: 200px;">
        [Panel Retos Activo]
      </div>
      <p class="screenshot-caption">Prueba de Vida — Retos en Progreso</p>
    </div>
    <div class="screenshot-item">
      <div class="screenshot-placeholder" style="background: linear-gradient(135deg, #0d1117 0%, #161b22 100%); border: 2px solid #30363d; display: flex; align-items: center; justify-content: center; color: #8b949e; font-family: monospace; min-height: 200px;">
        [Terminal Instalación]
      </div>
      <p class="screenshot-caption">Instalación y Verificación de Modelos</p>
    </div>
  </div>
  <p class="screenshot-note"><em>Reemplaza los placeholders con capturas reales en <code>assets/images/</code></em></p>
</div>
<div class="quick-start">
  <h2>Inicio Rápido</h2>
  <pre><code class="language-bash"># Clonar repositorio
git clone https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION.git
cd GYMAPP-FACE-RECOGNITION

# Entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# Dependencias
pip install -r requirements.txt

# Descargar modelos (requerido)
python herramientas/descargar_modelos.py
python herramientas/descargar_face_landmarker.py
python herramientas/descargar_anti_spoof.py

# Verificar
python herramientas/verificar_modelos.py
# Debe salir: TODO OK

# Ejecutar control de acceso
python verificar.py</code></pre>
</div>

<div class="links">
  <h2>Enlaces</h2>
  <ul>
    <li><a href="https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION" target="_blank">📦 Repositorio GitHub</a></li>
    <li><a href="{{ '/arquitectura/' | relative_url }}">🏗️ Arquitectura del Sistema</a></li>
    <li><a href="{{ '/instalacion/' | relative_url }}">📦 Guía de Instalación Detallada</a></li>
    <li><a href="{{ '/uso/' | relative_url }}">🎮 Modos de Uso y Comandos</a></li>
    <li><a href="{{ '/modelos/' | relative_url }}">🤖 Modelos y Licencias</a></li>
    <li><a href="{{ '/licencias/' | relative_url }}">⚖️ Licencia del Proyecto</a></li>
  </ul>
</div>

<div class="footer-info">
  <p><strong>Autor:</strong> Salomon Camargo Duran</p>
  <p><strong>Institución:</strong> UDI - Universidad de Investigación y Desarrollo</p>
  <p><strong>Semillero:</strong> SIONT</p>
  <p><strong>Año:</strong> 2026</p>
  <p><strong>Licencia:</strong> Uso académico restringido — Ver <a href="{{ '/licencias/' | relative_url }}">LICENSE</a></p>
  <p><a href="https://github.com/Solomons16" target="_blank">GitHub: @Solomons16</a> | <a href="https://www.linkedin.com/in/salom%C3%B3n-camargo-duran-586054456/" target="_blank">LinkedIn</a></p>
</div>

<style>
.hero { background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #0d1117 100%); border: 1px solid #30363d; border-radius: 12px; padding: 3rem 2rem; margin-bottom: 3rem; text-align: center; }
.hero-badge { margin-bottom: 1rem; }
.hero-badge .badge-udi, .hero-badge .badge-semillero, .hero-badge .badge-academic { display: inline-block; padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 600; margin: 0 0.25rem; }
.badge-udi { background: #1f6feb; color: white; }
.badge-semillero { background: #238636; color: white; }
.badge-academic { background: #9e6a03; color: white; }
.hero h1 { font-size: 2.5rem; font-weight: 700; margin: 0.5rem 0; color: #e6edf3; }
.hero-subtitle { font-size: 1.25rem; color: #8b949e; margin: 1rem 0 2rem; max-width: 600px; margin-left: auto; margin-right: auto; }
.hero-tech { margin: 1.5rem 0; }
.tech-tag { display: inline-block; padding: 0.375rem 0.875rem; background: #21262d; border: 1px solid #30363d; border-radius: 6px; font-size: 0.875rem; color: #e6edf3; margin: 0.25rem; }
.hero-actions { margin-top: 2rem; }
.btn { display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.75rem 1.5rem; border-radius: 6px; font-weight: 600; text-decoration: none; transition: all 0.2s; margin: 0.5rem; }
.btn-primary { background: #238636; color: white; border: none; }
.btn-primary:hover { background: #2ea043; }
.btn-secondary { background: transparent; color: #58a6ff; border: 1px solid #30363d; }
.btn-secondary:hover { background: #1f6feb; color: white; border-color: #1f6feb; }
.features { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem; margin-bottom: 3rem; }
.feature { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1.5rem; transition: border-color 0.2s, transform 0.2s; }
.feature:hover { border-color: #1f6feb; transform: translateY(-2px); }
.feature-icon { font-size: 2rem; margin-bottom: 0.75rem; }
.feature h3 { margin: 0 0 0.5rem; color: #e6edf3; }
.feature p { margin: 0; color: #8b949e; font-size: 0.9rem; line-height: 1.5; }
.screenshots { margin-bottom: 3rem; }
.screenshots h2 { margin-bottom: 1.5rem; color: #e6edf3; }
.screenshot-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem; }
.screenshot-item { text-align: center; }
.screenshot-placeholder { border-radius: 8px; margin-bottom: 0.75rem; font-size: 0.875rem; }
.screenshot-caption { color: #8b949e; font-size: 0.875rem; font-weight: 500; }
.screenshot-note { text-align: center; color: #6e7681; font-size: 0.875rem; margin-top: 1rem; }
.quick-start { margin-bottom: 3rem; }
.quick-start h2 { margin-bottom: 1rem; color: #e6edf3; }
.quick-start pre { background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 1.5rem; overflow-x: auto; }
.quick-start code { color: #e6edf3; font-family: 'SF Mono', 'Fira Code', monospace; font-size: 0.875rem; line-height: 1.6; }
.links { margin-bottom: 3rem; }
.links h2 { margin-bottom: 1rem; color: #e6edf3; }
.links ul { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 0.75rem; }
.links li { background: #161b22; border: 1px solid #30363d; border-radius: 6px; padding: 0.75rem 1rem; transition: border-color 0.2s; }
.links li:hover { border-color: #1f6feb; }
.links a { color: #58a6ff; text-decoration: none; font-weight: 500; }
.links a:hover { color: #1f6feb; text-decoration: underline; }
.footer-info { border-top: 1px solid #30363d; padding-top: 2rem; text-align: center; color: #8b949e; font-size: 0.875rem; line-height: 1.8; }
.footer-info a { color: #58a6ff; }
.footer-info a:hover { color: #1f6feb; }
@media (max-width: 768px) { .hero { padding: 2rem 1rem; } .hero h1 { font-size: 2rem; } .hero-subtitle { font-size: 1rem; } .features { grid-template-columns: 1fr; } .screenshot-grid { grid-template-columns: 1fr; } .links ul { grid-template-columns: 1fr; } }
</style>