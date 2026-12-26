const SUPABASE_URL = "https://ozebjrugyqamizxkhxzy.supabase.co";
const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4";
const SITE_URL = "https://metropolitanove.com";
const KOFI_URL = "https://ko-fi.com/elmetropolitano";

const FAVICON_SVG_DATA_URI = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='10' fill='%230F172A'/%3E%3Crect x='8' y='52' width='48' height='5' rx='1.5' fill='%231D4ED8'/%3E%3Ctext x='32' y='44' text-anchor='middle' font-family='Georgia, serif' font-weight='900' font-size='40' fill='%23FFFFFF'%3EM%3C/text%3E%3C/svg%3E";

// =========================================================================
// PAUTA DIRECTA · EL METROPOLITANO (ENLAZA AL MEDIA KIT Y WHATSAPP)
// =========================================================================
const SCRIPT_RED_PUBLICITARIA = "";

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function escapeJsonLd(obj) {
  return JSON.stringify(obj)
    .replace(/</g, "\\u003c")
    .replace(/>/g, "\\u003e")
    .replace(/&/g, "\\u0026");
}

function formatearFechaOrtografica(fechaObj, timeZone) {
  const optsDia = timeZone ? { weekday: "long", timeZone } : { weekday: "long" };
  const optsMes = timeZone ? { month: "long", timeZone } : { month: "long" };
  const optsNumDia = timeZone ? { day: "numeric", timeZone } : { day: "numeric" };
  const optsAnio = timeZone ? { year: "numeric", timeZone } : { year: "numeric" };

  const diaSemana = fechaObj.toLocaleDateString("es-ES", optsDia);
  const diaSemanaCapitalizado = diaSemana.charAt(0).toUpperCase() + diaSemana.slice(1).toLowerCase();
  const diaMes = fechaObj.toLocaleDateString("es-ES", optsNumDia);
  const mesMinuscula = fechaObj.toLocaleDateString("es-ES", optsMes).toLowerCase();
  const anio = fechaObj.toLocaleDateString("es-ES", optsAnio);
  return `${diaSemanaCapitalizado}, ${diaMes} de ${mesMinuscula} de ${anio}`;
}

function formatearParrafos(cuerpo) {
  const bloques = String(cuerpo || "").split(/\n\s*\n/).filter(p => p.trim() !== "");
  return bloques.map(bloque => {
    const linea = bloque.trim();

    // Imagen intercalada ![pie](url)
    const matchImg = linea.match(/^!\[(.*?)\]\((https?:\/\/[^\s)]+)\)$/);
    if (matchImg) {
      const pie = escapeHtml(matchImg[1]);
      const url = escapeHtml(matchImg[2]);
      return `
        <figure class="my-8 bg-slate-50 border border-slate-200 p-2 rounded">
          <img src="${url}" alt="${pie}" class="w-full max-h-[540px] object-contain mx-auto" />
          ${pie ? `<figcaption class="text-xs text-slate-500 mt-2 px-1 italic">${pie}</figcaption>` : ""}
        </figure>`;
    }

    // Intertítulo ##
    if (linea.startsWith("## ")) {
      return `<h2 class="font-serif font-bold text-2xl text-marino mt-8 mb-3">${escapeHtml(linea.replace(/^##\s+/, ""))}</h2>`;
    }

    // Cita destacada >
    if (linea.startsWith("> ")) {
      return `<blockquote class="border-l-4 border-rey bg-slate-50 px-5 py-3 my-6 font-serif italic text-lg text-marino">${escapeHtml(linea.replace(/^>\s+/, ""))}</blockquote>`;
    }

    // Formato en línea (negritas, cursivas, subrayado y enlaces)
    let html = escapeHtml(linea)
      .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="text-rey underline font-medium hover:text-marino">$1</a>')
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*(.+?)\*/g, "<em>$1</em>")
      .replace(/&lt;u&gt;(.+?)&lt;\/u&gt;/gi, "<u>$1</u>");

    return `<p class="mb-5 leading-relaxed text-slate-800 text-base sm:text-lg">${html}</p>`;
  }).join("\n");
}

function extraerEmbedVideo(url) {
  if (!url) return "";
  const ytMatch = url.match(/(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/);
  if (ytMatch) {
    return `
      <div class="my-6 aspect-video w-full overflow-hidden rounded border border-slate-200">
        <iframe class="w-full h-full" src="https://www.youtube.com/embed/${ytMatch[1]}" frameborder="0" allowfullscreen></iframe>
      </div>`;
  }
  return `<video controls class="w-full my-6 rounded border border-slate-200"><source src="${escapeHtml(url)}"></video>`;
}

export default async function handler(req, res) {
  const { id } = req.query;
  if (!id) {
    return res.status(400).send("Falta el identificador del artículo.");
  }

  try {
    const headers = {
      apikey: SUPABASE_ANON_KEY,
      Authorization: `Bearer ${SUPABASE_ANON_KEY}`
    };

    const [respArt, respTicker] = await Promise.all([
      fetch(`${SUPABASE_URL}/rest/v1/articulos?id=eq.${encodeURIComponent(id)}&publicado=eq.true&select=*`, { headers }),
      fetch(`${SUPABASE_URL}/rest/v1/articulos?publicado=eq.true&select=id,titulo,seccion&order=created_at.desc&limit=8`, { headers })
    ]);

    const datos = await respArt.json();
    const ultimas = await respTicker.json();

    if (!Array.isArray(datos) || datos.length === 0) {
      return res.status(404).send(`
        <!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><title>Noticia no encontrada · El Metropolitano</title>
        <meta name="robots" content="noindex, nofollow" />
        <link rel="icon" type="image/svg+xml" href="${FAVICON_SVG_DATA_URI}" />
        <link rel="apple-touch-icon" href="${FAVICON_SVG_DATA_URI}" />
        </head>
        <body style="font-family:sans-serif;text-align:center;padding:4rem;">
          <h1>Artículo no encontrado</h1>
          <p>Es posible que haya sido retirado o el enlace sea incorrecto.</p>
          <a href="/" style="color:#1D4ED8;font-weight:bold;">← Volver a la portada de El Metropolitano</a>
        </body></html>`);
    }

    const art = datos[0];
    const urlCanonica = `${SITE_URL}/articulo/${art.id}`;
    const tituloPlano = String(art.titulo || "El Metropolitano").trim();
    const bajadaPlana = String(art.bajada || tituloPlano).trim();
    const seccionPlana = String(art.seccion || "Actualidad").trim();
    const autorPlano = String(art.autor || "Redacción El Metropolitano").trim();

    const tituloEsc = escapeHtml(tituloPlano);
    const bajadaEsc = escapeHtml(bajadaPlana);
    const seccionEsc = escapeHtml(seccionPlana);
    const autorEsc = escapeHtml(autorPlano);
    const fuenteEsc = escapeHtml(art.fuente || "El Metropolitano");
    const imagenAbsoluta = art.imagen_url ? String(art.imagen_url).trim() : `${SITE_URL}/og-default.jpeg`;
    const imagenMeta = escapeHtml(imagenAbsoluta);

    const fechaPubObj = new Date(art.created_at || Date.now());
    const fechaModObj = new Date(art.updated_at || art.created_at || Date.now());
    const fechaPubIso = fechaPubObj.toISOString();
    const fechaModIso = fechaModObj.toISOString();

    const fechaActualCabecera = formatearFechaOrtografica(new Date(), "America/Caracas");
    const fechaPublicacion = formatearFechaOrtografica(fechaPubObj, "America/Caracas");

    const esRedaccion = /redacci[oó]n/i.test(autorPlano);
    const schemaNewsArticle = {
      "@context": "https://schema.org",
      "@type": "NewsArticle",
      mainEntityOfPage: {
        "@type": "WebPage",
        "@id": urlCanonica
      },
      headline: tituloPlano,
      description: bajadaPlana,
      image: [imagenAbsoluta],
      datePublished: fechaPubIso,
      dateModified: fechaModIso,
      articleSection: seccionPlana,
      inLanguage: "es-VE",
      author: {
        "@type": esRedaccion ? "Organization" : "Person",
        name: autorPlano
      },
      publisher: {
        "@type": "Organization",
        name: "El Metropolitano",
        url: SITE_URL,
        logo: {
          "@type": "ImageObject",
          url: `${SITE_URL}/og-default.jpeg`
        }
      }
    };

    const listaTicker = Array.isArray(ultimas) && ultimas.length > 0 ? ultimas : [art];
    const itemsTickerHtml = listaTicker.map(t => `
      <a href="/articulo/${t.id}" class="inline-flex items-center gap-2 mx-6 hover:text-amber-300 transition cursor-pointer">
        <span class="text-[10px] font-extrabold uppercase tracking-wider text-amber-300">${escapeHtml(t.seccion || "Actualidad")}</span>
        <span class="text-slate-400">•</span>
        <span>${escapeHtml(t.titulo)}</span>
      </a>
    `).join('<span class="text-rey font-black select-none">///</span>');

    const duracionTicker = Math.max(24, listaTicker.length * 7);

    const seccionesMenu = ["Venezuela", "Internacional", "Deportes", "Cultura", "Opinión", "Especiales", "Podcast"];
    const navItemsHtml = seccionesMenu.map(sec => {
      const activa = (art.seccion || "").toLowerCase() === sec.toLowerCase();
      const clases = activa ? "metro-nav-link activa" : "metro-nav-link";
      return `<a href="/?sec=${encodeURIComponent(sec)}" class="${clases}">${sec}</a>`;
    }).join("");

    const bloquePublicitarioHtml = SCRIPT_RED_PUBLICITARIA.trim()
      ? SCRIPT_RED_PUBLICITARIA
      : `
        <a href="/mediakit.html" class="group block w-full py-2">
          <span class="font-serif font-bold text-base sm:text-lg text-marino group-hover:text-rey transition block">
            Anuncia tu marca aquí
          </span>
          <span class="text-xs text-slate-600 mt-1 block">
            Posiciona tu empresa o servicio en las lecturas de El Metropolitano
          </span>
          <span class="text-xs font-bold text-rey mt-1.5 inline-block group-hover:underline">
            Ver Media Kit y tarifas →
          </span>
        </a>`;

    const tieneBioOFoto = art.mostrar_bio && (art.bio_autor || art.foto_autor);
    const bloqueBioAutorHtml = tieneBioOFoto
      ? `
        <section aria-label="Sobre el autor" class="my-9 border-y border-slate-300 py-5 flex items-start gap-4">
          ${art.foto_autor ? `
            <img src="${escapeHtml(art.foto_autor)}" alt="${autorEsc}" class="w-16 h-16 sm:w-20 sm:h-20 rounded-full object-cover border border-slate-200 shrink-0 shadow-sm" />
          ` : ""}
          <div class="min-w-0 flex-1">
            <span class="text-[10px] font-extrabold uppercase tracking-widest text-rey block">Sobre el autor</span>
            <div class="mt-0.5 flex flex-wrap items-baseline gap-2">
              <h3 class="font-serif font-bold text-base sm:text-lg text-marino">${autorEsc}</h3>
              ${art.rol_autor ? `<span class="text-xs font-medium text-slate-500">· ${escapeHtml(art.rol_autor)}</span>` : ""}
            </div>
            ${art.bio_autor ? `
              <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
                ${escapeHtml(art.bio_autor)}
              </p>` : ""}
          </div>
        </section>`
      : "";

    const html = `<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${tituloEsc} — El Metropolitano</title>
  <meta name="description" content="${bajadaEsc}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="${urlCanonica}" />

  <!-- Favicon Monograma El Metropolitano -->
  <link rel="icon" type="image/svg+xml" href="${FAVICON_SVG_DATA_URI}" />
  <link rel="apple-touch-icon" href="${FAVICON_SVG_DATA_URI}" />

  <!-- Open Graph / WhatsApp / Facebook -->
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="El Metropolitano" />
  <meta property="og:locale" content="es_VE" />
  <meta property="og:title" content="${tituloEsc}" />
  <meta property="og:description" content="${bajadaEsc}" />
  <meta property="og:url" content="${urlCanonica}" />
  <meta property="og:image" content="${imagenMeta}" />
  <meta property="article:section" content="${seccionEsc}" />
  <meta property="article:published_time" content="${fechaPubIso}" />
  <meta property="article:modified_time" content="${fechaModIso}" />

  <!-- Twitter / X -->
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="${tituloEsc}" />
  <meta name="twitter:description" content="${bajadaEsc}" />
  <meta name="twitter:image" content="${imagenMeta}" />

  <!-- Datos estructurados NewsArticle -->
  <script type="application/ld+json">${escapeJsonLd(schemaNewsArticle)}</script>

  <script src="https://cdn.tailwindcss.com"></script>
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

    /* BARRA DE NAVEGACIÓN DINÁMICA (BLANCO + CONTRASTE AZUL) */
    .metro-nav-scroll {
      scrollbar-width: none;
    }
    .metro-nav-scroll::-webkit-scrollbar {
      display: none;
    }
    .metro-nav-link {
      position: relative;
      display: inline-flex;
      align-items: center;
      height: 100%;
      padding: 0 16px;
      font-size: 14px;
      font-weight: 800;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: #0F172A;
      white-space: nowrap;
      text-decoration: none;
      transition: background-color 0.2s ease, color 0.2s ease;
    }
    .metro-nav-link::after {
      content: "";
      position: absolute;
      left: 50%;
      bottom: 0;
      width: 0;
      height: 3px;
      background-color: #1D4ED8;
      transition: width 0.25s ease, left 0.25s ease;
    }
    .metro-nav-link:hover,
    .metro-nav-link.activa {
      background-color: rgba(29, 78, 216, 0.08);
      color: #1D4ED8;
    }
    .metro-nav-link:hover::after,
    .metro-nav-link.activa::after {
      width: 100%;
      left: 0;
    }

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
      animation: tickerDesplazar ${duracionTicker}s linear infinite;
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
  <div class="bg-marino text-white text-xs py-2 px-4">
    <div class="max-w-7xl mx-auto flex flex-wrap justify-between items-center gap-2">
      <div class="flex items-center space-x-3">
        <span id="fecha-actual" class="text-slate-300 font-medium">${fechaActualCabecera}</span>
        <span class="text-slate-600 hidden sm:inline">|</span>
        <span class="uppercase tracking-wider font-semibold text-amber-200 hidden sm:inline">Edición Digital</span>
      </div>
      <div class="flex items-center space-x-4">
        <a href="/" class="hover:text-amber-200 transition font-semibold">🏠 Inicio</a>
        <a href="/?sec=Podcast" class="hover:text-amber-200 transition flex items-center gap-1.5 font-medium">
          <span class="w-2 h-2 rounded-full bg-rey inline-block animate-pulse"></span>
          <span>Podcast</span>
        </a>
      </div>
    </div>
  </div>

  <!-- CABECERA CON ESPACIOS PUBLICITARIOS LATERALES + BARRA DE SECCIONES + CINTILLO CORREDIZO -->
  <header class="max-w-7xl mx-auto px-4 pt-5 pb-3">
    <div class="flex flex-col lg:flex-row items-center justify-between gap-4 pb-4">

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
        <a href="/" class="inline-block group">
          <span class="font-serif font-black text-3xl sm:text-5xl tracking-tight text-tinta group-hover:text-marino transition block">
            EL METROPOLITANO
          </span>
          <div class="flex items-center justify-center gap-2 mt-1">
            <span class="h-[2px] w-10 bg-rey"></span>
            <span class="text-[10px] uppercase tracking-[0.25em] text-rey font-bold">Periodismo en Profundidad</span>
            <span class="h-[2px] w-10 bg-rey"></span>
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

    <!-- BARRA DE SECCIONES DINÁMICA -->
    <nav class="bg-white border-y-2 border-marino sticky top-0 z-30 shadow-sm">
      <div class="max-w-7xl mx-auto flex items-center justify-between h-[52px] px-2">
        <div class="metro-nav-scroll flex items-center h-full overflow-x-auto w-full">
          ${navItemsHtml}
        </div>
      </div>
    </nav>

    <!-- CINTILLO CORREDIZO DE NOTICIAS DEL DÍA -->
    <div class="mt-3 bg-marino text-white border border-marino flex items-center text-xs sm:text-sm overflow-hidden shadow-sm">
      <div class="bg-rey text-white font-extrabold uppercase tracking-wider px-3 py-2 text-[11px] shrink-0 flex items-center gap-2 z-10 shadow">
        <span class="w-2 h-2 rounded-full bg-amber-300 animate-ping"></span>
        <span>Noticias del Día</span>
      </div>
      <div class="ticker-wrap py-2">
        <div class="ticker-track font-medium text-slate-100">
          ${itemsTickerHtml}<span class="text-rey font-black select-none">///</span>${itemsTickerHtml}
        </div>
      </div>
    </div>
  </header>

  <!-- CONTENIDO DEL ARTÍCULO -->
  <main class="max-w-3xl mx-auto px-4 py-8">
    <div class="mb-4 flex flex-wrap items-center gap-2 text-xs font-extrabold uppercase tracking-wider text-rey">
      <a href="/?sec=${encodeURIComponent(art.seccion || "")}" class="hover:underline">${seccionEsc}</a>
      ${art.antetitulo ? `<span class="text-slate-400">·</span><span class="text-slate-600">${escapeHtml(art.antetitulo)}</span>` : ""}
    </div>

    <h1 class="font-serif font-black text-3xl sm:text-5xl text-tinta leading-tight">
      ${tituloEsc}
    </h1>

    <p class="text-lg sm:text-xl text-slate-600 font-serif mt-4 leading-relaxed">
      ${bajadaEsc}
    </p>

    <!-- METADATOS Y COMPARTIR -->
    <div class="mt-6 py-4 border-y border-slate-200 flex flex-wrap items-center justify-between gap-4 text-xs text-slate-600">
      <div class="flex items-center gap-3">
        ${art.foto_autor ? `<img src="${escapeHtml(art.foto_autor)}" alt="${autorEsc}" class="w-10 h-10 rounded-full object-cover border border-slate-200 shrink-0" />` : ""}
        <div>
          <span class="block text-sm text-marino font-bold">${autorEsc}</span>
          ${art.rol_autor ? `<span class="block text-slate-500">${escapeHtml(art.rol_autor)}</span>` : ""}
          <span class="block text-slate-400 mt-0.5">${fechaPublicacion} · Fuente: ${fuenteEsc}</span>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <button onclick="copiarEnlace()" id="btn-copiar" class="bg-slate-100 hover:bg-rey hover:text-white text-marino font-bold px-3 py-1.5 rounded transition">
          🔗 Copiar enlace
        </button>
        <a href="https://wa.me/?text=${encodeURIComponent(art.titulo + " — " + urlCanonica)}" target="_blank" rel="noopener noreferrer" class="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-3 py-1.5 rounded transition">
          WhatsApp
        </a>
      </div>
    </div>

    <!-- MULTIMEDIA PRINCIPAL -->
    ${art.imagen_url ? `
      <figure class="my-8">
        <img src="${escapeHtml(art.imagen_url)}" alt="${tituloEsc}" class="w-full max-h-[540px] object-cover rounded" />
      </figure>` : ""}

    ${art.audio_url ? `
      <div class="my-6 bg-amarillo border border-marino/20 p-4 rounded">
        <span class="text-[11px] font-extrabold uppercase tracking-wider text-rey block mb-2">🎧 Escuchar episodio / audio adjunto</span>
        <audio controls class="w-full"><source src="${escapeHtml(art.audio_url)}"></audio>
      </div>` : ""}

    ${extraerEmbedVideo(art.video_url)}

    <!-- CUERPO DE LA NOTICIA -->
    <article class="mt-8 font-serif">
      ${formatearParrafos(art.cuerpo)}
    </article>

    <!-- TARJETA BIOGRAFÍA Y FOTO DEL AUTOR (ESTILO EL PAÍS / EL MUNDO) -->
    ${bloqueBioAutorHtml}

    <!-- BLOQUE EDITORIAL DE APOYO AL FINAL DEL ARTÍCULO -->
    <section aria-label="Apoya a El Metropolitano" class="my-10 bg-slate-50 border-l-4 border-rey border-y border-r border-slate-200 rounded-r p-5 sm:p-6 shadow-sm">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div class="space-y-1.5">
          <span class="inline-block bg-amarillo text-marino text-[10px] font-extrabold uppercase tracking-widest px-2 py-0.5 rounded border border-amber-300">
            💛 Apóyanos
          </span>
          <h3 class="font-serif font-bold text-lg text-marino leading-snug pt-0.5">
            El Metropolitano es un medio 100% independiente.
          </h3>
          <p class="text-xs sm:text-sm text-slate-600 leading-relaxed">
            No recibimos financiamiento que no sea de nuestros lectores y anunciantes. Si te gusta nuestro trabajo, apóyanos para que podamos seguir haciendo periodismo sin barreras.
          </p>
        </div>
        <div class="shrink-0">
          <a href="${KOFI_URL}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center justify-center gap-2 w-full sm:w-auto bg-rey hover:bg-blue-700 text-white font-bold text-xs sm:text-sm px-4 py-2.5 rounded shadow-sm transition">
            <span>☕ Apoyar en Ko-fi</span>
            <span>↗</span>
          </a>
        </div>
      </div>

      <!-- DESPLEGABLE DISCRETO PARA APORTAR DESDE VENEZUELA (PAGO MÓVIL / BINANCE) -->
      <details class="mt-4 pt-3 border-t border-slate-200/90 group">
        <summary class="cursor-pointer text-xs font-bold text-marino hover:text-rey transition flex items-center justify-between select-none">
          <span>💳 ¿Prefieres aportar por Pago Móvil (Bs.) o Binance ID? Ver datos</span>
          <span class="text-[11px] text-slate-400 group-open:rotate-180 transition-transform">▾</span>
        </summary>

        <div class="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
          <!-- PAGO MÓVIL -->
          <div class="bg-white border border-slate-200 rounded p-3">
            <div class="flex items-center justify-between mb-1.5">
              <span class="font-extrabold uppercase tracking-wider text-rey text-[11px]">📱 Pago Móvil (Bs.)</span>
              <button type="button" onclick="copiarDatoAporte('BBVA Provincial (0108) | 0424-2335155 | C.I.: 29.571.966', 'btn-art-pm')" id="btn-art-pm" class="text-[10px] font-bold bg-amarillo hover:bg-amber-200 text-marino px-2 py-0.5 rounded border border-amber-300 transition">
                Copiar
              </button>
            </div>
            <ul class="space-y-0.5 text-slate-700">
              <li><strong>Banco:</strong> BBVA Provincial (0108)</li>
              <li><strong>Teléfono:</strong> 0424-2335155</li>
              <li><strong>C.I.:</strong> 29.571.966</li>
            </ul>
          </div>

          <!-- BINANCE ID -->
          <div class="bg-amarillo/35 border border-amber-300 rounded p-3">
            <div class="flex items-center justify-between mb-1.5">
              <span class="font-extrabold uppercase tracking-wider text-marino text-[11px]">🟡 Binance Pay / USDT</span>
              <button type="button" onclick="copiarDatoAporte('184206982', 'btn-art-bin')" id="btn-art-bin" class="text-[10px] font-bold bg-marino hover:bg-slate-800 text-amarillo px-2 py-0.5 rounded transition">
                Copiar ID
              </button>
            </div>
            <ul class="space-y-0.5 text-slate-800">
              <li><strong>Binance ID:</strong> 184206982</li>
              <li><strong>Moneda sugerida:</strong> USDT</li>
            </ul>
          </div>
        </div>
      </details>
    </section>

    <!-- ESPACIO DE PAUTA DIRECTA (ANUNCIA TU MARCA AQUÍ) -->
    <aside aria-label="Publicidad" class="my-10 p-5 border border-dashed border-slate-300 bg-slate-50/80 hover:border-rey transition rounded text-center flex flex-col items-center justify-center">
      <span class="text-[9px] uppercase tracking-[0.22em] text-slate-400 font-bold mb-1">Publicidad · Espacio Patrocinado</span>
      ${bloquePublicitarioHtml}
    </aside>

    <!-- PIE DE ARTÍCULO -->
    <div class="mt-8 pt-6 border-t-2 border-marino flex flex-wrap items-center justify-between gap-4">
      <a href="/" class="text-sm font-bold text-rey hover:underline">← Volver a la portada de El Metropolitano</a>
      <a href="/?sec=${encodeURIComponent(art.seccion || "")}" class="text-sm font-bold text-marino hover:text-rey">Más en ${seccionEsc} →</a>
    </div>
  </main>

  <!-- FOOTER -->
  <footer class="bg-marino text-white mt-16 border-t-4 border-rey">
    <div class="max-w-7xl mx-auto px-4 py-10 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-300">
      <div>
        <span class="font-serif font-black text-xl text-white">EL METROPOLITANO</span>
        <span class="block text-slate-400 mt-1">© 2026 El Metropolitano · Periodismo en Profundidad</span>
      </div>
      <div class="flex flex-wrap gap-4 font-semibold">
        <a href="/?sec=Venezuela" class="hover:text-amber-200">Venezuela</a>
        <a href="/?sec=Internacional" class="hover:text-amber-200">Internacional</a>
        <a href="/?sec=Deportes" class="hover:text-amber-200">Deportes</a>
        <a href="/?sec=Cultura" class="hover:text-amber-200">Cultura</a>
        <a href="/?sec=Opinión" class="hover:text-amber-200">Opinión</a>
        <a href="/mediakit.html" class="text-amber-200 hover:underline">Media Kit y Tarifas</a>
      </div>
    </div>
  </footer>

  <script>
    (function actualizarFechaCabecera() {
      const el = document.getElementById("fecha-actual");
      if (!el) return;
      const ahora = new Date();
      const diaSemana = ahora.toLocaleDateString("es-ES", { weekday: "long" });
      const diaCap = diaSemana.charAt(0).toUpperCase() + diaSemana.slice(1).toLowerCase();
      const mesMin = ahora.toLocaleDateString("es-ES", { month: "long" }).toLowerCase();
      el.textContent = diaCap + ", " + ahora.getDate() + " de " + mesMin + " de " + ahora.getFullYear();
    })();

    (function registrarVistaArticulo() {
      const articuloId = ${JSON.stringify(art.id)};
      if (!articuloId || navigator.webdriver) return;
      fetch("${SUPABASE_URL}/rest/v1/rpc/incrementar_vistas_articulo", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "apikey": "${SUPABASE_ANON_KEY}",
          "Authorization": "Bearer ${SUPABASE_ANON_KEY}"
        },
        body: JSON.stringify({ p_articulo_id: articuloId }),
        keepalive: true
      }).catch(() => {});
    })();

    function copiarEnlace() {
      navigator.clipboard.writeText(window.location.href).then(() => {
        const btn = document.getElementById("btn-copiar");
        btn.textContent = "✅ ¡Enlace copiado!";
        setTimeout(() => { btn.textContent = "🔗 Copiar enlace"; }, 2500);
      });
    }

    function copiarDatoAporte(texto, idBtn) {
      const btn = document.getElementById(idBtn);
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
  </script>
</body>
</html>`;

    res.setHeader("Content-Type", "text/html; charset=utf-8");
    res.setHeader("Cache-Control", "s-maxage=60, stale-while-revalidate=300");
    return res.status(200).send(html);
  } catch (err) {
    return res.status(500).send("Error interno cargando el artículo: " + err.message);
  }
}
