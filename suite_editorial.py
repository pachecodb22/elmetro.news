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
    """Convierte el texto de Supabase a HTML visual para editar sin código."""
    if not texto_metro:
        return "<p><br></p>"
    bloques = [b.strip() for b in re.split(r"\n{2,}", texto_metro) if b.strip()]
    partes_html = []

    for b in bloques:
        m_md = FOTO_MD_RE.fullmatch(b)
        m_int = MARCADOR_FOTO_RE.fullmatch(b)
        if m_md:
            pie, url = m_md.groups()
            pie_esc = pie.replace('"', "&quot;")
            url_esc = url.replace('"', "&quot;")
            partes_html.append(
                f'<figure contenteditable="false" data-foto-url="{url_esc}" data-foto-pie="{pie_esc}" '
                f'style="margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;">'
                f'<img src="{url_esc}" style="max-width:100%;border-radius:4px;display:block;" />'
                f'<figcaption style="font-size:12px;color:#475569;margin-top:6px;font-style:italic;">{pie}</figcaption>'
                f"</figure>"
            )
        elif m_int:
            url, pie = m_int.groups()
            pie_esc = pie.replace('"', "&quot;")
            url_esc = url.replace('"', "&quot;")
            partes_html.append(
                f'<figure contenteditable="false" data-foto-url="{url_esc}" data-foto-pie="{pie_esc}" '
                f'style="margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;">'
                f'<img src="{url_esc}" style="max-width:100%;border-radius:4px;display:block;" />'
                f'<figcaption style="font-size:12px;color:#475569;margin-top:6px;font-style:italic;">{pie}</figcaption>'
                f"</figure>"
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

    return "".join(partes_html) or "<p><br></p>"


def preparar_cuerpo_para_supabase(texto_cuerpo: str) -> str:
    return MARCADOR_FOTO_RE.sub(r"![\2](\1)", texto_cuerpo or "")


def _obtener_bloques_texto(texto: str) -> list[str]:
    if not texto or not texto.strip():
        return []
    por_doble = [b.strip() for b in re.split(r"\n{2,}", texto) if b.strip()]
    if len(por_doble) > 1:
        return por_doble
    return [b.strip() for b in texto.splitlines() if b.strip()]


def render_lienzo_editor_wordpress(key_cuerpo: str, scope: str, altura: int = 510):
    """Lienzo visual estilo WordPress donde la inserción de imágenes ocurre en vivo sobre el DOM."""
    key_respaldo = f"wp_respaldo_{scope}"
    key_puente = f"wp_puente_html_{scope}"
    key_version = f"wp_version_editor_{scope}"

    st.session_state.setdefault(key_cuerpo, "")
    st.session_state.setdefault(key_respaldo, st.session_state[key_cuerpo])
    st.session_state.setdefault(key_version, 0)
    ver = st.session_state[key_version]

    # Puente oculto en la parte superior para capturar el HTML del editor en cada ciclo
    st.markdown(
        f"""
        <style>
        div[data-testid="stTextInput"]:has(input[aria-label="{key_puente}"]) {{
            height: 0px !important;
            min-height: 0px !important;
            margin: 0px !important;
            padding: 0px !important;
            overflow: hidden !important;
            opacity: 0 !important;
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
            st.session_state[key_respaldo] = convertido
    elif st.session_state.get(key_respaldo):
        st.session_state[key_cuerpo] = st.session_state[key_respaldo]

    texto_seguro = st.session_state.get(key_cuerpo) or st.session_state.get(key_respaldo) or ""

    key_url = f"wp_foto_url_{scope}"
    key_pie = f"wp_foto_pie_{scope}"
    key_huella = f"wp_foto_huella_{scope}"

    st.session_state.setdefault(key_url, "")
    st.session_state.setdefault(key_pie, "")
    st.session_state.setdefault(key_huella, "")

    st.markdown("**Cuerpo de la noticia**")

    # 1. Subida de foto a Supabase (solo sube el archivo y obtiene la URL; NO borra ni toca el editor)
    with st.expander("➕ Subir imagen para intercalar en el artículo", expanded=bool(st.session_state.get(key_url))):
        c_up, c_pie = st.columns([1, 1])
        with c_up:
            archivo_foto = st.file_uploader(
                "Seleccionar fotografía",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"wp_up_foto_{scope}",
            )
            if archivo_foto is not None:
                huella = f"{archivo_foto.name}_{archivo_foto.size}"
                if st.session_state.get(key_huella) != huella:
                    with st.spinner("Subiendo imagen a Supabase..."):
                        url_subida = subir_a_storage(archivo_foto)
                    if url_subida:
                        st.session_state[key_url] = url_subida
                        st.session_state[key_huella] = huella
        with c_pie:
            st.text_input(
                "Pie de foto (leyenda o crédito)",
                placeholder="Ej. Momento de la coronación. Foto: Cortesía",
                key=key_pie,
            )

        url_actual = (st.session_state.get(key_url) or "").strip()
        pie_actual = (st.session_state.get(key_pie) or "").strip()
        if url_actual:
            st.info(
                "📸 **Imagen lista.** Usa la barra azul que apareció justo encima del editor "
                "para elegir el párrafo exacto e insertarla sin perder tu texto."
            )

    # 2. Editor visual estilo WordPress con barra de inserción de imagen integrada en vivo
    html_vivo = (_formato_metro_a_html(texto_seguro) if texto_seguro else "<p><br></p>").replace("</script>", "<\\/script>")
    storage_key = f"metro_draft_html_{scope}"
    url_json = json.dumps(url_actual)
    pie_json = json.dumps(pie_actual)
    tiene_foto_lista = bool(url_actual)
    alto_total = altura + (54 if tiene_foto_lista else 0)
    alto_cuerpo = altura - 64

    barra_foto_html = ""
    if tiene_foto_lista:
        barra_foto_html = """
        <div class="wp-img-bar">
          <span style="font-weight:700;color:#1E3A8A;font-size:12px;">🖼️ Insertar foto subida:</span>
          <select id="wp-pos-select" class="wp-select"></select>
          <button type="button" class="wp-btn-insert-img"
            onmousedown="event.preventDefault(); insertarFotoEnDom()">
            Insertar aquí
          </button>
        </div>
        """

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
          overflow: hidden;
        }}
        .wp-box {{
          border: 1px solid #CBD5E1;
          border-radius: 8px;
          background: #FFFFFF;
          overflow: hidden;
          display: flex;
          flex-direction: column;
          height: {alto_total - 4}px;
        }}
        .wp-toolbar {{
          position: sticky;
          top: 0;
          z-index: 20;
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 6px;
          padding: 9px 12px;
          background: #F1F5F9;
          border-bottom: 1px solid #CBD5E1;
          flex-shrink: 0;
        }}
        .wp-img-bar {{
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 8px;
          padding: 8px 12px;
          background: #EFF6FF;
          border-bottom: 1px solid #BFDBFE;
          flex-shrink: 0;
        }}
        .wp-select {{
          flex: 1;
          min-width: 220px;
          padding: 5px 8px;
          border: 1px solid #93C5FD;
          border-radius: 4px;
          background: #FFFFFF;
          color: #0F172A;
          font-size: 12.5px;
        }}
        .wp-btn-insert-img {{
          padding: 6px 13px;
          background: #1D4ED8;
          color: #FFFFFF;
          border: none;
          border-radius: 4px;
          font-size: 12.5px;
          font-weight: 700;
          cursor: pointer;
        }}
        .wp-btn-insert-img:hover {{
          background: #1E40AF;
        }}
        .wp-btn {{
          padding: 5px 11px;
          border: 1px solid #CBD5E1;
          background: #FFFFFF;
          color: #0F172A;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12.5px;
          line-height: 1.2;
          transition: background 0.15s, border-color 0.15s;
        }}
        .wp-btn:hover {{
          background: #E2E8F0;
          border-color: #94A3B8;
        }}
        .wp-sep {{
          width: 1px;
          height: 18px;
          background: #CBD5E1;
          margin: 0 2px;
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
          <button type="button" class="wp-btn" style="font-weight:700;"
            onmousedown="event.preventDefault(); aplicarFormato('bold')">
            B · Negrita
          </button>
          <button type="button" class="wp-btn" style="font-style:italic;"
            onmousedown="event.preventDefault(); aplicarFormato('italic')">
            I · Cursiva
          </button>
          <button type="button" class="wp-btn" style="text-decoration:underline;"
            onmousedown="event.preventDefault(); aplicarFormato('underline')">
            U · Subrayar
          </button>
          <span class="wp-sep"></span>
          <button type="button" class="wp-btn" style="font-weight:600;"
            onmousedown="event.preventDefault(); aplicarFormato('h2')">
            H2 · Subtítulo
          </button>
          <button type="button" class="wp-btn"
            onmousedown="event.preventDefault(); aplicarFormato('quote')">
            “ ” Cita destacada
          </button>
          <button type="button" class="wp-btn"
            onmousedown="event.preventDefault(); aplicarFormato('link')">
            🔗 Enlace
          </button>
        </div>
        {barra_foto_html}
        <div id="wp-editor-{scope}-{ver}" class="wp-content" contenteditable="true"
             oninput="onCambioEditor()" onblur="sincronizar()">
          {html_vivo}
        </div>
      </div>

      <script>
        (function() {{
          const editor = document.getElementById("wp-editor-{scope}-{ver}");
          const storageKey = "{storage_key}";
          const fotoUrl = {url_json};
          const fotoPie = {pie_json};
          let rangoGuardado = null;

          // Restaurar siempre el texto escrito en el navegador si Streamlit re-renderizó el iframe
          try {{
            const guardado = window.localStorage.getItem(storageKey);
            const textoActual = (editor.innerText || "").trim();
            const tieneImgActual = editor.innerHTML.includes("<img");
            if (guardado && guardado.trim() !== "" && guardado !== "<p><br></p>") {{
              if (!textoActual && !tieneImgActual) {{
                editor.innerHTML = guardado;
              }} else if (guardado.length > editor.innerHTML.length) {{
                editor.innerHTML = guardado;
              }}
            }}
          }} catch (e) {{}}

          function obtenerBloquesDom() {{
            const nodos = Array.from(editor.childNodes).filter(n => {{
              if (n.nodeType === Node.TEXT_NODE) return n.textContent.trim().length > 0;
              if (n.nodeType === Node.ELEMENT_NODE) {{
                const txt = (n.innerText || "").trim();
                return txt.length > 0 || n.tagName === "FIGURE" || n.querySelector("img");
              }}
              return false;
            }});
            return nodos;
          }}

          function actualizarSelectorParrafos() {{
            const sel = document.getElementById("wp-pos-select");
            if (!sel) return;
            const prevVal = sel.value;
            const bloques = obtenerBloquesDom();
            sel.innerHTML = "";

            const optTop = document.createElement("option");
            optTop.value = "top";
            optTop.textContent = "Al principio (antes del párrafo 1)";
            sel.appendChild(optTop);

            bloques.forEach((nodo, idx) => {{
              const opt = document.createElement("option");
              opt.value = String(idx);
              let resumen = "";
              if (nodo.nodeType === Node.ELEMENT_NODE && (nodo.tagName === "FIGURE" || nodo.querySelector("img"))) {{
                resumen = "[Imagen intercalada]";
              }} else {{
                resumen = (nodo.textContent || "").trim().replace(/\\s+/g, " ").slice(0, 42);
              }}
              opt.textContent = "Después del párrafo " + (idx + 1) + ": “" + resumen + "”";
              sel.appendChild(opt);
            }});

            const optEnd = document.createElement("option");
            optEnd.value = "end";
            optEnd.textContent = "Al final de la entrada";
            sel.appendChild(optEnd);

            if (prevVal && Array.from(sel.options).some(o => o.value === prevVal)) {{
              sel.value = prevVal;
            }} else {{
              sel.value = bloques.length > 0 ? "0" : "end";
            }}
          }}

          function guardarRango() {{
            const sel = window.getSelection();
            if (sel && sel.rangeCount > 0) {{
              const range = sel.getRangeAt(0);
              if (editor.contains(range.commonAncestorContainer)) {{
                rangoGuardado = range.cloneRange();
              }}
            }}
          }}

          editor.addEventListener("mouseup", guardarRango);
          editor.addEventListener("keyup", guardarRango);
          editor.addEventListener("mouseleave", function() {{ sincronizar(); }});

          window.onCambioEditor = function() {{
            actualizarSelectorParrafos();
            sincronizar();
          }};

          window.sincronizar = function() {{
            const htmlVal = editor.innerHTML;
            const textoPlano = (editor.innerText || "").trim();
            if (!textoPlano && !htmlVal.includes("<img")) return;

            try {{
              window.localStorage.setItem(storageKey, htmlVal);
            }} catch (e) {{}}

            const inputs = window.parent.document.querySelectorAll('input[aria-label="{key_puente}"]');
            if (inputs.length > 0) {{
              const setter = Object.getOwnPropertyDescriptor(window.parent.HTMLInputElement.prototype, "value").set;
              setter.call(inputs[0], htmlVal);
              inputs[0].dispatchEvent(new Event("input", {{ bubbles: true }}));
              inputs[0].dispatchEvent(new Event("change", {{ bubbles: true }}));
            }}
          }};

          window.insertarFotoEnDom = function() {{
            if (!fotoUrl) return;
            const sel = document.getElementById("wp-pos-select");
            const pos = sel ? sel.value : "end";

            const fig = document.createElement("figure");
            fig.setAttribute("contenteditable", "false");
            fig.setAttribute("data-foto-url", fotoUrl);
            fig.setAttribute("data-foto-pie", fotoPie || "");
            fig.style.cssText = "margin:14px 0;padding:10px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;";

            const img = document.createElement("img");
            img.src = fotoUrl;
            img.style.cssText = "max-width:100%;border-radius:4px;display:block;";
            fig.appendChild(img);

            if (fotoPie) {{
              const cap = document.createElement("figcaption");
              cap.style.cssText = "font-size:12px;color:#475569;margin-top:6px;font-style:italic;";
              cap.textContent = fotoPie;
              fig.appendChild(cap);
            }}

            const pDespues = document.createElement("p");
            pDespues.innerHTML = "<br>";

            const bloques = obtenerBloquesDom();
            if (pos === "top") {{
              editor.insertBefore(fig, editor.firstChild);
            }} else if (pos === "end" || bloques.length === 0) {{
              editor.appendChild(fig);
              editor.appendChild(pDespues);
            }} else {{
              const idx = parseInt(pos, 10);
              const refNode = bloques[idx];
              if (refNode && refNode.nextSibling) {{
                editor.insertBefore(fig, refNode.nextSibling);
              }} else {{
                editor.appendChild(fig);
                editor.appendChild(pDespues);
              }}
            }}

            actualizarSelectorParrafos();
            sincronizar();
          }};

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
              document.execCommand("formatBlock", false, "H2");
            }} else if (accion === "quote") {{
              document.execCommand("formatBlock", false, "BLOCKQUOTE");
            }} else if (accion === "link") {{
              const url = window.prompt("Pega la URL del enlace (https://...):", "https://");
              if (url && url.trim() !== "" && url.trim() !== "https://") {{
                document.execCommand("createLink", false, url.trim());
              }}
            }}

            guardarRango();
            onCambioEditor();
          }};

          actualizarSelectorParrafos();
          setTimeout(sincronizar, 100);
        }})();
      </script>
    </body>
    </html>
    """

    components.html(componente_html, height=alto_total, scrolling=False)


# ==============================================================================
# FORMULARIO UNIFICADO ESTILO WORDPRESS (NUEVA ENTRADA Y EDICIÓN)
# ==============================================================================
def render_formulario_wordpress(articulo_existente: dict | None = None):
    es_edicion = articulo_existente is not None
    art_id = articulo_existente["id"] if es_edicion else "nuevo"
    scope = f"editar_{art_id}" if es_edicion else "nueva_entrada"
    key_cuerpo = f"wp_cuerpo_{scope}"
    key_respaldo = f"wp_respaldo_{scope}"
    key_puente = f"wp_puente_html_{scope}"

    if es_edicion:
        if st.session_state.get("wp_id_cargado") != art_id:
            st.session_state["wp_id_cargado"] = art_id
            cuerpo_ini = articulo_existente.get("cuerpo") or ""
            html_ini = _formato_metro_a_html(cuerpo_ini)
            st.session_state[key_cuerpo] = cuerpo_ini
            st.session_state[key_respaldo] = cuerpo_ini
            st.session_state[key_puente] = html_ini
            st.session_state[f"wp_version_editor_{scope}"] = (
                st.session_state.get(f"wp_version_editor_{scope}", 0) + 1
            )
            components.html(
                f"<script>try {{ window.localStorage.setItem('metro_draft_html_{scope}', {json.dumps(html_ini)}); }} catch(e) {{}}</script>",
                height=0,
            )
    else:
        st.session_state.setdefault(key_cuerpo, "")
        st.session_state.setdefault(key_respaldo, "")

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
            cuerpo_desde_puente
            or st.session_state.get(key_cuerpo, "")
            or st.session_state.get(key_respaldo, "")
        ).strip()

        if not titulo.strip():
            st.warning("Añade un título antes de guardar.")
        elif not autor.strip():
            st.warning("Selecciona o escribe un autor para la entrada.")
        elif not cuerpo_limpio:
            st.warning("El cuerpo de la entrada no puede estar vacío.")
        else:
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
                    st.session_state[key_respaldo] = ""
                    st.session_state[key_puente] = "<p><br></p>"
                    st.session_state[f"wp_foto_url_{scope}"] = ""
                    st.session_state[f"wp_foto_pie_{scope}"] = ""
                    st.session_state[f"wp_version_editor_{scope}"] = (
                        st.session_state.get(f"wp_version_editor_{scope}", 0) + 1
                    )
                    components.html(
                        f"<script>try {{ window.localStorage.removeItem('metro_draft_html_{scope}'); }} catch(e) {{}}</script>",
                        height=0,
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
