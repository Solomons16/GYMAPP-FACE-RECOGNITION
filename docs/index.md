---
layout: default
title: "GYMAPP-FACE-RECOGNITION"
description: "Sistema de control de acceso facial para gimnasios con liveness detection y anti-spoofing pasivo"
---

<div class="hero">
  <div class="hero-content">
    <div class="hero-badges">
      <span class="badge"><i class="fa-solid fa-university"></i> UDI 2026</span>
      <span class="badge"><i class="fa-solid fa-flask"></i> Semillero SIONT</span>
      <span class="badge"><i class="fa-solid fa-graduation-cap"></i> Proyecto de Grado</span>
    </div>
    <h1>GYMAPP-FACE-RECOGNITION</h1>
    <p class="hero-subtitle">Control de acceso facial para gimnasios con detección de vida (liveness) y anti-spoofing pasivo</p>
    
    <div class="hero-tech">
      <span class="tech-tag"><i class="fa-brands fa-python"></i> Python 3.11+</span>
      <span class="tech-tag"><i class="fa-solid fa-camera"></i> OpenCV 4.8</span>
      <span class="tech-tag"><i class="fa-solid fa-microchip"></i> ONNX Runtime</span>
      <span class="tech-tag"><i class="fa-solid fa-brain"></i> MediaPipe</span>
      <span class="tech-tag"><i class="fa-solid fa-database"></i> SQLite</span>
      <span class="tech-tag"><i class="fa-solid fa-scale-balanced"></i> Apache-2.0</span>
    </div>

    <div class="hero-actions">
      <a href="https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION" class="btn btn-primary" target="_blank" rel="noopener">
        <i class="fa-brands fa-github"></i> Ver en GitHub
      </a>
      <a href="{{ '/arquitectura/' | relative_url }}" class="btn btn-secondary">
        <i class="fa-solid fa-sitemap"></i> Arquitectura
      </a>
      <a href="{{ '/instalacion/' | relative_url }}" class="btn btn-secondary">
        <i class="fa-solid fa-download"></i> Instalación
      </a>
    </div>
  </div>
</div>

<hr class="section-divider">

<div class="features">
  <article class="feature-card" style="animation-delay:.1s">
    <div class="feature-icon"><i class="fa-solid fa-eye"></i></div>
    <h3>Detección Facial Robusta</h3>
    <p>YuNet (ONNX) optimizado para CPU. Bboxes + 5 landmarks en tiempo real con score ≥ 0.85.</p>
  </article>
  <article class="feature-card" style="animation-delay:.2s">
    <div class="feature-icon"><i class="fa-solid fa-brain"></i></div>
    <h3>Embeddings de Alta Calidad</h3>
    <p>AuraFace (ResNet100, 512-d) + SFace para alineación. Vectores normalizados L2, umbral 0.35.</p>
  </article>
  <article class="feature-card" style="animation-delay:.3s">
    <div class="feature-icon"><i class="fa-solid fa-eye-blink"></i></div>
    <h3>Prueba de Vida Activa</h3>
    <p>MediaPipe FaceLandmarker: parpadeo (EAR + blendshape) + giros de cabeza calibrados dinámicamente.</p>
  </article>
  <article class="feature-card" style="animation-delay:.4s">
    <div class="feature-icon"><i class="fa-solid fa-shield-halved"></i></div>
    <h3>Anti-Spoofing Pasivo</h3>
    <p>MiniFASNetV2 clasifica Real / Foto / Video cada 5 frames. Decisión robusta con movimiento facial.</p>
  </article>
  <article class="feature-card" style="animation-delay:.5s">
    <div class="feature-icon"><i class="fa-solid fa-database"></i></div>
    <h3>Base de Datos Local Segura</h3>
    <p>SQLite WAL + Lock thread-safe. Solo vectores (embeddings), nunca imágenes. Tablas: personas, accesos, pruebas_vida.</p>
  </article>
  <article class="feature-card" style="animation-delay:.6s">
    <div class="feature-icon"><i class="fa-solid fa-gears"></i></div>
    <h3>Arquitectura Modular</h3>
    <p>Separación clara: <code>nucleo/</code> (lógica), <code>interfaces/</code> (UI), <code>herramientas/</code> (CLI). Fácil de auditar y extender.</p>
  </article>
</div>

<section class="screenshots">
  <h2 style="text-align:center;margin-bottom:2rem"><i class="fa-solid fa-desktop"></i> Interfaz de Control de Acceso</h2>
  <div class="screenshot-grid">
    <article class="screenshot-card" style="animation-delay:.1s">
      <div class="screenshot-thumb">
        <img src="{{ '/assets/images/hud-permitido.png' | relative_url }}" alt="HUD Acceso Permitido" loading="lazy">
        <span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-family:var(--font-mono);font-size:.8rem;">[HUD Permitido - Verde]</span>
      </div>
      <p class="screenshot-caption"><i class="fa-solid fa-check-circle" style="color:var(--success);margin-right:.5rem"></i> Acceso Permitido — Puerta Abierta</p>
    </article>
    <article class="screenshot-card" style="animation-delay:.2s">
      <div class="screenshot-thumb">
        <img src="{{ '/assets/images/hud-denegado.png' | relative_url }}" alt="HUD Acceso Denegado" loading="lazy">
        <span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-family:var(--font-mono);font-size:.8rem;">[HUD Denegado - Rojo]</span>
      </div>
      <p class="screenshot-caption"><i class="fa-solid fa-xmark-circle" style="color:var(--danger);margin-right:.5rem"></i> Acceso Denegado — Foto/Video Detectado</p>
    </article>
    <article class="screenshot-card" style="animation-delay:.3s">
      <div class="screenshot-thumb">
        <img src="{{ '/assets/images/retos.png' | relative_url }}" alt="Panel Retos Activo" loading="lazy">
        <span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-family:var(--font-mono);font-size:.8rem;">[Panel Retos Activo]</span>
      </div>
      <p class="screenshot-caption"><i class="fa-solid fa-hourglass-half" style="color:var(--warning);margin-right:.5rem"></i> Prueba de Vida — Retos en Progreso</p>
    </article>
    <article class="screenshot-card" style="animation-delay:.4s">
      <div class="screenshot-thumb">
        <img src="{{ '/assets/images/terminal.png' | relative_url }}" alt="Terminal Instalación" loading="lazy">
        <span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-family:var(--font-mono);font-size:.8rem;">[Terminal Instalación]</span>
      </div>
      <p class="screenshot-caption"><i class="fa-solid fa-terminal" style="color:var(--udi-gold);margin-right:.5rem"></i> Instalación y Verificación de Modelos</p>
    </article>
  </div>
  <p style="text-align:center;margin-top:1.5rem;color:var(--text-muted);font-size:.875rem"><em>Reemplaza placeholders en <code>docs/assets/images/</code> con capturas reales (16:10 recomendado)</em></p>
</section>

<hr class="section-divider">

<section class="quick-start">
  <h2><i class="fa-solid fa-rocket-launch"></i> Inicio Rápido</h2>
  <pre><code class="language-bash"># 1. Clonar repositorio
git clone https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION.git
cd GYMAPP-FACE-RECOGNITION

# 2. Entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 3. Dependencias
pip install -r requirements.txt

# 4. Descargar modelos IA
python herramientas/descargar_modelos.py
python herramientas/descargar_face_landmarker.py
python herramientas/descargar_anti_spoof.py

# 5. Verificar
python herramientas/verificar_modelos.py
# Debe salir: TODO OK

# 6. Ejecutar control de acceso
python verificar.py</code></pre>
</section>

<hr class="section-divider">
<hr class="section-divider">
<section>
  <h2 style="text-align:center;margin-bottom:2rem"><i class="fa-solid fa-link"></i> Enlaces Rápidos</h2>
  <div class="links-grid">
    <a href="https://github.com/Solomons16/GYMAPP-FACE-RECOGNITION" target="_blank" rel="noopener" class="link-card">
      <div class="link-icon"><i class="fa-brands fa-github"></i></div>
      <div class="link-text"><h4>Repositorio GitHub</h4><p>Código fuente, issues, releases</p></div>
    </a>
    <a href="{{ '/arquitectura/' | relative_url }}" class="link-card">
      <div class="link-icon"><i class="fa-solid fa-sitemap"></i></div>
      <div class="link-text"><h4>Arquitectura del Sistema</h4><p>Diagramas, módulos, flujo de datos</p></div>
    </a>
    <a href="{{ '/instalacion/' | relative_url }}" class="link-card">
      <div class="link-icon"><i class="fa-solid fa-download"></i></div>
      <div class="link-text"><h4>Guía de Instalación</h4><p>Pasos detallados + troubleshooting</p></div>
    </a>
    <a href="{{ '/uso/' | relative_url }}" class="link-card">
      <div class="link-icon"><i class="fa-solid fa-gamepad"></i></div>
      <div class="link-text"><h4>Uso y Comandos</h4><p>Control acceso, registro, diagnóstico</p></div>
    </a>
    <a href="{{ '/modelos/' | relative_url }}" class="link-card">
      <div class="link-icon"><i class="fa-solid fa-microchip"></i></div>
      <div class="link-text"><h4>Modelos y Licencias</h4><p>6 modelos IA + licencias verificadas</p></div>
    </a>
    <a href="{{ '/licencias/' | relative_url }}" class="link-card">
      <div class="link-icon"><i class="fa-solid fa-scale-balanced"></i></div>
      <div class="link-text"><h4>Licencias</h4><p>Proyecto + terceros + dependencias</p></div>
    </a>
  </div>
</section>

<hr class="section-divider">

<footer class="footer">
  <div class="footer-links">
    <a href="https://github.com/Solomons16" target="_blank" rel="noopener"><i class="fa-brands fa-github"></i> @Solomons16</a>
    <a href="https://www.linkedin.com/in/salom%C3%B3n-camargo-duran-586054456/" target="_blank" rel="noopener"><i class="fa-brands fa-linkedin"></i> LinkedIn</a>
    <span><i class="fa-solid fa-university"></i> UDI — Universidad de Investigación y Desarrollo</span>
    <span><i class="fa-solid fa-flask"></i> Semillero SIONT</span>
  </div>
  <p class="footer-copyright">© 2026 Salomon Camargo Duran · Licencia académica restringida · <a href="{{ '/licencias/' | relative_url }}">Ver términos</a></p>
</footer>

<!-- Theme Toggle -->
<button class="theme-toggle" aria-label="Cambiar tema" data-theme="dark">
  <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
  <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
</button>

<!-- Font Awesome -->
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css" integrity="sha512-DTOQO9RWCH3ppGqcWaEA1BIZOC6xxalwEsw9c2QQeAIftl+Vegovlnee1c9QX4TctnWMn13TZye+giMm8e2LwA==" crossorigin="anonymous" referrerpolicy="no-referrer" />

<!-- Google Fonts: Inter + JetBrains Mono -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">

<!-- Custom CSS -->
<link rel="stylesheet" href="{{ '/assets/css/custom.css' | relative_url }}">

<!-- Theme Toggle JS -->
<script>
(function(){const t=document.querySelector('.theme-toggle');const k='gymapp-theme';const saved=localStorage.getItem(k)||'dark';document.documentElement.setAttribute('data-theme',saved);t.setAttribute('data-theme',saved);t.addEventListener('click',()=>{const n=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';document.documentElement.setAttribute('data-theme',n);t.setAttribute('data-theme',n);localStorage.setItem(k,n);});})();
</script>
