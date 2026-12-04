const SUPABASE_URL = "https://ozebjrugyqamizxkhxzy.supabase.co";
const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4";

function escaparHtml(str) {
  return (str || "")
    .toString()
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatearInline(texto) {
  let seguro = escaparHtml(texto);
  seguro = seguro.replace(/&lt;u&gt;([\s\S]*?)&lt;\/u&gt;/gi, '<u class="decoration-rey decoration-2 underline-offset-4">$1</u>');
  seguro = seguro.replace(/\*\*(.+?)\*\*/g, '<strong class="font-bold text-marino">$1</strong>');
  seguro = seguro.replace(/\*(.+?)\*/g, '<em class="italic">$1</em>');
  seguro = seguro.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="text-rey font-semibold underline decoration-rey/60 hover:text-marino transition">$1</a>');
  return seguro;
}

function renderizarCuerpo(cuerpoRaw, bajada) {
  const parrafos = cuerpoRaw
    ? cuerpoRaw.split("\n").filter(p => p.trim() !== "")
    : [bajada || ""];

  return parrafos.map(p => {
    const linea = p.trim();
    const matchImg = linea.match(/^!\[(.*?)\]\((https?:\/\/[^\s)]+)\)$/);
    if (matchImg) {
      const pie = matchImg[1] ? formatearInline(matchImg[1]) : "";
      const url = escaparHtml(matchImg[2]);
      return `
        <figure class="my-6 bg-slate-50 border border-slate-200 p-2.5 rounded">
          <img src="${url}" alt="${escaparHtml(matchImg[1] || 'Imagen del artículo')}" class="w-full max-h-[500px] object-cover mx-auto" />
          ${pie ? `<figcaption class="font-sans text-xs text-slate-500 mt-2 px-1 leading-snug">${pie}</figcaption>` : ""}
        </figure>`;
    }
    if (linea.startsWith("## ")) {
      const contenido = formatearInline(linea.replace(/^##\s+/, ""));
      return `<h2 class="font-serif font-black text-xl sm:text-2xl text-marino pt-4 pb-1 border-b border-slate-200 leading-snug">${contenido}</h2>`;
    }
    if (linea.startsWith("> ")) {
      const contenido = formatearInline(linea.replace(/^>\s+/, ""));
      return `<blockquote class="border-l-4 border-rey bg-slate-50 px-5 py-4 my-4 font-serif italic text-lg sm:text-xl text-marino leading-relaxed">“${contenido}”</blockquote>`;
    }
    return `<p>${formatearInline(linea)}</p>`;
  }).join("");
}

function renderizarVideo(videoUrl) {
  if (!videoUrl) return "";
  const ytMatch = videoUrl.match(/(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/);
  if (ytMatch) {
    return `<div class="aspect-video w-full mb-8"><iframe class="w-full h-full" src="https://www.youtube.com/embed/${ytMatch[1]}" frameborder="0" allowfullscreen></iframe></div>`;
  }
  return `<div class="w-full mb-8"><video controls class="w-full max-h-96 bg-black"><source src="${escaparHtml(videoUrl)}"></video></div>`;
}

export default async function handler(req, res) {
  const id = req.query.id;
  if (!id || !/^\d+$/.test(id)) {
    res.redirect(302, "/");
    return;
  }

  try {
    const response = await fetch(
      `${SUPABASE_URL}/rest/v1/articulos?id=eq.${id}&publicado=eq.true&select=*`,
      {
        headers: {
          apikey: SUPABASE_ANON_KEY,
          Authorization: `Bearer ${SUPABASE_ANON_KEY}`
        }
      }
    );

    const data = await response.json();
    const art = data && data[0];

    if (!art) {
      res.status(404).setHeader("Content-Type", "text/html; charset=utf-8");
      res.send(`<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><title>Artículo no encontrado · El Metropolitano</title></head><body style="font-family:sans-serif;text-align:center;padding:4rem;"><h1>Publicación no encontrada</h1><p><a href="/">Volver a la portada de El Metropolitano</a></p></body></html>`);
      return;
    }

    const urlCanonica = `https://elmetro-news-9rkg.vercel.app/articulo/${art.id}`;
    const tituloEsc = escaparHtml(art.titulo);
    const bajadaEsc = escaparHtml(art.bajada || "");
    const seccionEsc = escaparHtml(art.seccion || "Actualidad");
    const autorEsc = escaparHtml(art.autor || "Redacción El Metropolitano");
    const fuenteEsc = escaparHtml(art.fuente || "El Metropolitano");
    const imagenOg = art.imagen_url ? escaparHtml(art.imagen_url) : "";
    const fechaFormateada = new Date(art.created_at).toLocaleDateString("es-ES", {
      day: "numeric",
      month: "long",
      year: "numeric"
    });

    const jsonLd = JSON.stringify({
      "@context": "https://schema.org",
      "@type": "NewsArticle",
      headline: art.titulo,
      description: art.bajada,
      image: art.imagen_url ? [art.imagen_url] : [],
      datePublished: art.created_at,
      author: [{ "@type": "Person", name: art.autor || "Redacción El Metropolitano" }],
      publisher: {
        "@type": "Organization",
        name: "El Metropolitano"
      },
      mainEntityOfPage: urlCanonica
    });

    const html = `<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${tituloEsc} — El Metropolitano</title>
  <meta name="description" content="${bajadaEsc}" />
  <link rel="canonical" href="${urlCanonica}" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="El Metropolitano" />
  <meta property="og:title" content="${tituloEsc}" />
  <meta property="og:description" content="${bajadaEsc}" />
  <meta property="og:url" content="${urlCanonica}" />
  ${imagenOg ? `<meta property="og:image" content="${imagenOg}" />` : ""}

  <meta name="twitter:card" content="${imagenOg ? "summary_large_image" : "summary"}" />
  <meta name="twitter:title" content="${tituloEsc}" />
  <meta name="twitter:description" content="${bajadaEsc}" />
  ${imagenOg ? `<meta name="twitter:image" content="${imagenOg}" />` : ""}

  <script type="application/ld+json">${jsonLd}</script>

  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Merriweather:ital,wght@0,400;0,700;0,900;1,400;1,700&display=swap" rel="stylesheet">
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: { rey: '#1D4ED8', marino: '#0F172A', amarillo: '#FEF9C3', tinta: '#111827' },
          fontFamily: { serif: ['Merriweather', 'Georgia', 'serif'], sans: ['Inter', 'system-ui', 'sans-serif'] }
        }
      }
    }
  </script>
</head>
<body class="font-sans bg-white text-tinta antialiased selection:bg-rey selection:text-white">

  <div class="bg-marino text-white text-xs py-2 px-4">
    <div class="max-w-5xl mx-auto flex justify-between items-center">
      <a href="/" class="font-bold tracking-wider uppercase hover:text-amber-200 transition">← Portada El Metropolitano</a>
      <span class="uppercase tracking-wider text-amber-200 font-semibold">${seccionEsc}</span>
    </div>
  </div>

  <header class="border-b-2 border-marino py-5 px-4 text-center">
    <a href="/" class="inline-block">
      <span class="font-serif font-black text-3xl sm:text-4xl tracking-tight text-tinta">EL METROPOLITANO</span>
      <span class="block text-[10px] uppercase tracking-[0.25em] text-rey font-bold mt-1">Periodismo en Profundidad</span>
    </a>
  </header>

  <main class="max-w-3xl mx-auto px-4 py-8 sm:py-12">
    <article>
      <div class="text-xs font-extrabold uppercase tracking-widest text-rey mb-2">
        ${seccionEsc} ${art.antetitulo ? "· " + escaparHtml(art.antetitulo) : ""}
      </div>
      <h1 class="font-serif font-black text-3xl sm:text-5xl text-tinta leading-tight">
        ${tituloEsc}
      </h1>
      <p class="font-serif italic text-slate-600 text-lg sm:text-xl mt-4 leading-relaxed">
        ${bajadaEsc}
      </p>

      <div class="flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500 my-6 py-3.5 border-y border-slate-200">
        <div>
          <span>Por <strong class="text-marino">${autorEsc}</strong></span>
          <span class="mx-2">•</span>
          <span>${fechaFormateada}</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="bg-slate-100 px-2.5 py-1 rounded text-slate-600">${fuenteEsc}</span>
          <button onclick="copiarEnlace()" id="btn-copiar" class="bg-rey hover:bg-marino text-white font-bold px-3 py-1 rounded transition cursor-pointer">
            🔗 Compartir enlace
          </button>
        </div>
      </div>

      ${art.audio_url ? `
        <div class="w-full mb-8 bg-slate-50 border border-slate-200 p-4 rounded">
          <span class="text-[11px] font-bold uppercase tracking-wider text-rey block mb-2">🎧 Escuchar Episodio</span>
          <audio controls class="w-full"><source src="${escaparHtml(art.audio_url)}"></audio>
        </div>` : ""}

      ${imagenOg ? `<img src="${imagenOg}" alt="${tituloEsc}" class="w-full max-h-[520px] object-cover mb-8" />` : ""}

      ${renderizarVideo(art.video_url)}

      <div class="font-serif text-base sm:text-lg text-tinta leading-relaxed space-y-5">
        ${renderizarCuerpo(art.cuerpo, art.bajada)}
      </div>

      <div class="mt-12 pt-6 border-t-2 border-marino flex flex-wrap justify-between items-center gap-4">
        <a href="/" class="text-xs font-bold uppercase tracking-wider text-rey hover:underline">← Volver a todas las noticias</a>
        <a href="https://wa.me/?text=${encodeURIComponent(art.titulo + " — " + urlCanonica)}" target="_blank" rel="noopener noreferrer" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-4 py-2 rounded transition">
          Compartir en WhatsApp
        </a>
      </div>
    </article>
  </main>

  <footer class="bg-marino text-white mt-12 border-t-4 border-rey py-8 px-4 text-center text-xs text-slate-400">
    <p class="font-serif font-bold text-white text-lg mb-1">EL METROPOLITANO</p>
    <p>© 2026 El Metropolitano · Periodismo, Análisis y Actualidad</p>
  </footer>

  <script>
    function copiarEnlace() {
      navigator.clipboard.writeText(window.location.href).then(() => {
        const btn = document.getElementById("btn-copiar");
        btn.textContent = "✅ ¡Enlace copiado!";
        setTimeout(() => { btn.textContent = "🔗 Compartir enlace"; }, 2500);
      });
    }
  </script>
</body>
</html>`;

    res.setHeader("Content-Type", "text/html; charset=utf-8");
    res.setHeader("Cache-Control", "s-maxage=60, stale-while-revalidate=300");
    res.status(200).send(html);
  } catch (err) {
    res.status(500).send("Error cargando el artículo.");
  }
}
