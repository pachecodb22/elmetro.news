const SUPABASE_URL = "https://ozebjrugyqamizxkhxzy.supabase.co";
const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4";
const SITE_URL = "https://elmetro-news-9rkg.vercel.app";

export default async function handler(req, res) {
  try {
    const response = await fetch(
      `${SUPABASE_URL}/rest/v1/articulos?publicado=eq.true&select=id,created_at&order=created_at.desc`,
      {
        headers: {
          apikey: SUPABASE_ANON_KEY,
          Authorization: `Bearer ${SUPABASE_ANON_KEY}`
        }
      }
    );
    const articulos = (await response.json()) || [];

    const urlsArticulos = articulos.map(art => {
      const fecha = new Date(art.created_at).toISOString();
      return `
  <url>
    <loc>${SITE_URL}/articulo/${art.id}</loc>
    <lastmod>${fecha}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>`;
    }).join("");

    const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>${SITE_URL}/</loc>
    <changefreq>hourly</changefreq>
    <priority>1.0</priority>
  </url>${urlsArticulos}
</urlset>`;

    res.setHeader("Content-Type", "application/xml; charset=utf-8");
    res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
    res.status(200).send(xml);
  } catch (err) {
    res.status(500).send("Error generando sitemap");
  }
}
