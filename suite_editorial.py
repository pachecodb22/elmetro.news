import os
import re
import uuid
import json
import urllib.parse
from datetime import datetime, timezone
import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client, Client

st.set_page_config(
    page_title="El Metropolitano — Escritorio Editorial",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# ESTILOS GLOBALES ESTILO WORDPRESS
# ==============================================================================
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 3.4rem;
        padding-bottom: 2.5rem;
        max-width: 1380px;
    }
    .wp-topbar {
        background: #0F172A;
        color: #FFFFFF;
        width: 100%;
        box-sizing: border-box;
        padding: 12px 18px;
        border-radius: 6px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-top: 0.25rem;
        margin-bottom: 1rem;
        border-left: 5px solid #1D4ED8;
    }
    .wp-badge-pub {
        background: #DCFCE7;
        color: #166534;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
    }
    .wp-badge-borr {
        background: #FEF9C3;
        color: #854D0E;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
    }
    .btn-x-share {
        display: inline-block;
        width: 100%;
        text-align: center;
        background: #0F172A;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 13px;
        padding: 9px 14px;
        border-radius: 6px;
        border: 1px solid #334155;
        transition: background 0.15s;
    }
    .btn-x-share:hover {
        background: #1E293B;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# CONFIGURACIÓN DE SUPABASE Y PORTAL
# ==============================================================================
SUPABASE_URL = st.secrets.get(
    "SUPABASE_URL",
    os.getenv("SUPABASE_URL", "https://ozebjrugyqamizxkhxzy.supabase.co"),
)
SUPABASE_KEY = st.secrets.get(
    "SUPABASE_KEY",
    os.getenv("SUPABASE_KEY", "PEGA_AQUI_TU_SUPABASE_KEY"),
)
BUCKET_MULTIMEDIA = "multimedia"
PORTAL_BASE_URL = "https://elmetro-news-9rkg.vercel.app"

AUTORES_PREDETERMINADOS = [
    "Redacción El Metropolitano",
    "Daeni Pacheco",
]

SECCIONES_DISPONIBLES = [
    "Venezuela",
    "Internacional",
    "Deportes",
    "Cultura",
    "Opinión",
    "Especiales",
    "Podcast",
]

TIPOS_ARTICULO = [
    "principal",
    "secundaria",
    "diarismo",
    "opinion",
    "especial",
]

ETIQUETAS_TIPO = {
    "principal": "Portada · Noticia Principal",
    "secundaria": "Portada · Secundaria",
    "diarismo": "Diarismo · Al Minuto",
    "opinion": "Columna de Opinión",
    "especial": "Especial / Entrevista",
}

MARCADOR_FOTO_RE = re.compile(r"\[\[FOTO_METRO\|(.*?)\|(.*?)\]\]")
FOTO_MD_RE = re.compile(r"!\[(.*?)\]\((https?://[^\s)]+)\)")


@st.cache_resource
def obtener_cliente_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ==============================================================================
# UTILIDADES DE DIFUSIÓN EN REDES SOCIALES (X E INSTAGRAM)
# ==============================================================================
def construir_url_articulo(articulo_id) -> str:
    return f"{PORTAL_BASE_URL}/articulo/{articulo_id}"


def construir_enlace_intent_x(art: dict) -> str:
    antetitulo = (art.get("antetitulo") or "").strip()
    titulo = (art.get("titulo") or "").strip()
    seccion = (art.get("seccion") or "").strip()
    url_nota = construir_url_articulo(art.get("id", ""))

    encabezado = f"🔴 {antetitulo.upper()} | {titulo}" if antetitulo else f"📰 {titulo}"
    tag_sec = f"#{re.sub(r'[^A-Za-z0-9ÁÉÍÓÚáéíóúÑñ]', '', seccion)}" if seccion else ""
    texto_tuit = f"{encabezado}\n\nLee la nota completa aquí 👇\n{url_nota}\n\n#ElMetropolitano {tag_sec}".strip()

    params = urllib.parse.urlencode({"text": texto_tuit})
    return f"https://x.com/intent/tweet?{params}"


def construir_caption_instagram(art: dict) -> str:
    antetitulo = (art.get("antetitulo") or "").strip()
    titulo = (art.get("titulo") or "").strip()
    bajada = (art.get("bajada") or "").strip()
    seccion = (art.get("seccion") or "").strip()
    autor = (art.get("autor") or "Redacción El Metropolitano").strip()

    lineas = []
    if antetitulo:
        lineas.append(f"🔴 {antetitulo.upper()}")
    lineas.append(titulo)
    if bajada:
        lineas.append("")
        lineas.append(bajada)
    lineas.append("")
    lineas.append(f"✍️ Por {autor}")
    lineas.append("🔗 Lee la noticia completa en el enlace de nuestra biografía.")
    tag_sec = f"#{re.sub(r'[^A-Za-z0-9ÁÉÍÓÚáéíóúÑñ]', '', seccion)}" if seccion else ""
    lineas.append("")
    lineas.append(f"#ElMetropolitano #Noticias #Venezuela {tag_sec}".strip())
    return "\n".join(lineas)


def render_panel_difusion_redes(art: dict, titulo_caja: str = "📲 Difusión rápida en redes"):
    if not art or not art.get("id"):
        return

    url_x = construir_enlace_intent_x(art)
    caption_ig = construir_caption_instagram(art)
    img_url = (art.get("imagen_url") or "").strip()

    with st.container(border=True):
        st.markdown(f"#### {titulo_caja}")
        st.caption(f"Enlace directo: `{construir_url_articulo(art['id'])}`")

        st.markdown(
            f'<a class="btn-x-share" href="{url_x}" target="_blank" rel="noopener noreferrer">'
            f"𝕏 Publicar en Twitter / X ahora ↗"
            f"</a>",
            unsafe_allow_html=True,
        )

        with st.expander("📸 Copy listo para Instagram", expanded=False):
            st.caption("Usa el ícono de copiar en la esquina superior derecha del recuadro:")
            st.code(caption_ig, language="text")
            if img_url:
                st.markdown(f"[Abrir imagen destacada para descargar ↗]({img_url})")


# ==============================================================================
# STORAGE Y BASE DE DATOS (SUPABASE)
# ==============================================================================
def subir_a_storage(archivo) -> str:
    if archivo is None:
        return ""
    try:
        supabase = obtener_cliente_supabase()
        nombre_original = archivo.name or "archivo"
        extension = os.path.splitext(nombre_original)[1].lower()
        if not extension:
            mime = (archivo.type or "").lower()
            if "jpeg" in mime or "jpg" in mime:
                extension = ".jpg"
            elif "png" in mime:
                extension = ".png"
            elif "webp" in mime:
                extension = ".webp"
            elif "mpeg" in mime or "mp3" in mime:
                extension = ".mp3"
            else:
                extension = ".bin"

        ruta_storage = (
            f"el-metropolitano/{datetime.now(timezone.utc).strftime('%Y/%m')}/"
            f"{uuid.uuid4().hex}{extension}"
        )
        contenido = archivo.getvalue()
        opciones = {"content-type": archivo.type or "application/octet-stream"}

        supabase.storage.from_(BUCKET_MULTIMEDIA).upload(
            path=ruta_storage,
            file=contenido,
            file_options=opciones,
        )
        url_publica = supabase.storage.from_(BUCKET_MULTIMEDIA).get_public_url(ruta_storage)
        if isinstance(url_publica, dict):
            return (url_publica.get("publicUrl") or url_publica.get("public_url") or "").strip()
        return str(url_publica or "").strip()
    except Exception as exc:
        st.error(f"Error al subir archivo a Supabase Storage: {exc}")
        return ""


def cargar_articulos() -> list[dict]:
    try:
        supabase = obtener_cliente_supabase()
        respuesta = (
            supabase.table("articulos")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        datos = respuesta.data or []
        st.session_state["articulos_cache"] = datos
        return datos
    except Exception as exc:
        st.error(f"Error al consultar artículos en Supabase: {exc}")
        return st.session_state.get("articulos_cache", [])


def guardar_articulo(payload: dict) -> dict | None:
    try:
        supabase = obtener_cliente_supabase()
        res = supabase.table("articulos").insert(payload).execute()
        if res.data and len(res.data) > 0:
            return res.data[0]
        return payload
    except Exception as exc:
        st.error(f"Error al guardar la entrada en Supabase: {exc}")
        return None


def actualizar_articulo(articulo_id, payload: dict) -> dict | None:
    try:
        supabase = obtener_cliente_supabase()
        res = supabase.table("articulos").update(payload).eq("id", articulo_id).execute()
        if res.data and len(res.data) > 0:
            return res.data[0]
        combinado = dict(payload)
        combinado["id"] = articulo_id
        return combinado
    except Exception as exc:
        st.error(f"Error al actualizar la entrada en Supabase: {exc}")
        return None


def eliminar_articulo(articulo_id) -> bool:
    try:
        supabase = obtener_cliente_supabase()
        supabase.table("articulos").delete().eq("id", articulo_id).execute()
        return True
    except Exception as exc:
        st.error(f"Error al eliminar la entrada en Supabase: {exc}")
        return False


# ==============================================================================
# GESTIÓN DE AUTORES
# ==============================================================================
def obtener_lista_autores(articulos: list[dict] | None = None) -> list[str]:
    autores = []
    for candidato in st.session_state.get("autores_personalizados", []) + AUTORES_PREDETERMINADOS:
        limpio = (candidato or "").strip()
        if limpio and limpio not in autores:
            autores.append(limpio)
    if articulos:
        for art in articulos:
            autor_art = (art.get("autor") or "").strip()
            if autor_art and autor_art not in autores:
                autores.append(autor_art)
    return autores


def selector_autor_wordpress(autor_actual: str = "", scope: str = "nuevo") -> str:
    lista = obtener_lista_autores(st.session_state.get("articulos_cache", []))
    opcion_nuevo = "➕ Agregar nuevo autor..."
    opciones = lista + [opcion_nuevo]

    autor_limpio = (autor_actual or "").strip()
    key_select = f"wp_autor_sel_{scope}"
    key_nuevo = f"wp_autor_new_{scope}"
    key_init = f"wp_autor_init_{scope}"

    if st.session_state.get(key_init) != autor_limpio:
        st.session_state[key_init] = autor_limpio
        if autor_limpio and autor_limpio in lista:
            st.session_state[key_select] = autor_limpio
            st.session_state[key_nuevo] = ""
        elif autor_limpio:
            st.session_state[key_select] = opcion_nuevo
            st.session_state[key_nuevo] = autor_limpio
        else:
            st.session_state[key_select] = opciones[0]
            st.session_state[key_nuevo] = ""

    seleccion = st.selectbox("Autor de la entrada", options=opciones, key=key_select)

    if seleccion == opcion_nuevo:
        nombre_nuevo = st.text_input(
            "Nombre del nuevo autor",
            placeholder="Ej. María Isabel Barrios",
            key=key_nuevo,
        ).strip()
        if nombre_nuevo:
            personalizados = st.session_state.setdefault("autores_personalizados", [])
            if nombre_nuevo not in personalizados:
                personalizados.append(nombre_nuevo)
            return nombre_nuevo
        return ""

    return seleccion


# ==============================================================================
# CONVERSIÓN DE FORMATO Y EDITOR VISUAL ESTILO WORDPRESS
# ==============================================================================
def _reemplazar_figure_a_markdown(match: re.Match) -> str:
    bloque = match.group(0)
    m_url = re.search(r'data-foto-url="([^"]+)"', bloque, flags=re.I)
    if not m_url:
        m_src = re.search(r'<img[^>]+src="([^"]+)"', bloque, flags=re.I)
        url = m_src.group(1).strip() if m_src else ""
    else:
        url = m_url.group(1).strip()

    m_pie = re.search(r'data-foto-pie="([^"]*)"', bloque, flags=re.I)
    if m_pie:
        pie = m_pie.group(1).strip()
    else:
        m_cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", bloque, flags=re.S | re.I)
        pie = re.sub(r"<[^>]+>", "", m_cap.group(1)).strip() if m_cap else ""

    if not url:
        return ""
    return f"\n\n![{pie}]({url})\n\n"


def _html_a_formato_metro(html_raw: str) -> str:
    """Convierte el HTML visual del editor al formato limpio ![pie](url) de El Metropolitano."""
    if not html_raw:
        return ""
    txt = html_raw

    txt = re.sub(r"<figure\b[^>]*>.*?</figure>", _reemplazar_figure_a_markdown, txt, flags=re.S | re.I)
    txt = re.sub(r'<a[^>]*href="(.*?)"[^>]*>(.*?)</a>', r"[\2](\1)", txt, flags=re.S | re.I)
    txt = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", txt, flags=re.S | re.I)
    txt = re.sub(r"<b[^>]*>(.*?)</b>", r"**\1**", txt, flags=re.S | re.I)
    txt = re.sub(r"<em[^>]*>(.*?)</em>", r"*\1*", txt, flags=re.S | re.I)
    txt = re.sub(r"<i[^>]*>(.*?)</i>", r"*\1*", txt, flags=re.S | re.I)
    txt = re.sub(r"<u[^>]*>(.*?)</u>", r"<u>\1</u>", txt, flags=re.S | re.I)
    txt = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n\n## \1\n\n", txt, flags=re.S | re.I)
    txt = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", r"\n\n> \1\n\n", txt, flags=re.S | re.I)

    txt = re.sub(r"<br\s*/?>\s*<br\s*/?>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"<br\s*/?>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"</p>\s*<p[^>]*>", "\n\n", txt, flags=re.S | re.I)
    txt = re.sub(r"</div>\s*<div[^>]*>", "\n\n", txt, flags=re.S | re.I)
    txt = re.sub(r"<p[^>]*>", "", txt, flags=re.I)
    txt = re.sub(r"</p>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"<div[^>]*>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"</div>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"&nbsp;", " ", txt, flags=re.I)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def _formato_metro_a_html(texto_metro: str) -> str:
    """Convierte el texto de Supabase a HTML visual editable."""
    if not texto_metro or not texto_metro.strip():
        return "<p><br></p>"
    bloques = [b.strip() for b in re.split(r"\n{2,}", texto_metro) if b.strip()]
    partes_html = []

    for b in bloques:
        m_md = FOTO_MD_RE.fullmatch(b)
        m_int = MARCADOR_FOTO_RE.fullmatch(b)
        if m_md or m_int:
            if m_md:
                pie, url = m_md.groups()
            else:
                url, pie = m_int.groups()
            pie_esc = pie.replace('"', "&quot;")
            url_esc = url.replace('"', "&quot;")
            partes_html.append(
                f'<figure contenteditable="false" data-foto-url="{url_esc}" data-foto-pie="{pie_esc}" '
                f'style="margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;">'
                f'<img src="{url_esc}" style="max-width:100%;border-radius:4px;display:block;" />'
                f'<figcaption style="font-size:12px;color:#475569;margin-top:6px;font-style:italic;">{pie}</figcaption>'
                f"</figure><p><br></p>"
            )
        elif b.startswith("## "):
            partes_html.append(f"<h2>{b[3:].strip()}</h2>")
        elif b.startswith("> "):
            partes_html.append(f"<blockquote>{b[2:].strip()}</blockquote>")
        else:
            linea = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", b)
            linea = re.sub(r"\*(.+?)\*", r"<em>\1</em>", linea)
            linea = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2">\1</a>', linea)
            partes_html.append(f"<p>{linea}</p>")

    if not partes_html:
        return "<p><br></p>"
    if not partes_html[-1].endswith("</p>"):
        partes_html.append("<p><br></p>")
    return "".join(partes_html)


def preparar_cuerpo_para_supabase(texto_cuerpo: str) -> str:
    return MARCADOR_FOTO_RE.sub(r"![\2](\1)", texto_cuerpo or "")


def render_lienzo_editor_wordpress(key_cuerpo: str, scope: str, altura: int = 510):
    """Lienzo visual estilo WordPress con sincronización continua y respaldo de texto plano."""
    key_puente = f"wp_puente_html_{scope}"
    key_version = f"wp_version_editor_{scope}"

    st.session_state.setdefault(key_cuerpo, "")
    st.session_state.setdefault(key_version, 0)

    def _limpiar_editor_callback():
        st.session_state[key_cuerpo] = ""
        st.session_state[key_puente] = ""
        st.session_state[key_version] = st.session_state.get(key_version, 0) + 1

    # Campo sincronizador (dentro del viewport en tamaño 1px para que el navegador nunca suspenda sus eventos)
    st.markdown(
        f"""
        <style>
        div[data-testid="stTextInput"]:has(input[aria-label="{key_puente}"]) {{
            position: fixed !important;
            bottom: 0px !important;
            right: 0px !important;
            width: 2px !important;
            height: 2px !important;
            opacity: 0.01 !important;
            pointer-events: none !important;
            overflow: hidden !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    html_recibido = st.text_input(
        key_puente,
        key=key_puente,
        label_visibility="collapsed",
    )

    if html_recibido and html_recibido.strip():
        convertido = _html_a_formato_metro(html_recibido)
        if convertido:
            st.session_state[key_cuerpo] = convertido

    ver = st.session_state[key_version]
    texto_seguro = st.session_state.get(key_cuerpo) or ""
    html_vivo = (_formato_metro_a_html(texto_seguro) if texto_seguro else "<p><br></p>").replace("</script>", "<\\/script>")
    alto_cuerpo = altura - 66

    supabase_url_js = json.dumps(SUPABASE_URL.rstrip("/"))
    supabase_key_js = json.dumps(SUPABASE_KEY)
    bucket_js = json.dumps(BUCKET_MULTIMEDIA)

    c_lbl, c_clr = st.columns([4, 1])
    with c_lbl:
        st.markdown("**Cuerpo de la noticia**")
    with c_clr:
        st.button(
            "🗑️ Limpiar cuerpo",
            key=f"wp_clear_{scope}",
            on_click=_limpiar_editor_callback,
            use_container_width=True,
        )

    componente_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        * {{
          box-sizing: border-box;
        }}
        html, body {{
          margin: 0;
          padding: 0;
          background: transparent;
          font-family: Inter, system-ui, -apple-system, sans-serif;
          overflow: visible;
        }}
        .wp-box {{
          border: 1px solid #CBD5E1;
          border-radius: 8px;
          background: #FFFFFF;
          display: flex;
          flex-direction: column;
          height: {altura - 4}px;
        }}
        .wp-toolbar {{
          position: relative;
          z-index: 20;
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 6px;
          padding: 9px 12px;
          background: #F1F5F9;
          border-bottom: 1px solid #CBD5E1;
          border-top-left-radius: 7px;
          border-top-right-radius: 7px;
          flex-shrink: 0;
        }}
        .wp-btn {{
          padding: 5px 10px;
          border: 1px solid #CBD5E1;
          background: #FFFFFF;
          color: #0F172A;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12.5px;
          line-height: 1.2;
          transition: background 0.15s, border-color 0.15s, color 0.15s;
        }}
        .wp-btn:hover {{
          background: #E2E8F0;
          border-color: #94A3B8;
        }}
        .wp-btn.is-active {{
          background: #1D4ED8;
          color: #FFFFFF;
          border-color: #1D4ED8;
        }}
        .wp-btn-clear-fmt {{
          padding: 5px 9px;
          border: 1px solid #CBD5E1;
          background: #F8FAFC;
          color: #475569;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12px;
          line-height: 1.2;
        }}
        .wp-btn-clear-fmt:hover {{
          background: #FEE2E2;
          border-color: #FCA5A5;
          color: #991B1B;
        }}
        .wp-img-group {{
          display: inline-flex;
          align-items: center;
          gap: 5px;
        }}
        .wp-btn-img {{
          padding: 5px 11px;
          border: 1px solid #1D4ED8;
          background: #EFF6FF;
          color: #1D4ED8;
          font-weight: 700;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12.5px;
          line-height: 1.2;
        }}
        .wp-btn-img:hover {{
          background: #DBEAFE;
        }}
        .wp-help-btn {{
          width: 22px;
          height: 22px;
          border-radius: 999px;
          border: 1px solid #93C5FD;
          background: #FFFFFF;
          color: #1D4ED8;
          font-weight: 800;
          font-size: 12px;
          cursor: help;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          padding: 0;
          line-height: 1;
        }}
        .wp-help-btn:hover {{
          background: #1D4ED8;
          color: #FFFFFF;
          border-color: #1D4ED8;
        }}
        .wp-tooltip-floating {{
          display: none;
          position: fixed;
          width: 300px;
          max-width: calc(100vw - 24px);
          background: #0F172A;
          color: #F8FAFC;
          padding: 12px 14px;
          border-radius: 8px;
          font-size: 12.5px;
          line-height: 1.5;
          box-shadow: 0 12px 28px rgba(15, 23, 42, 0.3);
          border: 1px solid #334155;
          z-index: 9999;
          pointer-events: none;
        }}
        .wp-tooltip-floating strong {{
          color: #93C5FD;
          display: block;
          margin-bottom: 5px;
          font-size: 13px;
        }}
        .wp-tooltip-floating ol {{
          margin: 4px 0 0 16px;
          padding: 0;
        }}
        .wp-tooltip-floating li {{
          margin-bottom: 4px;
        }}
        .wp-sep {{
          width: 1px;
          height: 18px;
          background: #CBD5E1;
          margin: 0 2px;
        }}
        .wp-status {{
          font-size: 12px;
          color: #1D4ED8;
          font-weight: 600;
          margin-left: auto;
        }}
        .wp-content {{
          flex: 1;
          min-height: {alto_cuerpo}px;
          overflow-y: auto;
          padding: 18px 20px;
          background: #FFFFFF;
          color: #111827;
          line-height: 1.75;
          font-size: 15.5px;
          outline: none;
          font-family: Georgia, 'Merriweather', serif;
          cursor: text;
          border-bottom-left-radius: 7px;
          border-bottom-right-radius: 7px;
        }}
        .wp-content p {{
          min-height: 1.4em;
          margin: 0 0 0.85em 0;
        }}
        .wp-content h2 {{
          font-size: 1.35rem;
          font-weight: 800;
          color: #0F172A;
          margin: 1.1em 0 0.45em 0;
          font-family: Inter, system-ui, sans-serif;
        }}
        .wp-content blockquote {{
          border-left: 4px solid #1D4ED8;
          background: #F8FAFC;
          padding: 10px 14px;
          margin: 1em 0;
          font-style: italic;
          color: #1E293B;
        }}
        .wp-content a {{
          color: #1D4ED8;
          text-decoration: underline;
        }}
      </style>
    </head>
    <body>
      <div class="wp-box">
        <div class="wp-toolbar">
          <button type="button" id="btn-fmt-bold" class="wp-btn" style="font-weight:700;"
            onmousedown="event.preventDefault(); aplicarFormato('bold')">
            B · Negrita
          </button>
          <button type="button" id="btn-fmt-italic" class="wp-btn" style="font-style:italic;"
            onmousedown="event.preventDefault(); aplicarFormato('italic')">
            I · Cursiva
          </button>
          <button type="button" id="btn-fmt-underline" class="wp-btn" style="text-decoration:underline;"
            onmousedown="event.preventDefault(); aplicarFormato('underline')">
            U · Subrayar
          </button>
          <span class="wp-sep"></span>
          <button type="button" id="btn-fmt-h2" class="wp-btn" style="font-weight:600;"
            onmousedown="event.preventDefault(); aplicarFormato('h2')">
            H2 · Subtítulo
          </button>
          <button type="button" id="btn-fmt-quote" class="wp-btn"
            onmousedown="event.preventDefault(); aplicarFormato('quote')">
            “ ” Cita destacada
          </button>
          <button type="button" id="btn-fmt-link" class="wp-btn"
            onmousedown="event.preventDefault(); aplicarFormato('link')">
            🔗 Enlace
          </button>
          <button type="button" class="wp-btn-clear-fmt" title="Quitar todo el formato al texto seleccionado"
            onmousedown="event.preventDefault(); aplicarFormato('clear')">
            Tx · Quitar formato
          </button>
          <span class="wp-sep"></span>
          <div class="wp-img-group">
            <button type="button" class="wp-btn-img"
              onmousedown="event.preventDefault(); abrirSelectorImagen()">
              🖼️ Insertar imagen
            </button>
            <button type="button" id="wp-help-trigger" class="wp-help-btn"
              aria-label="Cómo insertar imágenes intercaladas">?</button>
          </div>
          <span id="wp-upload-status" class="wp-status"></span>
          <input type="file" id="wp-file-picker" accept="image/png,image/jpeg,image/webp" style="display:none;" />
        </div>
        <div id="wp-editor-{scope}-{ver}" class="wp-content" contenteditable="true"
             oninput="sincronizar()" onblur="sincronizar()">
          {html_vivo}
        </div>
      </div>

      <div id="wp-tooltip-box" class="wp-tooltip-floating" role="tooltip">
        <strong>¿Cómo intercalar una foto en el texto?</strong>
        <ol>
          <li>Haz clic en el párrafo exacto donde quieres colocar la imagen.</li>
          <li>Pulsa <b>🖼️ Insertar imagen</b> y elige el archivo (JPG, PNG o WebP).</li>
          <li>Escribe el pie de foto o crédito en la ventana emergente.</li>
        </ol>
        <div style="margin-top:6px;color:#CBD5E1;font-size:11.5px;">
          La imagen se insertará justo debajo de ese párrafo sin borrar tu redacción.
        </div>
      </div>

      <script>
        (function() {{
          const editor = document.getElementById("wp-editor-{scope}-{ver}");
          const filePicker = document.getElementById("wp-file-picker");
          const statusEl = document.getElementById("wp-upload-status");
          const helpTrigger = document.getElementById("wp-help-trigger");
          const tooltipBox = document.getElementById("wp-tooltip-box");
          const SUPABASE_URL = {supabase_url_js};
          const SUPABASE_KEY = {supabase_key_js};
          const BUCKET = {bucket_js};
          let rangoGuardado = null;
          let ultimoHtmlEnviado = "";

          function mostrarTooltip() {{
            tooltipBox.style.display = "block";
            const btnRect = helpTrigger.getBoundingClientRect();
            const tipRect = tooltipBox.getBoundingClientRect();
            const margen = 12;

            let top = btnRect.bottom + 8;
            let left = btnRect.left + (btnRect.width / 2) - (tipRect.width / 2);

            if (left < margen) {{
              left = margen;
            }} else if (left + tipRect.width > window.innerWidth - margen) {{
              left = window.innerWidth - tipRect.width - margen;
            }}

            tooltipBox.style.top = top + "px";
            tooltipBox.style.left = left + "px";
          }}

          function ocultarTooltip() {{
            tooltipBox.style.display = "none";
          }}

          helpTrigger.addEventListener("mouseenter", mostrarTooltip);
          helpTrigger.addEventListener("mouseleave", ocultarTooltip);
          helpTrigger.addEventListener("focus", mostrarTooltip);
          helpTrigger.addEventListener("blur", ocultarTooltip);

          function asegurarParrafoEditable() {{
            if (!editor.innerHTML || editor.innerHTML.trim() === "") {{
              editor.innerHTML = "<p><br></p>";
            }}
            const ultimo = editor.lastElementChild;
            if (!ultimo || ultimo.tagName === "FIGURE") {{
              const p = document.createElement("p");
              p.innerHTML = "<br>";
              editor.appendChild(p);
            }}
          }}

          function obtenerElementoAncestro(tagNames) {{
            const sel = window.getSelection();
            if (!sel || sel.rangeCount === 0) return null;
            let nodo = sel.getRangeAt(0).commonAncestorContainer;
            if (nodo.nodeType === Node.TEXT_NODE) nodo = nodo.parentNode;
            while (nodo && nodo !== editor) {{
              if (nodo.tagName && tagNames.includes(nodo.tagName.toUpperCase())) {{
                return nodo;
              }}
              nodo = nodo.parentNode;
            }}
            return null;
          }}

          function actualizarEstadoBotones() {{
            const bBold = document.getElementById("btn-fmt-bold");
            const bItalic = document.getElementById("btn-fmt-italic");
            const bUnder = document.getElementById("btn-fmt-underline");
            const bH2 = document.getElementById("btn-fmt-h2");
            const bQuote = document.getElementById("btn-fmt-quote");
            const bLink = document.getElementById("btn-fmt-link");

            try {{
              if (bBold) bBold.classList.toggle("is-active", document.queryCommandState("bold"));
              if (bItalic) bItalic.classList.toggle("is-active", document.queryCommandState("italic"));
              if (bUnder) bUnder.classList.toggle("is-active", document.queryCommandState("underline"));
            }} catch (e) {{}}

            if (bH2) bH2.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["H2"])));
            if (bQuote) bQuote.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["BLOCKQUOTE"])));
            if (bLink) bLink.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["A"])));
          }}

          function guardarRango() {{
            const sel = window.getSelection();
            if (sel && sel.rangeCount > 0) {{
              const range = sel.getRangeAt(0);
              if (editor.contains(range.commonAncestorContainer)) {{
                rangoGuardado = range.cloneRange();
              }}
            }}
            actualizarEstadoBotones();
          }}

          editor.addEventListener("mouseup", guardarRango);
          editor.addEventListener("keyup", function() {{ guardarRango(); sincronizar(); }});
          editor.addEventListener("focus", actualizarEstadoBotones);
          editor.addEventListener("mouseleave", function() {{ sincronizar(); }});

          window.sincronizar = function(forzar) {{
            asegurarParrafoEditable();
            const htmlVal = editor.innerHTML;
            if (!forzar && htmlVal === ultimoHtmlEnviado) return;
            ultimoHtmlEnviado = htmlVal;

            try {{
              const inputs = window.parent.document.querySelectorAll('input[aria-label="{key_puente}"]');
              if (inputs.length > 0) {{
                const inp = inputs[0];
                const setter = Object.getOwnPropertyDescriptor(window.parent.HTMLInputElement.prototype, "value").set;
                setter.call(inp, htmlVal);
                inp.dispatchEvent(new Event("input", {{ bubbles: true }}));
                inp.dispatchEvent(new Event("change", {{ bubbles: true }}));
              }}
            }} catch (e) {{}}
          }};

          // Sincronización periódica continua mientras el usuario edita
          setInterval(function() {{
            sincronizar(false);
          }}, 450);

          window.abrirSelectorImagen = function() {{
            guardarRango();
            filePicker.value = "";
            filePicker.click();
          }};

          filePicker.addEventListener("change", async function(e) {{
            const file = e.target.files && e.target.files[0];
            if (!file) return;

            statusEl.textContent = "⏳ Subiendo imagen...";
            try {{
              const ext = (file.name.split(".").pop() || "jpg").toLowerCase();
              const ahora = new Date();
              const ym = ahora.getUTCFullYear() + "/" + String(ahora.getUTCMonth() + 1).padStart(2, "0");
              const rand = Math.random().toString(36).substring(2, 12) + Date.now().toString(36);
              const ruta = "el-metropolitano/" + ym + "/" + rand + "." + ext;

              const uploadUrl = SUPABASE_URL + "/storage/v1/object/" + BUCKET + "/" + ruta;
              const resp = await fetch(uploadUrl, {{
                method: "POST",
                headers: {{
                  "apikey": SUPABASE_KEY,
                  "Authorization": "Bearer " + SUPABASE_KEY,
                  "Content-Type": file.type || "image/jpeg",
                  "x-upsert": "true"
                }},
                body: file
              }});

              if (!resp.ok) {{
                const errTxt = await resp.text();
                throw new Error(errTxt || ("HTTP " + resp.status));
              }}

              const publicUrl = SUPABASE_URL + "/storage/v1/object/public/" + BUCKET + "/" + ruta;
              statusEl.textContent = "";

              const pie = window.prompt("Pie de foto o crédito (opcional):", "") || "";
              insertarFigureEnCursor(publicUrl, pie.trim());
            }} catch (err) {{
              statusEl.textContent = "";
              window.alert("No se pudo subir la imagen: " + err.message);
            }}
          }});

          function insertarFigureEnCursor(url, pie) {{
            editor.focus();
            const fig = document.createElement("figure");
            fig.setAttribute("contenteditable", "false");
            fig.setAttribute("data-foto-url", url);
            fig.setAttribute("data-foto-pie", pie);
            fig.style.cssText = "margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;";

            const img = document.createElement("img");
            img.src = url;
            img.style.cssText = "max-width:100%;border-radius:4px;display:block;";
            fig.appendChild(img);

            if (pie) {{
              const cap = document.createElement("figcaption");
              cap.style.cssText = "font-size:12px;color:#475569;margin-top:6px;font-style:italic;";
              cap.textContent = pie;
              fig.appendChild(cap);
            }}

            const pDespues = document.createElement("p");
            pDespues.innerHTML = "<br>";

            const sel = window.getSelection();
            if (rangoGuardado && sel) {{
              sel.removeAllRanges();
              sel.addRange(rangoGuardado);
            }}

            if (sel && sel.rangeCount > 0 && editor.contains(sel.getRangeAt(0).commonAncestorContainer)) {{
              let nodo = sel.getRangeAt(0).commonAncestorContainer;
              if (nodo.nodeType === Node.TEXT_NODE) nodo = nodo.parentNode;
              while (nodo && nodo !== editor && nodo.parentNode !== editor) {{
                nodo = nodo.parentNode;
              }}
              if (nodo && nodo !== editor && nodo.parentNode === editor) {{
                editor.insertBefore(fig, nodo.nextSibling);
                editor.insertBefore(pDespues, fig.nextSibling);
              }} else {{
                editor.appendChild(fig);
                editor.appendChild(pDespues);
              }}
            }} else {{
              editor.appendChild(fig);
              editor.appendChild(pDespues);
            }}

            const nuevoRango = document.createRange();
            nuevoRango.selectNodeContents(pDespues);
            nuevoRango.collapse(true);
            if (sel) {{
              sel.removeAllRanges();
              sel.addRange(nuevoRango);
            }}
            guardarRango();
            sincronizar(true);
          }}

          function convertirBloqueAParrafo(bloqueEl) {{
            if (!bloqueEl || !editor.contains(bloqueEl)) return;
            const p = document.createElement("p");
            p.innerHTML = bloqueEl.innerHTML || "<br>";
            bloqueEl.parentNode.replaceChild(p, bloqueEl);

            const sel = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(p);
            range.collapse(false);
            if (sel) {{
              sel.removeAllRanges();
              sel.addRange(range);
            }}
          }}

          window.aplicarFormato = function(accion) {{
            editor.focus();
            const sel = window.getSelection();
            if (rangoGuardado && sel) {{
              sel.removeAllRanges();
              sel.addRange(rangoGuardado);
            }}
            if (!sel || sel.rangeCount === 0) return;

            if (accion === "bold") {{
              document.execCommand("bold", false, null);
            }} else if (accion === "italic") {{
              document.execCommand("italic", false, null);
            }} else if (accion === "underline") {{
              document.execCommand("underline", false, null);
            }} else if (accion === "h2") {{
              const h2Actual = obtenerElementoAncestro(["H2"]);
              if (h2Actual) {{
                convertirBloqueAParrafo(h2Actual);
              }} else {{
                document.execCommand("formatBlock", false, "H2");
              }}
            }} else if (accion === "quote") {{
              const quoteActual = obtenerElementoAncestro(["BLOCKQUOTE"]);
              if (quoteActual) {{
                convertirBloqueAParrafo(quoteActual);
              }} else {{
                document.execCommand("formatBlock", false, "BLOCKQUOTE");
              }}
            }} else if (accion === "link") {{
              const enlaceActual = obtenerElementoAncestro(["A"]);
              if (enlaceActual) {{
                document.execCommand("unlink", false, null);
              }} else {{
                const url = window.prompt("Pega la URL del enlace (https://...):", "https://");
                if (url && url.trim() !== "" && url.trim() !== "https://") {{
                  document.execCommand("createLink", false, url.trim());
                }}
              }}
            }} else if (accion === "clear") {{
              document.execCommand("removeFormat", false, null);
              document.execCommand("unlink", false, null);
              const bloqueEspecial = obtenerElementoAncestro(["H2", "BLOCKQUOTE"]);
              if (bloqueEspecial) {{
                convertirBloqueAParrafo(bloqueEspecial);
              }}
            }}

            guardarRango();
            sincronizar(true);
          }};

          asegurarParrafoEditable();
          setTimeout(function() {{ sincronizar(true); }}, 120);
        }})();
      </script>
    </body>
    </html>
    """

    components.html(componente_html, height=altura, scrolling=False)


# ==============================================================================
# FORMULARIO UNIFICADO ESTILO WORDPRESS (NUEVA ENTRADA Y EDICIÓN)
# ==============================================================================
def render_formulario_wordpress(articulo_existente: dict | None = None):
    es_edicion = articulo_existente is not None
    art_id = articulo_existente["id"] if es_edicion else "nuevo"
    scope = f"editar_{art_id}" if es_edicion else "nueva_entrada"
    key_cuerpo = f"wp_cuerpo_{scope}"
    key_puente = f"wp_puente_html_{scope}"

    if es_edicion:
        if st.session_state.get("wp_id_cargado") != art_id:
            st.session_state["wp_id_cargado"] = art_id
            cuerpo_ini = articulo_existente.get("cuerpo") or ""
            html_ini = _formato_metro_a_html(cuerpo_ini)
            st.session_state[key_cuerpo] = cuerpo_ini
            st.session_state[key_puente] = html_ini
            st.session_state[f"wp_version_editor_{scope}"] = (
                st.session_state.get(f"wp_version_editor_{scope}", 0) + 1
            )
    else:
        st.session_state.setdefault(key_cuerpo, "")

    # Contenedor superior para mostrar errores de validación siempre visibles
    alerta_superior = st.empty()

    col_lienzo, col_inspector = st.columns([7, 3], gap="large")

    with col_lienzo:
        if es_edicion:
            col_top_ed1, col_top_ed2 = st.columns([3, 1])
            with col_top_ed1:
                st.markdown(f"### Editando entrada #{art_id}")
            with col_top_ed2:
                if st.button("← Volver a entradas", key=f"wp_volver_{scope}", use_container_width=True):
                    st.session_state["wp_vista_activa"] = "Todas las entradas"
                    st.session_state.pop("wp_articulo_seleccionado", None)
                    st.session_state.pop("wp_id_cargado", None)
                    st.rerun()

        antetitulo = st.text_input(
            "Antetítulo / Cintillo superior (opcional)",
            value=(articulo_existente.get("antetitulo") or "") if es_edicion else "",
            placeholder="Ej. EXCLUSIVA · POLÍTICA · DEPORTES",
            key=f"wp_antetitulo_{scope}",
        )

        titulo = st.text_input(
            "Titular",
            value=(articulo_existente.get("titulo") or "") if es_edicion else "",
            placeholder="Escribe aquí el titular de la noticia...",
            key=f"wp_titulo_{scope}",
        )

        bajada = st.text_area(
            "Sumario / Bajada (resumen que aparece debajo del titular y en portada)",
            value=(articulo_existente.get("bajada") or "") if es_edicion else "",
            height=90,
            placeholder="Escribe un resumen breve de 2 o 3 líneas antes de redactar el cuerpo...",
            key=f"wp_bajada_{scope}",
        )

        render_lienzo_editor_wordpress(key_cuerpo, scope)

    with col_inspector:
        with st.container(border=True):
            st.markdown("#### Publicación")
            publicado = st.toggle(
                "Publicada en el portal",
                value=bool(articulo_existente.get("publicado", True)) if es_edicion else True,
                key=f"wp_pub_{scope}",
            )
            estado_txt = "Visible para todos los lectores" if publicado else "Guardada como borrador privado"
            st.caption(f"Estado: **{estado_txt}**")

            texto_boton = "Actualizar entrada" if es_edicion else ("Publicar entrada" if publicado else "Guardar borrador")
            guardar_click = st.button(
                texto_boton,
                type="primary",
                key=f"wp_btn_submit_{scope}",
                use_container_width=True,
            )

            if es_edicion:
                if st.button("Mover a la papelera", key=f"wp_btn_del_{scope}", use_container_width=True):
                    if eliminar_articulo(art_id):
                        st.session_state["wp_flash_msg"] = "🗑️ Entrada eliminada correctamente."
                        st.session_state["wp_vista_activa"] = "Todas las entradas"
                        st.session_state.pop("wp_articulo_seleccionado", None)
                        st.session_state.pop("wp_id_cargado", None)
                        cargar_articulos()
                        st.rerun()

        if es_edicion and articulo_existente.get("publicado"):
            render_panel_difusion_redes(articulo_existente)

        with st.container(border=True):
            st.markdown("#### Categoría y ubicación")
            sec_def = (
                articulo_existente.get("seccion")
                if es_edicion and articulo_existente.get("seccion") in SECCIONES_DISPONIBLES
                else SECCIONES_DISPONIBLES[0]
            )
            seccion = st.selectbox(
                "Sección",
                SECCIONES_DISPONIBLES,
                index=SECCIONES_DISPONIBLES.index(sec_def),
                key=f"wp_sec_{scope}",
            )

            tipo_def = (
                articulo_existente.get("tipo")
                if es_edicion and articulo_existente.get("tipo") in TIPOS_ARTICULO
                else "diarismo"
            )
            tipo = st.selectbox(
                "Jerarquía en portada",
                TIPOS_ARTICULO,
                index=TIPOS_ARTICULO.index(tipo_def),
                format_func=lambda t: ETIQUETAS_TIPO.get(t, t),
                key=f"wp_tipo_{scope}",
            )

        with st.container(border=True):
            st.markdown("#### Autoría")
            autor = selector_autor_wordpress(
                autor_actual=(articulo_existente.get("autor") or "") if es_edicion else "",
                scope=scope,
            )
            rol_autor = st.text_input(
                "Cargo o firma secundaria",
                value=(articulo_existente.get("rol_autor") or "") if es_edicion else "",
                placeholder="Ej. Redacción / Columnista",
                key=f"wp_rol_{scope}",
            )

        with st.container(border=True):
            st.markdown("#### Imagen destacada")
            url_img_actual = (articulo_existente.get("imagen_url") or "") if es_edicion else ""
            archivo_portada = st.file_uploader(
                "Subir imagen destacada",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"wp_img_file_{scope}",
            )
            url_portada_manual = st.text_input(
                "O URL de imagen destacada",
                value=url_img_actual,
                key=f"wp_img_url_{scope}",
            )
            if archivo_portada:
                st.image(archivo_portada, use_container_width=True)
            elif url_portada_manual.strip():
                st.image(url_portada_manual.strip(), use_container_width=True)

        with st.container(border=True):
            st.markdown("#### Audio / Episodio de Podcast")
            url_aud_actual = (articulo_existente.get("audio_url") or "") if es_edicion else ""
            archivo_audio = st.file_uploader(
                "Subir archivo de audio",
                type=["mp3", "wav", "ogg", "m4a"],
                key=f"wp_aud_file_{scope}",
            )
            url_audio_manual = st.text_input(
                "O URL del audio",
                value=url_aud_actual,
                key=f"wp_aud_url_{scope}",
            )
            if url_audio_manual.strip():
                st.audio(url_audio_manual.strip())

    if guardar_click:
        cuerpo_desde_puente = _html_a_formato_metro(
            st.session_state.get(key_puente, "")
        )
        cuerpo_limpio = preparar_cuerpo_para_supabase(
            cuerpo_desde_puente or st.session_state.get(key_cuerpo, "")
        ).strip()

        if not titulo.strip():
            alerta_superior.warning("⚠️ Añade un **Titular** antes de publicar o guardar la entrada.")
        elif not autor.strip():
            alerta_superior.warning("⚠️ Selecciona o escribe un **Autor** para la entrada.")
        elif not cuerpo_limpio:
            alerta_superior.warning("⚠️ El **Cuerpo de la noticia** está vacío o aún no se sincronizó. Haz clic fuera del cuadro de texto y pulsa **Publicar entrada** de nuevo.")
        else:
            with st.spinner("Publicando entrada en El Metropolitano..."):
                imagen_final = (
                    subir_a_storage(archivo_portada)
                    if archivo_portada
                    else url_portada_manual.strip()
                )
                audio_final = (
                    subir_a_storage(archivo_audio)
                    if archivo_audio
                    else url_audio_manual.strip()
                )

                payload = {
                    "titulo": titulo.strip(),
                    "antetitulo": antetitulo.strip() or None,
                    "bajada": bajada.strip(),
                    "cuerpo": cuerpo_limpio,
                    "seccion": seccion,
                    "tipo": tipo,
                    "autor": autor.strip(),
                    "rol_autor": rol_autor.strip() or None,
                    "imagen_url": imagen_final or None,
                    "audio_url": audio_final or None,
                    "publicado": publicado,
                }

                if es_edicion:
                    art_guardado = actualizar_articulo(art_id, payload)
                    if art_guardado:
                        st.session_state["wp_flash_msg"] = "✅ Entrada actualizada correctamente en El Metropolitano."
                        if publicado:
                            st.session_state["wp_articulo_difundir"] = art_guardado
                        st.session_state["wp_id_cargado"] = None
                        cargar_articulos()
                        st.rerun()
                else:
                    art_creado = guardar_articulo(payload)
                    if art_creado:
                        st.session_state["wp_flash_msg"] = "✅ Entrada publicada/guardada correctamente."
                        if publicado:
                            st.session_state["wp_articulo_difundir"] = art_creado
                        st.session_state[key_cuerpo] = ""
                        st.session_state[key_puente] = ""
                        st.session_state[f"wp_version_editor_{scope}"] = (
                            st.session_state.get(f"wp_version_editor_{scope}", 0) + 1
                        )
                        cargar_articulos()
                        st.rerun()


# ==============================================================================
# BARRA LATERAL Y NAVEGACIÓN ESTILO ESCRITORIO WORDPRESS
# ==============================================================================
articulos_disponibles = cargar_articulos()

st.markdown(
    """
    <div class="wp-topbar">
      <div>
        <strong style="font-size:16px;letter-spacing:0.03em;">EL METROPOLITANO</strong>
        <span style="color:#94A3B8;font-size:12px;margin-left:10px;">Escritorio Editorial</span>
      </div>
      <a href="https://elmetro-news-9rkg.vercel.app/" target="_blank"
         style="color:#FEF9C3;text-decoration:none;font-size:12px;font-weight:700;">
        Visitar el sitio ↗
      </a>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("wp_flash_msg"):
    st.success(st.session_state.pop("wp_flash_msg"))

if st.session_state.get("wp_articulo_difundir"):
    art_dif = st.session_state.pop("wp_articulo_difundir")
    render_panel_difusion_redes(
        art_dif,
        titulo_caja="🚀 ¡Lista para difundir! Compártela en X o copia el texto de Instagram",
    )

with st.sidebar:
    st.markdown("### 📰 Entradas")
    st.session_state.setdefault("wp_vista_activa", "Todas las entradas")

    if st.button("➕ Añadir nueva entrada", use_container_width=True, type="primary"):
        st.session_state["wp_vista_activa"] = "Añadir nueva"
        st.session_state.pop("wp_articulo_seleccionado", None)
        st.session_state.pop("wp_id_cargado", None)
        st.rerun()

    if st.button("📋 Todas las entradas", use_container_width=True):
        st.session_state["wp_vista_activa"] = "Todas las entradas"
        st.session_state.pop("wp_articulo_seleccionado", None)
        st.session_state.pop("wp_id_cargado", None)
        st.rerun()

    st.divider()
    total_pub = sum(1 for a in articulos_disponibles if a.get("publicado"))
    total_borr = len(articulos_disponibles) - total_pub
    st.caption(f"Total: **{len(articulos_disponibles)}** entradas")
    st.caption(f"Publicadas: **{total_pub}** · Borradores: **{total_borr}**")

vista_actual = st.session_state.get("wp_vista_activa", "Todas las entradas")

if vista_actual == "Añadir nueva":
    render_formulario_wordpress(articulo_existente=None)

elif vista_actual == "Editar entrada" and st.session_state.get("wp_articulo_seleccionado"):
    art_sel_id = st.session_state["wp_articulo_seleccionado"]
    art_actual = next((a for a in articulos_disponibles if a["id"] == art_sel_id), None)
    if art_actual:
        render_formulario_wordpress(articulo_existente=art_actual)
    else:
        st.warning("No se encontró la entrada seleccionada.")
        st.session_state["wp_vista_activa"] = "Todas las entradas"

else:
    st.subheader("Todas las entradas")

    f1, f2, f3, f4 = st.columns([2, 2, 2, 3])
    with f1:
        f_estado = st.selectbox("Estado", ["Todas", "Publicadas", "Borradores"], key="wp_flt_est")
    with f2:
        f_sec = st.selectbox("Sección", ["Todas"] + SECCIONES_DISPONIBLES, key="wp_flt_sec")
    with f3:
        f_aut = st.selectbox(
            "Autor",
            ["Todos"] + obtener_lista_autores(articulos_disponibles),
            key="wp_flt_aut",
        )
    with f4:
        f_q = st.text_input("Buscar entradas", placeholder="Título o contenido...", key="wp_flt_q").strip().lower()

    lista_filtrada = []
    for art in articulos_disponibles:
        if f_estado == "Publicadas" and not art.get("publicado"):
            continue
        if f_estado == "Borradores" and art.get("publicado"):
            continue
        if f_sec != "Todas" and (art.get("seccion") or "") != f_sec:
            continue
        if f_aut != "Todos" and (art.get("autor") or "") != f_aut:
            continue
        if f_q:
            texto_busqueda = f"{art.get('titulo', '')} {art.get('bajada', '')} {art.get('cuerpo', '')}".lower()
            if f_q not in texto_busqueda:
                continue
        lista_filtrada.append(art)

    if not lista_filtrada:
        st.info("No se encontraron entradas con los filtros aplicados.")
    else:
        for art in lista_filtrada:
            with st.container(border=True):
                c_info, c_meta, c_acc = st.columns([5, 3, 2], vertical_alignment="center")
                with c_info:
                    badge = (
                        '<span class="wp-badge-pub">Publicada</span>'
                        if art.get("publicado")
                        else '<span class="wp-badge-borr">Borrador</span>'
                    )
                    st.markdown(
                        f"**{art.get('titulo', 'Sin título')}** &nbsp; {badge}",
                        unsafe_allow_html=True,
                    )
                    st.caption(
                        f"{art.get('seccion', 'Sin sección')} · {ETIQUETAS_TIPO.get(art.get('tipo', ''), art.get('tipo', ''))}"
                    )
                with c_meta:
                    st.markdown(f"**{art.get('autor', 'Sin autor')}**")
                    fecha_raw = (art.get("created_at") or "")[:10]
                    st.caption(f"Fecha: {fecha_raw}")
                with c_acc:
                    if st.button("✏️ Editar", key=f"wp_row_edit_{art['id']}", use_container_width=True):
                        st.session_state["wp_articulo_seleccionado"] = art["id"]
                        st.session_state["wp_vista_activa"] = "Editar entrada"
                        st.session_state.pop("wp_id_cargado", None)
                        st.rerun()
