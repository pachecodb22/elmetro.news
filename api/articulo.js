<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>El Metropolitano — Periodismo, Análisis y Actualidad</title>
  <meta name="description" content="Diario digital dedicado al diarismo riguroso, la reportería de profundidad, el análisis plural y los formatos sonoros." />
  <link rel="canonical" href="https://elmetro-news-9rkg.vercel.app/" />
  <!-- Favicon Monograma El Metropolitano -->
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
  <link rel="apple-touch-icon" href="/favicon.svg" />
  <!-- Open Graph / Redes Sociales -->
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="El Metropolitano" />
  <meta property="og:title" content="El Metropolitano — Periodismo, Análisis y Actualidad" />
  <meta property="og:description" content="Diarismo, reportería de profundidad y análisis independiente." />
  <meta property="og:url" content="https://elmetro-news-9rkg.vercel.app/" />

  <!-- Verificación Google Search Console -->
  <meta name="google-site-verification" content="JS5pEmZSxrQMBMjjRotb9XD0mtI8giU0ww4yp5YbImU" />

  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Merriweather:ital,wght@0,400;0,700;0,900;1,400;1,700&display=swap" rel="stylesheet">
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            rey: '#1D4ED8',
            marino: '#0F172A',
            amarillo: '#FEF9C3',
            tinta: '#111827',
          },
          fontFamily: {
            serif: ['Merriweather', 'Georgia', 'serif'],
            sans: ['Inter', 'system-ui', 'sans-serif'],
          }
        }
      }
    }
  </script>
  <style>
    body { color: #111827; background-color: #FFFFFF; -webkit-font-smoothing: antialiased; }
    .double-rule { border-top: 3px solid #0F172A; border-bottom: 1px solid #0F172A; height: 6px; }

    /* CINTILLO CORREDIZO ESTILO CNN */
    @keyframes tickerDesplazar {
      0% { transform: translateX(0); }
      100% { transform: translateX(-50%); }
    }
    .ticker-wrap {
      overflow: hidden;
      flex: 1;
      position: relative;
      mask-image: linear-gradient(to right, transparent, black 2%, black 98%, transparent);
      -webkit-mask-image: linear-gradient(to right, transparent, black 2%, black 98%, transparent);
    }
    .ticker-track {
      display: inline-flex;
      width: max-content;
      white-space: nowrap;
      animation: tickerDesplazar 38s linear infinite;
    }
    .ticker-wrap:hover .ticker-track {
      animation-play-state: paused;
    }
    details > summary { list-style: none; }
    details > summary::-webkit-details-marker { display: none; }
  </style>
</head>
<body class="font-sans bg-white text-tinta selection:bg-rey selection:text-white">

  <!-- BARRA SUPERIOR INSTITUCIONAL -->
  <div class="bg-marino text-white text-xs py-2 px-3 sm:px-4">
    <div class="max-w-7xl mx-auto flex flex-nowrap justify-between items-center gap-2">
      <div class="flex items-center space-x-2 sm:space-x-3 min-w-0">
        <span id="fecha-actual" class="text-slate-300 font-medium text-[10px] sm:text-xs truncate"></span>
        <span class="text-slate-600 hidden sm:inline">|</span>
        <span class="uppercase tracking-wider font-semibold text-amber-200 hidden sm:inline">Edición Digital</span>
      </div>

      <!-- BOTONES EN MÓVIL / TABLET (< lg): AL LADO DE LA FECHA -->
      <div class="flex lg:hidden items-center space-x-1.5 shrink-0">
        <button onclick="abrirModalApoyanos()" class="bg-amarillo hover:bg-amber-200 text-marino font-extrabold px-2 py-1 rounded text-[10px] sm:text-[11px] tracking-wide transition flex items-center gap-1 shadow-sm border border-amber-300 whitespace-nowrap">
          <span>💛 Apóyanos</span>
        </button>
        <a href="#podcast-section" onclick="filtrarSeccion('Podcast')" class="bg-white hover:bg-slate-100 text-marino font-bold px-2 py-1 rounded text-[10px] sm:text-[11px] tracking-wide transition flex items-center gap-1 shadow-sm border border-slate-200 whitespace-nowrap">
          <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 rounded-full bg-rey inline-block animate-pulse"></span>
          <span>Podcast</span>
        </a>
      </div>

      <!-- BOTONES EN BARRA SUPERIOR: ESCRITORIO (lg+) -->
      <div class="hidden lg:flex items-center space-x-3 shrink-0">
        <!-- BOTÓN DESPLEGABLE PDF / IMAGEN / COMPARTIR -->
        <div id="contenedor-descarga-desktop" class="relative">
          <button id="btn-descargar-pdf" onclick="toggleMenuDescarga('menu-descarga-desktop', event)" class="bg-rey hover:bg-blue-600 text-white font-bold px-3 py-1 rounded text-[11px] tracking-wide transition flex items-center gap-1.5 shadow-sm">
            <span>📥 Descarga El Periódico aquí</span>
            <span class="text-[10px]">▾</span>
          </button>
          <div id="menu-descarga-desktop" class="hidden absolute right-0 mt-1.5 w-64 bg-white border-2 border-marino rounded shadow-xl z-50 py-1.5 text-tinta">
            <div class="px-3 py-1 text-[9px] font-extrabold uppercase tracking-wider text-slate-400">Primera Plana</div>
            <button onclick="cerrarMenusDescarga(); generarEdicion('pdf');" class="w-full text-left px-3 py-2 hover:bg-slate-100 transition flex items-start gap-2">
              <span class="text-sm leading-none">📄</span>
              <div>
                <div class="text-xs font-extrabold text-marino">Descargar en PDF</div>
                <div class="text-[10px] text-slate-500">Con enlaces interactivos a la web</div>
              </div>
            </button>
            <button onclick="cerrarMenusDescarga(); generarEdicion('png');" class="w-full text-left px-3 py-2 hover:bg-slate-100 transition flex items-start gap-2 border-t border-slate-100">
              <span class="text-sm leading-none">🖼️</span>
              <div>
                <div class="text-xs font-extrabold text-rey">Descargar como Imagen</div>
                <div class="text-[10px] text-slate-500">PNG en alta nitidez</div>
              </div>
            </button>
            <button onclick="cerrarMenusDescarga(); compartirPrimeraPlana();" class="w-full text-left px-3 py-2 bg-amber-50/70 hover:bg-amarillo transition flex items-start gap-2 border-t border-slate-200">
              <span class="text-sm leading-none">📲</span>
              <div>
                <div class="text-xs font-extrabold text-marino">Compartir Primera Plana</div>
                <div class="text-[10px] text-slate-600">Enviar imagen por WhatsApp o redes</div>
              </div>
            </button>
          </div>
        </div>

        <button id="btn-apoyanos" onclick="abrirModalApoyanos()" class="bg-amarillo hover:bg-amber-200 text-marino font-extrabold px-3 py-1 rounded text-[11px] tracking-wide transition flex items-center gap-1 shadow-sm border border-amber-300">
          <span>💛 Apóyanos</span>
        </button>
        <a href="#podcast-section" onclick="filtrarSeccion('Podcast')" class="bg-white hover:bg-slate-100 text-marino font-bold px-3 py-1 rounded text-[11px] tracking-wide transition flex items-center gap-1.5 shadow-sm border border-slate-200">
          <span class="w-2 h-2 rounded-full bg-rey inline-block animate-pulse"></span>
          <span>Podcast</span>
        </a>
      </div>
    </div>
  </div>

  <!-- CABECERA CON ESPACIOS PUBLICITARIOS LATERALES -->
  <header class="max-w-7xl mx-auto px-4 pt-6 pb-4">
    <div class="flex flex-col lg:flex-row items-center justify-between gap-4 pb-5">

      <!-- ESPACIO PUBLICITARIO IZQUIERDO (240x90 px -> ENLAZA AL MEDIA KIT) -->
      <a id="ad-header-izq" href="/mediakit.html" class="hidden lg:flex w-60 h-[90px] shrink-0 border border-dashed border-slate-300 bg-slate-50/80 hover:border-rey transition rounded flex-col items-center justify-center text-center px-3 group">
        <span class="text-[9px] uppercase tracking-[0.2em] text-slate-400 font-bold">Publicidad · 240×90</span>
        <span class="mt-1 text-xs font-serif font-bold text-marino group-hover:text-rey transition leading-tight">
          Anuncia tu marca aquí
        </span>
        <span class="text-[10px] text-rey font-semibold mt-0.5">Ver Media Kit y tarifas →</span>
      </a>

      <!-- LOGOTIPO CENTRAL -->
      <div class="text-center flex-1">
        <a href="/" onclick="filtrarSeccion('Todas'); return false;" class="inline-block group">
          <h1 class="font-serif font-black text-4xl sm:text-5xl md:text-6xl tracking-tight text-tinta group-hover:text-marino transition">
            EL METROPOLITANO
          </h1>
          <div class="flex items-center justify-center gap-2 mt-1.5">
            <span class="h-[2px] w-12 bg-rey"></span>
            <span class="text-[11px] uppercase tracking-[0.25em] text-rey font-bold">Periodismo en Profundidad</span>
            <span class="h-[2px] w-12 bg-rey"></span>
          </div>
        </a>
      </div>

      <!-- ESPACIO PUBLICITARIO DERECHO (240x90 px -> ENLAZA AL MEDIA KIT) -->
      <a id="ad-header-der" href="/mediakit.html" class="hidden lg:flex w-60 h-[90px] shrink-0 border border-dashed border-slate-300 bg-slate-50/80 hover:border-rey transition rounded flex-col items-center justify-center text-center px-3 group">
        <span class="text-[9px] uppercase tracking-[0.2em] text-slate-400 font-bold">Publicidad · 240×90</span>
        <span class="mt-1 text-xs font-serif font-bold text-marino group-hover:text-rey transition leading-tight">
          Anuncia tu marca aquí
        </span>
        <span class="text-[10px] text-rey font-semibold mt-0.5">Ver Media Kit y tarifas →</span>
      </a>

    </div>

    <!-- BARRA DE SECCIONES HORIZONTAL COMPLETA + BUSCADOR EN ESCRITORIO (lg+) -->
    <nav class="hidden lg:block border-y-2 border-marino bg-white sticky top-0 z-30">
      <div class="max-w-7xl mx-auto flex items-center justify-between gap-4 py-2.5 px-1">
        <div class="flex items-center flex-wrap gap-1 xl:gap-2 text-xs font-extrabold uppercase tracking-wider text-marino">
          <button onclick="filtrarSeccion('Venezuela')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Venezuela</button>
          <button onclick="filtrarSeccion('Internacional')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Internacional</button>
          <button onclick="filtrarSeccion('Deportes')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Deportes</button>
          <button onclick="filtrarSeccion('Cultura')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Cultura</button>
          <button onclick="filtrarSeccion('Opinión')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Opinión</button>
          <button onclick="filtrarSeccion('Especiales')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Especiales</button>
          <button onclick="filtrarSeccion('Podcast')" class="px-2.5 py-1 rounded hover:bg-slate-100 hover:text-rey transition">Podcast</button>
        </div>

        <!-- CAJA DE BÚSQUEDA ESCRITORIO -->
        <div class="relative w-64 shrink-0">
          <input
            type="search"
            id="input-buscador-desktop"
            oninput="buscarNoticias(this.value)"
            placeholder="Buscar noticias..."
            class="w-full pl-8 pr-7 py-1 text-xs border border-slate-300 rounded focus:outline-none focus:border-rey bg-slate-50 focus:bg-white transition"
          />
          <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35m0 0A7.5 7.5 0 103.5 10.5a7.5 7.5 0 0013.15 6.15z"/>
          </svg>
          <button id="btn-limpiar-busqueda-desktop" onclick="limpiarBusqueda(); filtrarSeccion('Todas');" class="hidden absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 hover:text-tinta text-xs font-bold">✕</button>
        </div>
      </div>
    </nav>

    <!-- NAVEGACIÓN MÓVIL / TABLET (OCULTA EN ESCRITORIO lg+) -->
    <nav class="block lg:hidden border-y-2 border-marino bg-white sticky top-0 z-30">
      <div class="max-w-7xl mx-auto flex items-center justify-between gap-2 py-2 px-2">
        <!-- MENÚ DESPLEGABLE DE SECCIONES Y BOTONES -->
        <div id="contenedor-menu-desplegable" class="relative shrink-0">
          <button
            type="button"
            id="btn-menu-desplegable"
            onclick="toggleMenuDesplegable(event)"
            aria-expanded="false"
            class="px-3 py-1.5 rounded text-xs font-extrabold uppercase tracking-wider bg-marino hover:bg-rey text-white transition flex items-center gap-1.5"
          >
            <span>☰ Secciones</span>
            <span id="flecha-desplegable" class="text-[10px] transition-transform">▾</span>
          </button>

          <div
            id="menu-desplegable"
            class="hidden absolute left-0 mt-2 w-64 bg-white border-2 border-marino rounded shadow-xl z-40 py-2 text-xs text-tinta"
          >
            <div class="px-3 py-1 text-[10px] font-extrabold uppercase tracking-wider text-slate-400">Secciones</div>
            <button onclick="seleccionarDesdeMenu('Venezuela')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Venezuela</button>
            <button onclick="seleccionarDesdeMenu('Internacional')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Internacional</button>
            <button onclick="seleccionarDesdeMenu('Deportes')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Deportes</button>
            <button onclick="seleccionarDesdeMenu('Cultura')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Cultura</button>
            <button onclick="seleccionarDesdeMenu('Opinión')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Opinión</button>
            <button onclick="seleccionarDesdeMenu('Especiales')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Especiales</button>
            <button onclick="seleccionarDesdeMenu('Podcast')" class="w-full text-left px-3 py-1.5 hover:bg-slate-100 font-semibold">Podcast</button>

            <div class="my-1.5 border-t border-slate-200"></div>
            <div class="px-3 py-1 text-[10px] font-extrabold uppercase tracking-wider text-slate-400">Primera Plana</div>
            <div class="px-2.5 pt-1 space-y-1.5">
              <div class="grid grid-cols-2 gap-1.5">
                <button onclick="cerrarMenuDesplegable(); generarEdicion('pdf');" class="bg-rey hover:bg-blue-600 text-white font-bold px-2 py-1.5 rounded text-[11px] text-center transition">
                  📄 PDF
                </button>
                <button onclick="cerrarMenuDesplegable(); generarEdicion('png');" class="bg-marino hover:bg-slate-800 text-white font-bold px-2 py-1.5 rounded text-[11px] text-center transition">
                  🖼️ Imagen
                </button>
              </div>
              <button onclick="cerrarMenuDesplegable(); compartirPrimeraPlana();" class="w-full bg-amarillo hover:bg-amber-200 text-marino font-extrabold px-2.5 py-1.5 rounded text-[11px] text-center flex items-center justify-center gap-1.5 border border-amber-400 transition">
                <span>📲 Compartir Primera Plana</span>
              </button>
              <button onclick="cerrarMenuDesplegable(); abrirModalApoyanos();" class="w-full bg-slate-100 hover:bg-slate-200 text-marino font-extrabold px-2.5 py-1.5 rounded text-[11px] text-left flex items-center gap-1.5 border border-slate-300 transition">
                <span>💛 Apóyanos</span>
              </button>
              <a href="#podcast-section" onclick="cerrarMenuDesplegable(); filtrarSeccion('Podcast');" class="w-full bg-white hover:bg-slate-100 text-marino font-bold px-2.5 py-1.5 rounded text-[11px] flex items-center gap-1.5 border border-slate-300 transition">
                <span class="w-2 h-2 rounded-full bg-rey inline-block"></span>
                <span>Podcast</span>
              </a>
            </div>
          </div>
        </div>

        <!-- CAJA DE BÚSQUEDA MÓVIL / TABLET -->
        <div class="relative flex-1 max-w-xs">
          <input
            type="search"
            id="input-buscador"
            oninput="buscarNoticias(this.value)"
            placeholder="Buscar noticias..."
            class="w-full pl-8 pr-7 py-1 text-xs border border-slate-300 rounded focus:outline-none focus:border-rey bg-slate-50 focus:bg-white transition"
          />
          <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35m0 0A7.5 7.5 0 103.5 10.5a7.5 7.5 0 0013.15 6.15z"/>
          </svg>
          <button id="btn-limpiar-busqueda" onclick="limpiarBusqueda()" class="hidden absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 hover:text-tinta text-xs font-bold">✕</button>
        </div>
      </div>
    </nav>

    <!-- CINTILLO CORREDIZO DE NOTICIAS DEL DÍA (ESTILO CNN) -->
    <div class="mt-3 bg-marino text-white border border-marino flex items-center text-xs sm:text-sm overflow-hidden shadow-sm">
      <div class="bg-rey text-white font-extrabold uppercase tracking-wider px-3 py-2 text-[11px] shrink-0 flex items-center gap-2 z-10 shadow">
        <span class="w-2 h-2 rounded-full bg-amber-300 animate-ping"></span>
        <span>Noticias del Día</span>
      </div>
      <div class="ticker-wrap py-2">
        <div id="cintillo-track" class="ticker-track font-medium text-slate-100">
          <span class="px-6 text-slate-300">Cargando titulares de la jornada en El Metropolitano...</span>
        </div>
      </div>
    </div>
  </header>

  <!-- CONTENIDO PRINCIPAL -->
  <main class="max-w-7xl mx-auto px-4 py-4">
    <!-- VISTA DE SECCIÓN O RESULTADOS DE BÚSQUEDA -->
    <section id="vista-seccion" class="hidden mb-12">
      <div class="flex flex-wrap items-center justify-between gap-2 border-b-2 border-rey pb-2 mb-6">
        <div>
          <h2 id="titulo-seccion-activa" class="font-serif font-black text-2xl sm:text-3xl text-marino">Sección</h2>
          <p id="subtitulo-seccion-activa" class="text-xs text-slate-500 mt-0.5 hidden"></p>
        </div>
        <button onclick="limpiarBusqueda(); filtrarSeccion('Todas');" class="text-xs font-bold uppercase tracking-wider text-rey hover:underline">← Volver a Portada</button>
      </div>
      <div id="grid-seccion-filtrada" class="grid grid-cols-1 md:grid-cols-3 gap-8"></div>
    </section>

    <div id="vista-portada">
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-8 pb-8 border-b border-slate-300">
        <div class="lg:col-span-8 lg:border-r lg:border-slate-200 lg:pr-8">
          <article id="noticia-principal" class="group cursor-pointer"></article>
          <div id="noticias-secundarias" class="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8 pt-6 border-t border-slate-200"></div>
        </div>

        <aside class="lg:col-span-4 flex flex-col justify-between gap-6">
          <!-- BLOQUE 1: NOTICIAS AL MINUTO (MÁXIMO 5 NOTAS) -->
          <div>
            <div class="flex items-center justify-between border-b-2 border-marino pb-1.5 mb-4">
              <h3 class="font-sans font-extrabold uppercase tracking-wider text-sm text-marino flex items-center gap-2">
                <span class="w-2.5 h-2.5 bg-rey inline-block"></span>
                Noticias · Al Minuto
              </h3>
              <span class="text-[11px] font-semibold text-rey uppercase">Hoy</span>
            </div>
            <div id="lista-diarismo" class="divide-y divide-slate-200 space-y-4"></div>
          </div>

          <!-- BLOQUE 2: ESPACIO PUBLICITARIO DIRECTO (ANUNCIA TU MARCA AQUÍ) -->
          <a id="ad-sidebar-entre-bloques" href="/mediakit.html" class="border border-dashed border-slate-300 bg-slate-50/80 hover:border-rey transition rounded p-5 flex flex-col items-center justify-center text-center group">
            <span class="text-[9px] uppercase tracking-[0.22em] text-slate-400 font-bold">Publicidad · Espacio Patrocinado</span>
            <span class="mt-2 font-serif font-bold text-base text-marino group-hover:text-rey transition leading-snug">
              Anuncia tu marca aquí
            </span>
            <span class="text-xs text-slate-600 mt-1.5 leading-relaxed">
              Destaca tu negocio, servicio o evento frente a nuestra audiencia diaria.
            </span>
            <span class="text-xs text-rey font-bold mt-2.5 group-hover:underline">
              Ver Media Kit y tarifas →
            </span>
          </a>

          <!-- BLOQUE 3: EDICIÓN IMPRESA DIGITAL (PDF, IMAGEN Y COMPARTIR) -->
          <div class="bg-marino text-white p-5 border-t-4 border-rey">
            <span class="text-[11px] font-bold uppercase tracking-widest text-amber-200">Edición Impresa Digital</span>
            <h4 class="font-serif font-bold text-lg mt-1 leading-snug">Primera Plana de la jornada</h4>
            <p class="text-xs text-slate-300 mt-2 leading-relaxed">Descarga nuestra primera plana diagramada estilo periódico impreso o compártela directo por WhatsApp y redes.</p>
            <div class="mt-4 flex flex-wrap gap-2">
              <button onclick="generarEdicion('pdf')" class="bg-rey hover:bg-blue-600 text-white text-[11px] font-bold uppercase tracking-wider px-3 py-1.5 rounded transition">
                📄 PDF
              </button>
              <button onclick="generarEdicion('png')" class="bg-white hover:bg-slate-100 text-marino text-[11px] font-extrabold uppercase tracking-wider px-3 py-1.5 rounded transition">
                🖼️ Imagen
              </button>
              <button onclick="compartirPrimeraPlana()" class="bg-amarillo hover:bg-amber-200 text-marino text-[11px] font-extrabold uppercase tracking-wider px-3 py-1.5 rounded transition">
                📲 Compartir
              </button>
            </div>
          </div>
        </aside>
      </section>

      <!-- FRANJA OPINIÓN Y PODCAST -->
      <section id="podcast-section" class="my-10 bg-amarillo border-y-2 border-marino px-6 py-8">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div class="lg:col-span-8">
            <div class="flex items-center justify-between border-b border-marino/20 pb-2 mb-5">
              <h3 class="font-serif font-black text-2xl text-marino">Opinión y Análisis</h3>
              <button onclick="filtrarSeccion('Opinión')" class="text-xs font-bold uppercase tracking-wider text-rey hover:underline">Ver todas →</button>
            </div>
            <div id="grid-opinion" class="grid grid-cols-1 md:grid-cols-3 gap-6"></div>
          </div>

          <div id="caja-podcast-portada" class="lg:col-span-4 bg-white border border-marino/20 p-5 shadow-sm">
            <span class="bg-rey text-white text-[10px] font-bold uppercase tracking-widest px-2 py-0.5">Podcast · El Metropolitano</span>
            <h4 class="font-serif font-bold text-lg text-marino leading-snug mt-3">Análisis sonoro y entrevistas</h4>
            <p class="text-xs text-slate-600 mt-2 leading-relaxed">Escucha los episodios más recientes de nuestra redacción.</p>
            <button onclick="filtrarSeccion('Podcast')" class="mt-4 w-full bg-rey hover:bg-marino text-white text-xs font-bold uppercase tracking-wider py-2.5 transition">
              Ir a episodios de Podcast →
            </button>
          </div>
        </div>
      </section>

      <!-- ESPECIALES -->
      <section class="my-10">
        <div class="double-rule mb-4"></div>
        <div class="flex items-center justify-between mb-6">
          <div>
            <span class="text-xs font-bold uppercase tracking-widest text-rey">Periodismo de Largo Aliento</span>
            <h3 class="font-serif font-black text-2xl sm:text-3xl text-marino">Especiales y Entrevistas</h3>
          </div>
          <button onclick="filtrarSeccion('Especiales')" class="text-xs font-bold uppercase tracking-wider text-rey hover:underline">Explorar archivo →</button>
        </div>
        <div id="grid-especiales" class="grid grid-cols-1 md:grid-cols-3 gap-8"></div>
      </section>

      <!-- COLUMNAS TEMÁTICAS -->
      <section class="my-12 pt-8 border-t-2 border-marino grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
        <div>
          <h4 class="font-sans font-extrabold uppercase tracking-wider text-sm text-rey border-b-2 border-rey pb-1.5 mb-4">Venezuela</h4>
          <div id="col-venezuela" class="space-y-4 divide-y divide-slate-200"></div>
        </div>
        <div>
          <h4 class="font-sans font-extrabold uppercase tracking-wider text-sm text-rey border-b-2 border-rey pb-1.5 mb-4">Internacional</h4>
          <div id="col-internacional" class="space-y-4 divide-y divide-slate-200"></div>
        </div>
        <div>
          <h4 class="font-sans font-extrabold uppercase tracking-wider text-sm text-rey border-b-2 border-rey pb-1.5 mb-4">Deportes</h4>
          <div id="col-deportes" class="space-y-4 divide-y divide-slate-200"></div>
        </div>
        <div>
          <h4 class="font-sans font-extrabold uppercase tracking-wider text-sm text-rey border-b-2 border-rey pb-1.5 mb-4">Cultura</h4>
          <div id="col-cultura" class="space-y-4 divide-y divide-slate-200"></div>
        </div>
      </section>
    </div>
  </main>

  <!-- MODAL DE APOYO A LECTORES (KO-FI + DESPLEGABLE PAGO MÓVIL / BINANCE) -->
  <div id="modal-apoyanos" class="hidden fixed inset-0 z-50 bg-marino/75 backdrop-blur-[2px] flex items-center justify-center p-4" onclick="cerrarModalApoyanosBackdrop(event)">
    <div class="bg-white border-t-4 border-rey max-w-lg w-full rounded shadow-2xl overflow-hidden text-tinta">
      <div class="bg-marino text-white px-5 py-4 flex items-center justify-between">
        <div>
          <span class="inline-block bg-amarillo text-marino text-[10px] font-extrabold uppercase tracking-widest px-2 py-0.5 rounded">Apoyo Editorial</span>
          <h3 class="font-serif font-black text-xl mt-1">Apoya a El Metropolitano</h3>
        </div>
        <button onclick="cerrarModalApoyanos()" aria-label="Cerrar" class="text-slate-300 hover:text-white text-xl font-bold px-2">✕</button>
      </div>

      <div class="p-5 space-y-4 text-sm">
        <p class="text-xs sm:text-sm text-slate-600 leading-relaxed">
          Tu aporte ayuda a sostener el diarismo, la reportería y los formatos sonoros independientes de <strong class="text-marino">El Metropolitano</strong> sin muros de pago.
        </p>

        <!-- BOTÓN PRINCIPAL INTERNACIONAL: KO-FI -->
        <a href="https://ko-fi.com/elmetropolitano" target="_blank" rel="noopener noreferrer" class="w-full flex items-center justify-center gap-2 bg-rey hover:bg-blue-700 text-white font-bold text-sm py-3 px-4 rounded shadow transition">
          <span>☕ Apoyar en Ko-fi (PayPal / Tarjeta)</span>
          <span>↗</span>
        </a>

        <!-- DESPLEGABLE DISCRETO: PAGO MÓVIL Y BINANCE ID -->
        <details class="border border-slate-200 rounded bg-slate-50/70 p-3.5 group">
          <summary class="cursor-pointer text-xs font-extrabold text-marino hover:text-rey transition flex items-center justify-between select-none">
            <span>💳 Aportar desde Venezuela (Pago Móvil Bs. o Binance ID)</span>
            <span class="text-slate-400 group-open:rotate-180 transition-transform">▾</span>
          </summary>

          <div class="mt-3 pt-3 border-t border-slate-200 space-y-3">
            <!-- BLOQUE PAGO MÓVIL -->
            <div class="bg-white border border-slate-200 rounded p-3">
              <div class="flex items-center justify-between mb-1.5">
                <span class="text-[11px] font-extrabold uppercase tracking-wider text-rey">📱 Pago Móvil (Bs.)</span>
                <button onclick="copiarTexto('BBVA Provincial (0108) | 0424-2335155 | C.I.: 29.571.966', 'btn-copiar-pm')" id="btn-copiar-pm" class="text-[11px] font-bold bg-amarillo hover:bg-amber-200 text-marino px-2.5 py-0.5 rounded border border-amber-300 transition">
                  Copiar datos
                </button>
              </div>
              <ul class="space-y-0.5 text-xs text-slate-700">
                <li><strong>Banco:</strong> <span class="font-semibold text-marino">BBVA Provincial (0108)</span></li>
                <li><strong>Teléfono:</strong> <span class="font-semibold text-marino">0424-2335155</span></li>
                <li><strong>C.I.:</strong> <span class="font-semibold text-marino">29.571.966</span></li>
              </ul>
            </div>

            <!-- BLOQUE BINANCE -->
            <div class="bg-amarillo/45 border border-amber-300 rounded p-3">
              <div class="flex items-center justify-between mb-1.5">
                <span class="text-[11px] font-extrabold uppercase tracking-wider text-marino">🟡 Binance Pay / USDT</span>
                <button onclick="copiarTexto('184206982', 'btn-copiar-binance')" id="btn-copiar-binance" class="text-[11px] font-bold bg-marino hover:bg-slate-800 text-amarillo px-2.5 py-0.5 rounded transition">
                  Copiar ID
                </button>
              </div>
              <ul class="space-y-0.5 text-xs text-slate-800">
                <li><strong>Binance ID:</strong> <span class="font-semibold text-marino">184206982</span></li>
                <li><strong>Moneda sugerida:</strong> <span class="font-semibold text-marino">USDT</span></li>
              </ul>
            </div>
          </div>
        </details>

        <div class="pt-1 flex flex-col sm:flex-row gap-2.5 justify-between items-center border-t border-slate-100">
          <a href="https://wa.me/584129064070?text=Hola%2C%20realic%C3%A9%20un%20aporte%20para%20apoyar%20a%20El%20Metropolitano" target="_blank" rel="noopener noreferrer" class="w-full sm:w-auto text-center text-xs font-bold text-rey hover:underline py-1">
            Reportar aporte por WhatsApp →
          </a>
          <a href="/mediakit.html" class="w-full sm:w-auto text-center text-xs font-bold text-marino hover:text-rey underline py-1">
            ¿Buscas pautar tu marca? Ver Media Kit
          </a>
        </div>
      </div>
    </div>
  </div>

  <!-- FOOTER -->
  <footer class="bg-marino text-white mt-16 border-t-4 border-rey">
    <div class="max-w-7xl mx-auto px-4 py-12 grid grid-cols-1 md:grid-cols-4 gap-8">
      <div class="md:col-span-2">
        <h2 class="font-serif font-black text-3xl tracking-tight">EL METROPOLITANO</h2>
        <p class="text-sm text-slate-300 mt-3 max-w-md leading-relaxed">Medio digital dedicado al diarismo riguroso, la reportería de investigación, el análisis plural y los formatos sonoros.</p>
        <p class="text-xs text-amber-200 font-semibold mt-3">X e Instagram: <a href="https://x.com/elmetro_ve" target="_blank" rel="noopener noreferrer" class="underline hover:text-white">@elmetro_ve</a></p>
        <p class="text-xs text-slate-400 mt-2">© 2026 El Metropolitano. Todos los derechos reservados.</p>
      </div>
      <div>
        <h5 class="text-xs font-bold uppercase tracking-widest text-amber-200 mb-3">Secciones</h5>
        <ul class="space-y-2 text-sm text-slate-300">
          <li><button onclick="filtrarSeccion('Venezuela')" class="hover:text-white">Venezuela</button></li>
          <li><button onclick="filtrarSeccion('Internacional')" class="hover:text-white">Internacional</button></li>
          <li><button onclick="filtrarSeccion('Deportes')" class="hover:text-white">Deportes</button></li>
          <li><button onclick="filtrarSeccion('Cultura')" class="hover:text-white">Cultura</button></li>
        </ul>
      </div>
      <div>
        <h5 class="text-xs font-bold uppercase tracking-widest text-amber-200 mb-3">Formatos y Contacto</h5>
        <ul class="space-y-2 text-sm text-slate-300">
          <li><button onclick="filtrarSeccion('Opinión')" class="hover:text-white">Opinión</button></li>
          <li><button onclick="filtrarSeccion('Especiales')" class="hover:text-white">Especiales y Entrevistas</button></li>
          <li><button onclick="filtrarSeccion('Podcast')" class="hover:text-white">Podcast</button></li>
          <li><button onclick="generarEdicion('pdf')" class="hover:text-amber-200 font-semibold">Descarga El Periódico (PDF)</button></li>
          <li><button onclick="generarEdicion('png')" class="hover:text-amber-200 font-semibold">Descarga El Periódico (Imagen)</button></li>
          <li><button onclick="compartirPrimeraPlana()" class="hover:text-amber-200 font-semibold">Compartir Primera Plana</button></li>
          <li><button onclick="abrirModalApoyanos()" class="hover:text-amber-200 font-semibold">Apóyanos (Ko-fi / Pago Móvil / Binance)</button></li>
          <li><a href="/mediakit.html" class="hover:text-amber-200 font-semibold">Media Kit y Tarifas</a></li>
          <li><a href="https://wa.me/584129064070?text=Hola%2C%20me%20interesa%20publicidad%20en%20El%20Metropolitano" target="_blank" rel="noopener noreferrer" class="hover:text-amber-200">Publicidad: +58 412 906 40 70</a></li>
        </ul>
      </div>
    </div>
  </footer>

  <!-- CONEXIÓN SUPABASE -->
  <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
  <script>
    const SUPABASE_URL = "https://ozebjrugyqamizxkhxzy.supabase.co";
    const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4";

    // La Primera Plana diagramada ocupa exactamente 8 notas:
    // 1 apertura principal + 1 nota de oreja + 2 columnas inferiores con foto + 3 titulares en cintillo + 1 nota columna derecha
    const CUPO_NOTAS_PRIMERA_PLANA = 8;

    if (window.pdfjsLib) {
      window.pdfjsLib.GlobalWorkerOptions.workerSrc =
        "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
    }

    const supabaseClient = supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
    let ARTICULOS_GLOBALES = [];

    function formatearFechaOrtografica(fechaObj, timeZone) {
      const optsDia = timeZone ? { weekday: 'long', timeZone } : { weekday: 'long' };
      const optsMes = timeZone ? { month: 'long', timeZone } : { month: 'long' };
      const optsNum = timeZone ? { day: 'numeric', timeZone } : { day: 'numeric' };
      const optsAnio = timeZone ? { year: 'numeric', timeZone } : { year: 'numeric' };

      const diaSemana = fechaObj.toLocaleDateString('es-ES', optsDia);
      const diaSemanaCapitalizado = diaSemana.charAt(0).toUpperCase() + diaSemana.slice(1).toLowerCase();
      const diaMes = fechaObj.toLocaleDateString('es-ES', optsNum);
      const mesMinuscula = fechaObj.toLocaleDateString('es-ES', optsMes).toLowerCase();
      const anio = fechaObj.toLocaleDateString('es-ES', optsAnio);
      return `${diaSemanaCapitalizado}, ${diaMes} de ${mesMinuscula} de ${anio}`;
    }

    function toggleMenuDesplegable(event) {
      if (event) event.stopPropagation();
      cerrarMenusDescarga();
      const menu = document.getElementById("menu-desplegable");
      const btn = document.getElementById("btn-menu-desplegable");
      if (!menu || !btn) return;
      const estaOculto = menu.classList.contains("hidden");
      menu.classList.toggle("hidden", !estaOculto);
      btn.setAttribute("aria-expanded", String(estaOculto));
    }

    function cerrarMenuDesplegable() {
      const menu = document.getElementById("menu-desplegable");
      const btn = document.getElementById("btn-menu-desplegable");
      if (menu) menu.classList.add("hidden");
      if (btn) btn.setAttribute("aria-expanded", "false");
    }

    function toggleMenuDescarga(menuId, event) {
      if (event) event.stopPropagation();
      cerrarMenuDesplegable();
      const menu = document.getElementById(menuId);
      if (!menu) return;
      menu.classList.toggle("hidden");
    }

    function cerrarMenusDescarga() {
      const menuDesk = document.getElementById("menu-descarga-desktop");
      if (menuDesk) menuDesk.classList.add("hidden");
    }

    function seleccionarDesdeMenu(seccion) {
      cerrarMenuDesplegable();
      filtrarSeccion(seccion);
    }

    document.addEventListener("click", function(event) {
      const contenedor = document.getElementById("contenedor-menu-desplegable");
      if (contenedor && !contenedor.contains(event.target)) {
        cerrarMenuDesplegable();
      }
      const contenedorDesc = document.getElementById("contenedor-descarga-desktop");
      if (contenedorDesc && !contenedorDesc.contains(event.target)) {
        cerrarMenusDescarga();
      }
    });

    function abrirModalApoyanos() {
      const modal = document.getElementById("modal-apoyanos");
      if (modal) modal.classList.remove("hidden");
    }

    function cerrarModalApoyanos() {
      const modal = document.getElementById("modal-apoyanos");
      if (modal) modal.classList.add("hidden");
    }

    function cerrarModalApoyanosBackdrop(event) {
      if (event.target && event.target.id === "modal-apoyanos") {
        cerrarModalApoyanos();
      }
    }

    function copiarTexto(texto, idBoton) {
      const btn = document.getElementById(idBoton);
      const original = btn ? btn.textContent : "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).then(() => {
          if (btn) {
            btn.textContent = "¡Copiado!";
            setTimeout(() => { btn.textContent = original; }, 1800);
          }
        });
      }
    }

    function normalizarTexto(txt) {
      return (txt || "")
        .toString()
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "");
    }

    function limpiarEtiquetasTexto(txt) {
      return (txt || "")
        .replace(/!\[(.*?)\]\((https?:\/\/[^\s)]+)\)/g, "")
        .replace(/\[(.*?)\]\((https?:\/\/[^\s)]+)\)/g, "$1")
        .replace(/^##\s+/gm, "")
        .replace(/^###\s+/gm, "")
        .replace(/^>\s+/gm, "“")
        .replace(/\*\*(.*?)\*\*/g, "$1")
        .replace(/\*(.*?)\*/g, "$1")
        .replace(/<u>(.*?)<\/u>/gi, "$1")
        .replace(/\s+/g, " ")
        .trim();
    }

    async function cargarNoticiasDesdeSupabase() {
      try {
        const paramsUrl = new URLSearchParams(window.location.search);
        const articuloQuery = paramsUrl.get("articulo");
        if (articuloQuery) {
          abrirArticulo(articuloQuery);
          return;
        }

        const { data, error } = await supabaseClient
          .from("articulos")
          .select("*")
          .eq("publicado", true)
          .order("created_at", { ascending: false });

        if (error) throw error;

        if (data && data.length > 0) {
          ARTICULOS_GLOBALES = data.map(item => ({
            ...item,
            seccion: item.seccion || "Actualidad",
            imagen: item.imagen_url,
            rol: item.rol_autor,
            hora: new Date(item.created_at).toLocaleTimeString("es-VE", { hour: "2-digit", minute: "2-digit" }),
            fecha: new Date(item.created_at).toLocaleDateString("es-ES", { day: "numeric", month: "short", year: "numeric" }),
            cuerpo: item.cuerpo ? item.cuerpo.split("\n").filter(p => p.trim() !== "") : [item.bajada || ""]
          }));
          renderizarPortada();

          const secInicial = paramsUrl.get("sec");
          if (secInicial) {
            filtrarSeccion(secInicial);
          }
        }
      } catch (err) {
        console.error("Error conectando con Supabase:", err.message);
      }
    }

    function abrirArticulo(id) {
      window.location.href = `/articulo/${id}`;
    }

    function renderizarTarjetasGrid(listaArticulos, contenedor) {
      contenedor.innerHTML = listaArticulos.map(art => `
        <article class="border border-slate-200 p-5 hover:border-rey transition group flex flex-col justify-between bg-white">
          <a href="/articulo/${art.id}" class="block cursor-pointer">
            ${art.imagen ? `<img src="${art.imagen}" class="w-full h-44 object-cover mb-4" />` : ''}
            <span class="text-xs font-bold uppercase tracking-wider text-rey">${art.seccion} ${art.antetitulo ? '· ' + art.antetitulo : ''}</span>
            <h3 class="font-serif font-bold text-xl text-tinta mt-1 group-hover:text-rey transition">${art.titulo}</h3>
            <p class="text-sm text-slate-600 mt-2">${art.bajada}</p>
          </a>
          <div>
            ${art.audio_url ? `<audio controls class="w-full mt-4 h-9"><source src="${art.audio_url}"></audio>` : ''}
            <span class="text-xs text-slate-400 mt-4 block">${art.autor} · ${art.fecha}</span>
          </div>
        </article>`).join("");
    }

    function buscarNoticias(termino) {
      const q = normalizarTexto(termino).trim();
      const btnLimpiar = document.getElementById("btn-limpiar-busqueda");
      const btnLimpiarDesk = document.getElementById("btn-limpiar-busqueda-desktop");
      const vistaPortada = document.getElementById("vista-portada");
      const vistaSeccion = document.getElementById("vista-seccion");
      const subtitulo = document.getElementById("subtitulo-seccion-activa");

      if (!q) {
        if (btnLimpiar) btnLimpiar.classList.add("hidden");
        if (btnLimpiarDesk) btnLimpiarDesk.classList.add("hidden");
        subtitulo.classList.add("hidden");
        filtrarSeccion("Todas");
        return;
      }

      if (btnLimpiar) btnLimpiar.classList.remove("hidden");
      if (btnLimpiarDesk) btnLimpiarDesk.classList.remove("hidden");
      vistaPortada.classList.add("hidden");
      vistaSeccion.classList.remove("hidden");

      const resultados = ARTICULOS_GLOBALES.filter(art => {
        const bloque = normalizarTexto([
          art.titulo,
          art.antetitulo,
          art.bajada,
          art.seccion,
          art.autor,
          (art.cuerpo || []).join(" ")
        ].join(" "));
        return bloque.includes(q);
      });

      document.getElementById("titulo-seccion-activa").textContent = `Resultados para “${termino.trim()}”`;
      subtitulo.textContent = `${resultados.length} ${resultados.length === 1 ? 'publicación encontrada' : 'publicaciones encontradas'}`;
      subtitulo.classList.remove("hidden");

      const grid = document.getElementById("grid-seccion-filtrada");
      if (resultados.length === 0) {
        grid.innerHTML = `<p class="text-slate-500 col-span-3 py-8">No se encontraron noticias que coincidan con <strong>“${termino}”</strong>. Prueba con otra palabra clave o sección.</p>`;
      } else {
        renderizarTarjetasGrid(resultados, grid);
      }
    }

    function limpiarBusqueda() {
      const input = document.getElementById("input-buscador");
      const inputDesk = document.getElementById("input-buscador-desktop");
      const btnLimpiar = document.getElementById("btn-limpiar-busqueda");
      const btnLimpiarDesk = document.getElementById("btn-limpiar-busqueda-desktop");
      if (input) input.value = "";
      if (inputDesk) inputDesk.value = "";
      if (btnLimpiar) btnLimpiar.classList.add("hidden");
      if (btnLimpiarDesk) btnLimpiarDesk.classList.add("hidden");
      document.getElementById("subtitulo-seccion-activa").classList.add("hidden");
    }

    function renderizarPortada() {
      const lista = ARTICULOS_GLOBALES;
      if (!lista.length) return;

      const titularesTicker = lista.slice(0, 8);
      const bloqueItems = titularesTicker.map(art => `
        <a href="/articulo/${art.id}" class="inline-flex items-center gap-2 mx-6 hover:text-amber-300 transition cursor-pointer">
          <span class="text-[10px] font-extrabold uppercase tracking-wider text-amber-300">${art.seccion}</span>
          <span class="text-slate-400">•</span>
          <span>${art.titulo}</span>
        </a>
      `).join('<span class="text-rey font-black select-none">///</span>');

      const track = document.getElementById("cintillo-track");
      track.innerHTML = bloqueItems + '<span class="text-rey font-black select-none">///</span>' + bloqueItems;
      track.style.animationDuration = `${Math.max(24, titularesTicker.length * 7)}s`;

      // Control de notas ya ubicadas en la cabecera para evitar duplicados en la cascada
      const usadosCabecera = new Set();
      const esFormatoEspecial = (a) =>
        a.tipo === "opinion" || a.seccion === "Opinión" ||
        a.tipo === "especial" || a.seccion === "Especiales" ||
        a.seccion === "Podcast";

      // 1. APERTURA PRINCIPAL: la más reciente marcada como "principal" (o la última publicada)
      const principal = lista.find(a => a.tipo === "principal") || lista[0];
      if (principal) {
        usadosCabecera.add(principal.id);
        document.getElementById("noticia-principal").innerHTML = `
          <a href="/articulo/${principal.id}" class="block">
            ${principal.imagen ? `<div class="overflow-hidden mb-4 bg-slate-100"><img src="${principal.imagen}" alt="${principal.titulo}" class="w-full h-72 sm:h-96 object-cover group-hover:scale-[1.01] transition duration-500" /></div>` : ''}
            <span class="text-xs font-extrabold uppercase tracking-wider text-rey">${principal.antetitulo || principal.seccion}</span>
            <h2 class="font-serif font-black text-2xl sm:text-4xl text-tinta mt-1.5 leading-tight group-hover:text-rey transition">${principal.titulo}</h2>
            <p class="text-slate-600 text-sm sm:text-base mt-3 leading-relaxed">${principal.bajada}</p>
            <div class="mt-3 text-xs text-slate-500 font-medium">Por <span class="text-marino font-bold">${principal.autor}</span> · ${principal.fecha}</div>
          </a>`;
      }

      // 2. SECUNDARIAS (2 cupos): prioriza principales desplazadas y secundarias por orden cronológico
      let secundarias = lista
        .filter(a => !usadosCabecera.has(a.id) && (a.tipo === "principal" || a.tipo === "secundaria"))
        .slice(0, 2);

      // Si faltan cupos, rellena con las notas informativas más recientes
      if (secundarias.length < 2) {
        const extraSec = lista
          .filter(a => !usadosCabecera.has(a.id) && !secundarias.some(s => s.id === a.id) && !esFormatoEspecial(a))
          .slice(0, 2 - secundarias.length);
        secundarias = [...secundarias, ...extraSec];
      }
      secundarias.forEach(a => usadosCabecera.add(a.id));

      document.getElementById("noticias-secundarias").innerHTML = secundarias.map(art => `
        <article class="group cursor-pointer flex flex-col justify-between">
          <a href="/articulo/${art.id}" class="block">
            ${art.imagen ? `<img src="${art.imagen}" alt="${art.titulo}" class="w-full h-44 object-cover mb-3" />` : ''}
            <span class="text-[11px] font-extrabold uppercase tracking-wider text-rey">${art.seccion} ${art.antetitulo ? '· ' + art.antetitulo : ''}</span>
            <h3 class="font-serif font-bold text-lg text-tinta mt-1 leading-snug group-hover:text-rey transition">${art.titulo}</h3>
            <p class="text-xs text-slate-600 mt-2 leading-relaxed">${art.bajada}</p>
          </a>
          <span class="text-[11px] text-slate-400 mt-3 block">${art.autor}</span>
        </article>`).join("");

      // 3. NOTICIAS · AL MINUTO (5 cupos): toma las más recientes no usadas arriba (incluye principales/secundarias desplazadas)
      let diarismo = lista
        .filter(a => !usadosCabecera.has(a.id) && !esFormatoEspecial(a))
        .slice(0, 5);

      // Si aún hay menos de 5 notas informativas en total, completa con cualquier publicación disponible
      if (diarismo.length < 5) {
        const extraDia = lista
          .filter(a => !usadosCabecera.has(a.id) && !diarismo.some(d => d.id === a.id))
          .slice(0, 5 - diarismo.length);
        diarismo = [...diarismo, ...extraDia];
      }

      document.getElementById("lista-diarismo").innerHTML = diarismo.map(art => `
        <article class="pt-3 first:pt-0 cursor-pointer group">
          <a href="/articulo/${art.id}" class="block">
            <div class="flex items-center gap-2 text-[11px] font-bold">
              <span class="text-rey">${art.hora}</span><span class="text-slate-300">|</span>
              <span class="uppercase tracking-wider text-slate-500">${art.seccion}</span>
            </div>
            <h4 class="font-serif font-bold text-sm text-tinta mt-1 group-hover:text-rey transition leading-snug">${art.titulo}</h4>
            <p class="text-xs text-slate-500 mt-1 line-clamp-2">${art.bajada}</p>
          </a>
        </article>`).join("");

      const opiniones = lista.filter(a => a.tipo === "opinion" || a.seccion === "Opinión").slice(0, 3);
      document.getElementById("grid-opinion").innerHTML = opiniones.map(op => `
        <article class="bg-white/80 hover:bg-white p-4 border border-marino/15 cursor-pointer transition group flex flex-col justify-between">
          <a href="/articulo/${op.id}" class="block">
            <span class="text-[11px] font-extrabold uppercase tracking-wider text-rey">${op.autor}</span>
            <span class="block text-[10px] text-slate-500 mb-2">${op.rol || 'Columnista'}</span>
            <h4 class="font-serif italic font-bold text-base text-tinta group-hover:text-rey transition leading-snug">“${op.titulo}”</h4>
          </a>
          <p class="text-xs text-slate-600 mt-3 pt-2 border-t border-slate-200/70">${op.bajada}</p>
        </article>`).join("");

      const ultimoPodcast = lista.find(a => a.seccion === "Podcast" || a.audio_url);
      if (ultimoPodcast) {
        document.getElementById("caja-podcast-portada").innerHTML = `
          <span class="bg-rey text-white text-[10px] font-bold uppercase tracking-widest px-2 py-0.5">Podcast · El Metropolitano</span>
          <a href="/articulo/${ultimoPodcast.id}" class="block font-serif font-bold text-lg text-marino leading-snug mt-3 cursor-pointer hover:text-rey transition">${ultimoPodcast.titulo}</a>
          <p class="text-xs text-slate-600 mt-1.5 line-clamp-2">${ultimoPodcast.bajada}</p>
          ${ultimoPodcast.audio_url ? `<audio controls class="w-full mt-3 h-9"><source src="${ultimoPodcast.audio_url}"></audio>` : ''}
          <button onclick="filtrarSeccion('Podcast')" class="mt-4 w-full bg-rey hover:bg-marino text-white text-xs font-bold uppercase tracking-wider py-2.5 transition">
            Ver todos los episodios →
          </button>`;
      }

      const especiales = lista.filter(a => a.tipo === "especial" || a.seccion === "Especiales").slice(0, 3);
      document.getElementById("grid-especiales").innerHTML = especiales.map(esp => `
        <article class="group cursor-pointer border border-slate-200 hover:border-rey transition flex flex-col justify-between">
          <a href="/articulo/${esp.id}" class="block">
            ${esp.imagen ? `<div class="overflow-hidden"><img src="${esp.imagen}" alt="${esp.titulo}" class="w-full h-48 object-cover group-hover:scale-105 transition duration-500" /></div>` : ''}
            <div class="p-5">
              <span class="text-[11px] font-extrabold uppercase tracking-wider text-rey">${esp.antetitulo || 'ESPECIAL'}</span>
              <h4 class="font-serif font-bold text-lg text-tinta mt-1 leading-snug group-hover:text-rey transition">${esp.titulo}</h4>
              <p class="text-xs text-slate-600 mt-2 leading-relaxed">${esp.bajada}</p>
            </div>
          </a>
          <div class="px-5 pb-4 text-[11px] text-slate-400 font-medium">${esp.autor} · ${esp.fecha}</div>
        </article>`).join("");

      const mapColumnas = { "Venezuela": "col-venezuela", "Internacional": "col-internacional", "Deportes": "col-deportes", "Cultura": "col-cultura" };
      Object.entries(mapColumnas).forEach(([sec, elemId]) => {
        const items = lista.filter(a => a.seccion === sec).slice(0, 4);
        document.getElementById(elemId).innerHTML = items.map(item => `
          <article class="pt-3 first:pt-0 cursor-pointer group">
            <a href="/articulo/${item.id}" class="block">
              <h5 class="font-serif font-bold text-sm text-tinta group-hover:text-rey transition leading-snug">${item.titulo}</h5>
              <span class="text-[11px] text-slate-400 mt-1 block">${item.autor}</span>
            </a>
          </article>`).join("");
      });
    }

    function filtrarSeccion(seccion) {
      limpiarBusqueda();
      const vistaPortada = document.getElementById("vista-portada");
      const vistaSeccion = document.getElementById("vista-seccion");

      if (seccion === "Todas") {
        vistaPortada.classList.remove("hidden"); vistaSeccion.classList.add("hidden");
        window.history.replaceState({}, "", "/");
        window.scrollTo({ top: 0, behavior: "smooth" }); return;
      }

      vistaPortada.classList.add("hidden"); vistaSeccion.classList.remove("hidden");
      document.getElementById("titulo-seccion-activa").textContent = seccion;

      const filtrados = ARTICULOS_GLOBALES.filter(a => a.seccion.toLowerCase() === seccion.toLowerCase());
      const grid = document.getElementById("grid-seccion-filtrada");

      if (filtrados.length === 0) {
        grid.innerHTML = `<p class="text-slate-500 col-span-3 py-8">Aún no hay publicaciones cargadas en <strong>${seccion}</strong>. Publica la primera desde tu Suite Editorial.</p>`;
      } else {
        renderizarTarjetasGrid(filtrados, grid);
      }
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    // =========================================================================
    // REGLAS DE ACTUALIZACIÓN ESCALONADA DE LA PRIMERA PLANA PDF (HORA CARACAS)
    // =========================================================================
    function seleccionarEdicionPortadaPDF(articulos) {
      const MIN_NOTAS = CUPO_NOTAS_PRIMERA_PLANA; // 8 notas
      const ahora = new Date();

      const partesCcs = new Intl.DateTimeFormat("en-CA", {
        timeZone: "America/Caracas",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        hour12: false
      }).formatToParts(ahora);

      const mapa = Object.fromEntries(partesCcs.map(p => [p.type, p.value]));
      const fechaHoyStr = `${mapa.year}-${mapa.month}-${mapa.day}`;
      const horaCcs = parseInt(mapa.hour, 10);

      const baseHoy = new Date(`${fechaHoyStr}T12:00:00-04:00`);
      const baseAyer = new Date(baseHoy.getTime() - 24 * 60 * 60 * 1000);
      const fechaAyerStr = new Intl.DateTimeFormat("en-CA", {
        timeZone: "America/Caracas",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).format(baseAyer);

      const diaCcsDe = (iso) => new Intl.DateTimeFormat("en-CA", {
        timeZone: "America/Caracas",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).format(new Date(iso));

      const notasHoy = articulos.filter(a => diaCcsDe(a.created_at) === fechaHoyStr);
      const notasAyer = articulos.filter(a => diaCcsDe(a.created_at) === fechaAyerStr);

      const construirLoteAyer = () => ({
        fechaObj: baseAyer,
        fechaISO: fechaAyerStr,
        articulos: notasAyer.length >= MIN_NOTAS ? notasAyer : articulos.slice(0, Math.max(MIN_NOTAS, 12))
      });

      if (horaCcs < 10) {
        return construirLoteAyer();
      }

      if (notasHoy.length >= MIN_NOTAS) {
        return {
          fechaObj: baseHoy,
          fechaISO: fechaHoyStr,
          articulos: notasHoy
        };
      }

      if (notasHoy.length > 0) {
        const idsHoy = new Set(notasHoy.map(a => a.id));
        const complemento = (notasAyer.length > 0 ? notasAyer : articulos)
          .filter(a => !idsHoy.has(a.id));

        return {
          fechaObj: baseHoy,
          fechaISO: fechaHoyStr,
          articulos: [...notasHoy, ...complemento]
        };
      }

      return construirLoteAyer();
    }

    async function cargarImagenParaPDF(url) {
      if (!url) return null;

      const convertirDesdeSrc = (srcUrl) => new Promise((resolve) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        const timeout = setTimeout(() => resolve(null), 6500);

        img.onload = () => {
          clearTimeout(timeout);
          try {
            const canvas = document.createElement("canvas");
            const maxAncho = 1000;
            const escala = img.naturalWidth > maxAncho ? maxAncho / img.naturalWidth : 1;
            canvas.width = Math.round(img.naturalWidth * escala);
            canvas.height = Math.round(img.naturalHeight * escala);
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = "#FFFFFF";
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            resolve({
              dataUrl: canvas.toDataURL("image/jpeg", 0.88),
              ratio: canvas.naturalHeight / (canvas.naturalWidth || 1)
            });
          } catch (e) {
            resolve(null);
          }
        };

        img.onerror = () => {
          clearTimeout(timeout);
          resolve(null);
        };

        img.src = srcUrl;
      });

      try {
        const resp = await fetch(url);
        if (resp.ok) {
          const blob = await resp.blob();
          const objUrl = URL.createObjectURL(blob);
          const resBlob = await convertirDesdeSrc(objUrl);
          URL.revokeObjectURL(objUrl);
          if (resBlob) return resBlob;
        }
      } catch (e) {}

      const sep = url.includes("?") ? "&" : "?";
      return await convertirDesdeSrc(`${url}${sep}pdf_t=${Date.now()}`);
    }

    async function construirDocumentoPDF() {
      const URL_WEB = "https://elmetro-news-9rkg.vercel.app/";
      const URL_MEDIAKIT = "https://elmetro-news-9rkg.vercel.app/mediakit.html";
      const URL_PODCAST = "https://elmetro-news-9rkg.vercel.app/?sec=Podcast";
      const URL_X = "https://x.com/elmetro_ve";
      const URL_IG = "https://instagram.com/elmetro_ve";

      const edicionSeleccionada = seleccionarEdicionPortadaPDF(ARTICULOS_GLOBALES);
      const listaEdicion = edicionSeleccionada.articulos;
      const fechaObj = edicionSeleccionada.fechaObj;
      const fechaISO = edicionSeleccionada.fechaISO;

      const usadosIds = new Set();

      const principal =
        listaEdicion.find(a => a.tipo === "principal" && a.imagen) ||
        listaEdicion.find(a => a.tipo === "principal") ||
        listaEdicion.find(a => a.imagen) ||
        listaEdicion[0];
      if (principal) usadosIds.add(principal.id);

      const notaOreja =
        listaEdicion.find(a => !usadosIds.has(a.id) && (a.seccion === "Cultura" || a.seccion === "Podcast" || a.seccion === "Deportes")) ||
        listaEdicion.find(a => !usadosIds.has(a.id));
      if (notaOreja) usadosIds.add(notaOreja.id);

      const notasConFoto = listaEdicion.filter(a => !usadosIds.has(a.id) && a.imagen && a.seccion !== "Opinión");
      const infCol1 = notasConFoto[0] || listaEdicion.find(a => !usadosIds.has(a.id) && a.seccion !== "Opinión");
      if (infCol1) usadosIds.add(infCol1.id);

      const infCol2 = notasConFoto[1] || listaEdicion.find(a => !usadosIds.has(a.id) && a.seccion !== "Opinión");
      if (infCol2) usadosIds.add(infCol2.id);

      const cintillo3 = [];
      for (const art of listaEdicion) {
        if (cintillo3.length >= 3) break;
        if (!usadosIds.has(art.id) && art.seccion !== "Opinión") {
          cintillo3.push(art);
          usadosIds.add(art.id);
        }
      }
      while (cintillo3.length < 3) {
        const fallback = listaEdicion.find(a => !usadosIds.has(a.id));
        if (!fallback) break;
        cintillo3.push(fallback);
        usadosIds.add(fallback.id);
      }

      const infCol3Top = listaEdicion.find(a => !usadosIds.has(a.id) && a.seccion !== "Opinión") ||
                         listaEdicion.find(a => !usadosIds.has(a.id));
      if (infCol3Top) usadosIds.add(infCol3Top.id);

      const aCargar = [principal, infCol1, infCol2].filter(Boolean);
      const fotosMap = {};
      await Promise.all(
        aCargar.map(async (art) => {
          fotosMap[art.id] = await cargarImagenParaPDF(art.imagen);
        })
      );

      const { jsPDF } = window.jspdf;
      const doc = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
      const pageW = 210;
      const pageH = 297;
      const margin = 9;
      const contentW = pageW - margin * 2;

      const fechaLarga = fechaObj.toLocaleDateString("es-ES", {
        weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "America/Caracas"
      }).toUpperCase();

      const dibujarRedesSociales = (xIni, yCentro, conEnlace = true) => {
        doc.setFillColor(15, 23, 42);
        doc.roundedRect(xIni, yCentro - 2.3, 3.8, 3.8, 0.7, 0.7, "F");
        doc.setFont("helvetica", "bold");
        doc.setFontSize(5.5);
        doc.setTextColor(255, 255, 255);
        doc.text("X", xIni + 1.9, yCentro + 0.55, { align: "center" });

        const xIg = xIni + 4.5;
        doc.setFillColor(29, 78, 216);
        doc.roundedRect(xIg, yCentro - 2.3, 3.8, 3.8, 0.9, 0.9, "F");
        doc.setDrawColor(255, 255, 255);
        doc.setLineWidth(0.28);
        doc.roundedRect(xIg + 0.75, yCentro - 1.55, 2.3, 2.3, 0.5, 0.5, "S");
        doc.circle(xIg + 1.9, yCentro - 0.4, 0.55, "S");

        doc.setFont("helvetica", "bold");
        doc.setFontSize(6.3);
        doc.setTextColor(15, 23, 42);
        doc.text("@elmetro_ve", xIg + 4.8, yCentro + 0.65);

        if (conEnlace) {
          doc.link(xIni, yCentro - 2.5, 4.2, 4.2, { url: URL_X });
          doc.link(xIg, yCentro - 2.5, 22, 4.2, { url: URL_IG });
        }
      };

      doc.setFillColor(250, 248, 243);
      doc.rect(0, 0, pageW, pageH, "F");

      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.35);
      doc.rect(margin - 1.5, 7, contentW + 3, pageH - 14);

      // BLOQUE 1: CABEZOTE + REDES + OREJA
      const yTop = 10;
      const hHeader = 30.5;
      const wMancheta = 126;
      const gapOreja = 4;
      const xOreja = margin + wMancheta + gapOreja;
      const wOreja = contentW - wMancheta - gapOreja;

      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.2);
      doc.setTextColor(71, 85, 105);
      doc.text("EDICIÓN DIGITAL IMPRIMIBLE  ·  CARACAS, VENEZUELA", margin, yTop + 2.4);

      doc.setFont("times", "bold");
      doc.setFontSize(26.5);
      doc.setTextColor(15, 23, 42);
      doc.text("EL METROPOLITANO", margin, yTop + 12.6);
      doc.link(margin, yTop + 3.5, wMancheta, 11, { url: URL_WEB });

      doc.setFont("helvetica", "bold");
      doc.setFontSize(7.1);
      doc.setTextColor(29, 78, 216);
      doc.text("PERIODISMO EN PROFUNDIDAD  ·  DIARISMO Y ANÁLISIS", margin, yTop + 17.3);

      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.4);
      doc.line(margin, yTop + 19.6, margin + wMancheta, yTop + 19.6);

      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.2);
      doc.setTextColor(15, 23, 42);
      doc.text(fechaLarga, margin, yTop + 24.4);

      dibujarRedesSociales(margin + wMancheta - 25.5, yTop + 23.7, true);

      doc.setLineWidth(0.9);
      doc.line(margin, yTop + 27.6, margin + wMancheta, yTop + 27.6);

      doc.setFillColor(241, 245, 249);
      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.35);
      doc.rect(xOreja, yTop, wOreja, hHeader - 2.9, "FD");
      doc.link(xOreja, yTop, wOreja, hHeader - 2.9, {
        url: notaOreja ? `${URL_WEB}articulo/${notaOreja.id}` : URL_WEB
      });

      doc.setFillColor(15, 23, 42);
      doc.rect(xOreja, yTop, wOreja, 4.8, "F");
      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.3);
      doc.setTextColor(254, 249, 195);
      doc.text(
        notaOreja ? `EN EL METROPOLITANO · ${notaOreja.seccion.toUpperCase()}` : "EN EL METROPOLITANO",
        xOreja + wOreja / 2,
        yTop + 3.4,
        { align: "center" }
      );

      if (notaOreja) {
        doc.setFont("times", "bold");
        doc.setFontSize(9.5);
        doc.setTextColor(17, 24, 39);
        const lTitOr = doc.splitTextToSize(notaOreja.titulo, wOreja - 4).slice(0, 2);
        doc.text(lTitOr, xOreja + 2, yTop + 8.6);

        const yBajOr = yTop + 8.6 + lTitOr.length * 3.7 + 0.5;
        doc.setFont("times", "normal");
        doc.setFontSize(7.3);
        doc.setTextColor(51, 65, 85);
        const lBajOr = doc.splitTextToSize(limpiarEtiquetasTexto(notaOreja.bajada || ""), wOreja - 4).slice(0, 3);
        doc.text(lBajOr, xOreja + 2, yBajOr);
      }

      // BLOQUE 2: APERTURA PRINCIPAL
      const yApInicio = yTop + hHeader + 1.5;
      const yApFin = 123;
      const wColPrincTxt = 74;
      const gapAp = 4;
      const xFotoPrinc = margin + wColPrincTxt + gapAp;
      const wFotoPrinc = contentW - wColPrincTxt - gapAp;

      if (principal) {
        let yTxt = yApInicio + 2.5;

        doc.setFont("helvetica", "bold");
        doc.setFontSize(7.2);
        doc.setTextColor(29, 78, 216);
        const antet = (principal.antetitulo || principal.seccion).toUpperCase();
        doc.text(antet, margin, yTxt);
        yTxt += 5.5;

        doc.setFont("times", "bold");
        doc.setFontSize(17.5);
        doc.setTextColor(17, 24, 39);
        const lTitP = doc.splitTextToSize(principal.titulo, wColPrincTxt).slice(0, 4);
        doc.text(lTitP, margin, yTxt);
        yTxt += lTitP.length * 6.4 + 1;

        doc.setFont("helvetica", "bold");
        doc.setFontSize(6.4);
        doc.setTextColor(100, 116, 139);
        doc.text(`POR ${principal.autor.toUpperCase()}`, margin, yTxt);
        yTxt += 3.8;

        const textoCompletoPrinc = limpiarEtiquetasTexto(
          `${principal.bajada || ""} ${(principal.cuerpo || []).join(" ")}`
        );
        const lineasDisponibles = Math.floor((yApFin - yTxt - 1) / 3.45);
        doc.setFont("times", "normal");
        doc.setFontSize(8.2);
        doc.setTextColor(30, 41, 59);
        const lCuerpoP = doc.splitTextToSize(textoCompletoPrinc, wColPrincTxt).slice(0, Math.max(4, lineasDisponibles));
        doc.text(lCuerpoP, margin, yTxt);

        const fotoP = fotosMap[principal.id];
        const hCajaFotoP = yApFin - yApInicio - 5;
        doc.setDrawColor(15, 23, 42);
        doc.setLineWidth(0.35);
        doc.rect(xFotoPrinc, yApInicio, wFotoPrinc, hCajaFotoP);

        if (fotoP) {
          doc.addImage(fotoP.dataUrl, "JPEG", xFotoPrinc + 0.4, yApInicio + 0.4, wFotoPrinc - 0.8, hCajaFotoP - 0.8);
        } else {
          doc.setFillColor(15, 23, 42);
          doc.rect(xFotoPrinc + 0.4, yApInicio + 0.4, wFotoPrinc - 0.8, hCajaFotoP - 0.8, "F");
          doc.setFont("times", "bold");
          doc.setFontSize(14);
          doc.setTextColor(254, 249, 195);
          doc.text("EL METROPOLITANO", xFotoPrinc + wFotoPrinc / 2, yApInicio + hCajaFotoP / 2 - 2, { align: "center" });
          doc.setFont("helvetica", "bold");
          doc.setFontSize(7.5);
          doc.setTextColor(255, 255, 255);
          doc.text("EDICIÓN DE PRIMERA PLANA", xFotoPrinc + wFotoPrinc / 2, yApInicio + hCajaFotoP / 2 + 4, { align: "center" });
        }

        doc.link(margin, yApInicio, contentW, yApFin - yApInicio, {
          url: `${URL_WEB}articulo/${principal.id}`
        });

        doc.setFont("helvetica", "italic");
        doc.setFontSize(6.3);
        doc.setTextColor(71, 85, 105);
        const pieFoto = doc.splitTextToSize(
          `${principal.seccion}: ${principal.bajada || principal.titulo}`,
          wFotoPrinc
        )[0];
        doc.text(pieFoto, xFotoPrinc, yApInicio + hCajaFotoP + 3.4);
      }

      // BLOQUE 3: TIRA HORIZONTAL DE 3 TITULARES BREVES
      const yTiraTop = 125.5;
      const yTiraBot = 144.5;
      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.6);
      doc.line(margin, yTiraTop, pageW - margin, yTiraTop);
      doc.setLineWidth(0.4);
      doc.line(margin, yTiraBot, pageW - margin, yTiraBot);

      if (cintillo3.length > 0) {
        const wColTira = contentW / 3;
        cintillo3.slice(0, 3).forEach((item, idx) => {
          const xT = margin + idx * wColTira;
          if (idx > 0) {
            doc.setDrawColor(148, 163, 184);
            doc.setLineWidth(0.3);
            doc.line(xT, yTiraTop + 2, xT, yTiraBot - 2);
          }
          const padT = idx === 0 ? 0 : 3;
          doc.setFont("helvetica", "bold");
          doc.setFontSize(6.2);
          doc.setTextColor(29, 78, 216);
          doc.text(item.seccion.toUpperCase(), xT + padT, yTiraTop + 4);

          doc.setFont("times", "bold");
          doc.setFontSize(9.4);
          doc.setTextColor(17, 24, 39);
          const lTitT = doc.splitTextToSize(item.titulo, wColTira - padT - 3).slice(0, 3);
          doc.text(lTitT, xT + padT, yTiraTop + 8);

          doc.link(xT, yTiraTop, wColTira, yTiraBot - yTiraTop, {
            url: `${URL_WEB}articulo/${item.id}`
          });
        });
      }

      // BLOQUE 4: CUERPO INFERIOR A 3 COLUMNAS
      const yInfTop = 147.5;
      const yInfBot = 254.5;
      const gapInf = 4;
      const wColInf1 = 64;
      const wColInf2 = 64;
      const wColInf3 = contentW - wColInf1 - wColInf2 - gapInf * 2;

      const xCol1 = margin;
      const xCol2 = margin + wColInf1 + gapInf;
      const xCol3 = xCol2 + wColInf2 + gapInf;

      doc.setDrawColor(148, 163, 184);
      doc.setLineWidth(0.3);
      doc.line(xCol2 - gapInf / 2, yInfTop, xCol2 - gapInf / 2, yInfBot);
      doc.line(xCol3 - gapInf / 2, yInfTop, xCol3 - gapInf / 2, yInfBot);

      const renderColumnaConFotoArriba = (nota, xCol, wCol, yIni, yFin) => {
        if (!nota) return;
        let yCur = yIni;
        const foto = fotosMap[nota.id];

        if (foto) {
          const hFotoCol = 37;
          doc.setDrawColor(15, 23, 42);
          doc.setLineWidth(0.3);
          doc.rect(xCol, yCur, wCol, hFotoCol);
          doc.addImage(foto.dataUrl, "JPEG", xCol + 0.3, yCur + 0.3, wCol - 0.6, hFotoCol - 0.6);
          yCur += hFotoCol + 4;
        } else {
          yCur += 2.5;
        }

        doc.setFont("helvetica", "bold");
        doc.setFontSize(6.4);
        doc.setTextColor(29, 78, 216);
        doc.text(`${nota.seccion.toUpperCase()}  ·  ${nota.autor.toUpperCase()}`, xCol, yCur);
        yCur += 4;

        doc.setFont("times", "bold");
        doc.setFontSize(11);
        doc.setTextColor(17, 24, 39);
        const lTit = doc.splitTextToSize(nota.titulo, wCol).slice(0, 3);
        doc.text(lTit, xCol, yCur);
        yCur += lTit.length * 4.3 + 1.2;

        const textoCuerpo = limpiarEtiquetasTexto(`${nota.bajada || ""} ${(nota.cuerpo || []).join(" ")}`);
        const maxLineas = Math.floor((yFin - yCur) / 3.45);
        if (maxLineas > 0) {
          doc.setFont("times", "normal");
          doc.setFontSize(8);
          doc.setTextColor(30, 41, 59);
          const lTxt = doc.splitTextToSize(textoCuerpo, wCol).slice(0, maxLineas);
          doc.text(lTxt, xCol, yCur);
        }

        doc.link(xCol, yIni, wCol, yFin - yIni, {
          url: `${URL_WEB}articulo/${nota.id}`
        });
      };

      renderColumnaConFotoArriba(infCol1, xCol1, wColInf1, yInfTop, yInfBot);
      renderColumnaConFotoArriba(infCol2, xCol2, wColInf2, yInfTop, yInfBot);

      let yC3 = yInfTop + 2.5;
      const yCortePodcast = 197;

      if (infCol3Top) {
        doc.setFont("helvetica", "bold");
        doc.setFontSize(6.3);
        doc.setTextColor(29, 78, 216);
        doc.text(infCol3Top.seccion.toUpperCase(), xCol3, yC3);
        yC3 += 3.8;

        doc.setFont("times", "bold");
        doc.setFontSize(10.2);
        doc.setTextColor(17, 24, 39);
        const lTit3 = doc.splitTextToSize(infCol3Top.titulo, wColInf3).slice(0, 3);
        doc.text(lTit3, xCol3, yC3);
        yC3 += lTit3.length * 4 + 1;

        const txt3 = limpiarEtiquetasTexto(`${infCol3Top.bajada || ""} ${(infCol3Top.cuerpo || []).join(" ")}`);
        const lin3 = Math.floor((yCortePodcast - yC3 - 2) / 3.4);
        if (lin3 > 0) {
          doc.setFont("times", "normal");
          doc.setFontSize(7.9);
          doc.setTextColor(51, 65, 85);
          doc.text(doc.splitTextToSize(txt3, wColInf3).slice(0, lin3), xCol3, yC3);
        }

        doc.link(xCol3, yInfTop, wColInf3, yCortePodcast - yInfTop, {
          url: `${URL_WEB}articulo/${infCol3Top.id}`
        });
      }

      // AFICHE PUBLICITARIO DEL PODCAST EN AMARILLO OPINIÓN
      const hBoxPod = yInfBot - yCortePodcast;
      const cxPod = xCol3 + wColInf3 / 2;

      doc.setFillColor(254, 249, 195);
      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.45);
      doc.rect(xCol3, yCortePodcast, wColInf3, hBoxPod, "FD");

      doc.setDrawColor(29, 78, 216);
      doc.setLineWidth(0.25);
      doc.rect(xCol3 + 1.5, yCortePodcast + 1.5, wColInf3 - 3, hBoxPod - 3);

      doc.setFillColor(15, 23, 42);
      doc.rect(xCol3 + 1.5, yCortePodcast + 1.5, wColInf3 - 3, 6.2, "F");
      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.5);
      doc.setTextColor(254, 249, 195);
      doc.text("PODCAST · EL METROPOLITANO", cxPod, yCortePodcast + 5.6, { align: "center" });

      const yWave = yCortePodcast + 13.8;
      const alturasOndas = [2.2, 4.5, 6.8, 3.8, 7.6, 4.8, 2.5, 5.8, 3.0];
      const anchoBarra = 1.15;
      const gapBarra = 1.35;
      const anchoTotalOndas = alturasOndas.length * (anchoBarra + gapBarra) - gapBarra;
      const xStartOndas = cxPod - anchoTotalOndas / 2;

      doc.setFillColor(29, 78, 216);
      alturasOndas.forEach((hBar, i) => {
        const xB = xStartOndas + i * (anchoBarra + gapBarra);
        doc.rect(xB, yWave - hBar / 2, anchoBarra, hBar, "F");
      });

      doc.setFont("times", "bold");
      doc.setFontSize(12);
      doc.setTextColor(15, 23, 42);
      doc.text("Escucha el podcast", cxPod, yCortePodcast + 23.2, { align: "center" });
      doc.text("de El Metropolitano", cxPod, yCortePodcast + 28.4, { align: "center" });
      doc.setTextColor(29, 78, 216);
      doc.text("en nuestra web", cxPod, yCortePodcast + 33.6, { align: "center" });

      doc.setDrawColor(15, 23, 42);
      doc.setLineWidth(0.25);
      doc.line(xCol3 + 10, yCortePodcast + 37.2, xCol3 + wColInf3 - 10, yCortePodcast + 37.2);

      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.1);
      doc.setTextColor(71, 85, 105);
      doc.text("ANÁLISIS Y CRÓNICA SONORA", cxPod, yCortePodcast + 41.3, { align: "center" });

      const wBtnPod = wColInf3 - 11;
      const hBtnPod = 7.4;
      const xBtnPod = xCol3 + 5.5;
      const yBtnPod = yCortePodcast + 44.5;
      doc.setFillColor(29, 78, 216);
      doc.roundedRect(xBtnPod, yBtnPod, wBtnPod, hBtnPod, 1, 1, "F");

      const xPlay = xBtnPod + 7.5;
      const yPlay = yBtnPod + hBtnPod / 2;
      doc.setFillColor(254, 249, 195);
      doc.triangle(xPlay, yPlay - 1.5, xPlay, yPlay + 1.5, xPlay + 2.5, yPlay, "F");

      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.8);
      doc.setTextColor(255, 255, 255);
      doc.text("ESCUCHAR EPISODIOS", xBtnPod + wBtnPod / 2 + 1.8, yBtnPod + 4.8, { align: "center" });

      doc.link(xCol3, yCortePodcast, wColInf3, hBoxPod, { url: URL_PODCAST });

      // BLOQUE 5: FALDÓN PUBLICITARIO INFERIOR
      const yAd = 257;
      const hAd = 25.5;

      doc.setFillColor(15, 23, 42);
      doc.rect(margin, yAd, contentW, hAd, "F");

      doc.setDrawColor(254, 249, 195);
      doc.setLineWidth(0.45);
      doc.setLineDashPattern([2.5, 1.8], 0);
      doc.rect(margin + 1.5, yAd + 1.5, contentW - 3, hAd - 3);
      doc.setLineDashPattern([], 0);

      doc.setFont("helvetica", "bold");
      doc.setFontSize(7.2);
      doc.setTextColor(254, 249, 195);
      doc.text("ESPACIO PUBLICITARIO DISPONIBLE  ·  FALDÓN DE PRIMERA PLANA", pageW / 2, yAd + 6.8, { align: "center" });

      doc.setFont("times", "bold");
      doc.setFontSize(12.5);
      doc.setTextColor(255, 255, 255);
      doc.text("Anuncia tu marca, empresa o servicio en El Metropolitano", pageW / 2, yAd + 13.5, { align: "center" });

      doc.setFont("helvetica", "bold");
      doc.setFontSize(7.3);
      doc.setTextColor(147, 197, 253);
      doc.text("Clic aquí para ver nuestro Media Kit: elmetro-news-9rkg.vercel.app/mediakit.html  ·  WhatsApp: +58 412 906 40 70", pageW / 2, yAd + 19.8, { align: "center" });

      doc.link(margin, yAd, contentW, hAd, { url: URL_MEDIAKIT });

      // PIE DE PÁGINA CON REDES SOCIALES GRÁFICAS
      doc.setFont("helvetica", "bold");
      doc.setFontSize(6.2);
      doc.setTextColor(100, 116, 139);
      doc.text(
        `EL METROPOLITANO  ·  ${fechaLarga}  ·  SÍGUENOS EN X E INSTAGRAM:`,
        pageW / 2 - 14,
        pageH - 8.5,
        { align: "center" }
      );
      dibujarRedesSociales(pageW / 2 + 37, pageH - 9.2, true);

      return { doc, fechaISO };
    }

    async function renderizarPrimeraPlanaBlobPNG() {
      const { doc, fechaISO } = await construirDocumentoPDF();
      const nombreBase = `El_Metropolitano_Primera_Plana_${fechaISO}`;

      const pdfBytes = doc.output("arraybuffer");
      const pdfDoc = await window.pdfjsLib.getDocument({ data: pdfBytes }).promise;
      const pagina = await pdfDoc.getPage(1);

      const viewport = pagina.getViewport({ scale: 2.6 });
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(viewport.width);
      canvas.height = Math.round(viewport.height);
      const ctx = canvas.getContext("2d");

      await pagina.render({ canvasContext: ctx, viewport }).promise;

      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
      return { blob, nombreBase };
    }

    function descargarBlobComoArchivo(blob, nombreArchivo) {
      if (!blob) return;
      const urlObj = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = urlObj;
      enlace.download = nombreArchivo;
      document.body.appendChild(enlace);
      enlace.click();
      document.body.removeChild(enlace);
      URL.revokeObjectURL(urlObj);
    }

    async function generarEdicion(formato = "pdf") {
      if (!ARTICULOS_GLOBALES.length) {
        alert("Aún se están cargando las noticias de la edición. Intenta en unos segundos.");
        return;
      }

      const btnPdf = document.getElementById("btn-descargar-pdf");
      const textoOriginalBtn = btnPdf ? btnPdf.innerHTML : "";
      if (btnPdf) {
        btnPdf.disabled = true;
        btnPdf.innerHTML = formato === "png"
          ? "<span>⏳ Generando imagen PNG...</span>"
          : "<span>⏳ Diagramando PDF...</span>";
      }

      try {
        if (formato === "png") {
          const { blob, nombreBase } = await renderizarPrimeraPlanaBlobPNG();
          descargarBlobComoArchivo(blob, `${nombreBase}.png`);
        } else {
          const { doc, fechaISO } = await construirDocumentoPDF();
          doc.save(`El_Metropolitano_Primera_Plana_${fechaISO}.pdf`);
        }
      } catch (error) {
        console.error("Error generando la edición:", error);
        alert("Ocurrió un inconveniente al generar el archivo. Intenta nuevamente.");
      } finally {
        if (btnPdf) {
          btnPdf.disabled = false;
          btnPdf.innerHTML = textoOriginalBtn;
        }
      }
    }

    async function compartirPrimeraPlana() {
      if (!ARTICULOS_GLOBALES.length) {
        alert("Aún se están cargando las noticias de la edición. Intenta en unos segundos.");
        return;
      }

      const btnPdf = document.getElementById("btn-descargar-pdf");
      const textoOriginalBtn = btnPdf ? btnPdf.innerHTML : "";
      if (btnPdf) {
        btnPdf.disabled = true;
        btnPdf.innerHTML = "<span>⏳ Preparando para compartir...</span>";
      }

      try {
        const { blob, nombreBase } = await renderizarPrimeraPlanaBlobPNG();
        if (!blob) throw new Error("No se pudo generar la imagen");

        const archivoImagen = new File([blob], `${nombreBase}.png`, { type: "image/png" });
        const textoCompartir = "Primera Plana de El Metropolitano 📰 Lee la edición completa en: https://elmetro-news-9rkg.vercel.app/ · @elmetro_ve";

        if (navigator.canShare && navigator.canShare({ files: [archivoImagen] })) {
          await navigator.share({
            title: "Primera Plana — El Metropolitano",
            text: textoCompartir,
            files: [archivoImagen]
          });
        } else {
          descargarBlobComoArchivo(blob, `${nombreBase}.png`);
          const urlWa = `https://wa.me/?text=${encodeURIComponent(textoCompartir)}`;
          window.open(urlWa, "_blank", "noopener,noreferrer");
        }
      } catch (error) {
        if (error && error.name !== "AbortError") {
          console.error("Error al compartir primera plana:", error);
          alert("No se pudo abrir el menú de compartir. Puedes descargar la imagen PNG y enviarla manualmente.");
        }
      } finally {
        if (btnPdf) {
          btnPdf.disabled = false;
          btnPdf.innerHTML = textoOriginalBtn;
        }
      }
    }

    function generarEdicionPDF() {
      return generarEdicion("pdf");
    }

    document.getElementById("fecha-actual").textContent = formatearFechaOrtografica(new Date());
    cargarNoticiasDesdeSupabase();
  </script>
</body>
</html>
