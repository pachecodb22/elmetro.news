const SUPABASE_URL = "https://ozebjrugyqamizxkhxzy.supabase.co";
const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4";
const SITE_URL = "https://metropolitanove.com";

const SECCIONES = [
  "Venezuela",
  "Internacional",
  "Deportes",
  "Cultura",
  "Opinión",
  "Especiales",
  "Podcast",
];

function escapeXml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function toIsoSeguro(valor) {
  if (!valor) return null;
  const d = new Date(valor);
  return Number.isNaN(d.getTime()) ? null : d.toISOString();
}

export default async function handler(req, res) {
  try {
    const response = await fetch(
      `${SUPABASE_URL}/rest/v1/articulos?publicado=eq.true&select=id,created_at,updated_at&order=created_at.desc&limit=1000`,
      {
        headers: {
          apikey: SUPABASE_ANON_KEY,
          Authorization: `Bearer ${SUPABASE_ANON_KEY}`,
        },
      }
    );
    const articulos = response.ok ? await response.json() : [];

    const urlsEstaticas = [
      `  <url><loc>${SITE_URL}/</loc><changefreq>hourly</changefreq><priority>1.0</priority></url>`,
      `  <url><loc>${SITE_URL}/mediakit.html</loc><changefreq>monthly</changefreq><priority>0.4</priority></url>`,
      ...SECCIONES.map(
        (sec) =>
          `  <url><loc>${SITE_URL}/?sec=${encodeURIComponent(sec)}</loc><changefreq>hourly</changefreq><priority>0.7</priority></url>`
      ),
    ];

    const urlsArticulos = Array.isArray(articulos)
      ? articulos.map((art) => {
          const fechaIso = toIsoSeguro(art.updated_at || art.created_at);
          const lastmodTag = fechaIso ? `<lastmod>${escapeXml(fechaIso)}</lastmod>` : "";
          return `  <url><loc>${SITE_URL}/articulo/${escapeXml(art.id)}</loc>${lastmodTag}<changefreq>daily</changefreq><priority>0.8</priority></url>`;
        })
      : [];

    const xml = [
      `<?xml version="1.0" encoding="UTF-8"?>`,
      `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">`,
      ...urlsEstaticas,
      ...urlsArticulos,
      `</urlset>`,
    ].join("\n");

    res.setHeader("Content-Type", "application/xml; charset=utf-8");
    res.setHeader("Cache-Control", "s-maxage=900, stale-while-revalidate=3600");
    return res.status(200).send(xml);
  } catch (err) {
    return res.status(500).send("Error generando sitemap: " + err.message);
  }
}
