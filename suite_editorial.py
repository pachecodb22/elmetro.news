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
# CONVERSIÓN DE FORMATO SUPABASE <-> HTML VISUAL
# ==============================================================================
def _formato_metro_a_html(texto_metro: str) -> str:
    """Convierte el texto de Supabase a HTML visual editable con figuras y pies de foto."""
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
                f'<figure contenteditable="false" data-foto-url="{url_esc}" data-foto-pie="{pie_esc}">'
                f'<img src="{url_esc}" alt="{pie_esc}" />'
                f"<figcaption>{pie if pie else 'Imagen intercalada'}</figcaption>"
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


# ==============================================================================
# EDITOR VISUAL ESTILO WORDPRESS CON MODALES INTERNOS (SIN window.prompt)
# ==============================================================================
def render_editor_wordpress_wysiwyg(
    scope: str,
    cuerpo_inicial: str,
    metadatos_payload: dict,
    es_edicion: bool,
    articulo_id=None,
    altura: int = 600,
):
    """
    Editor visual estilo WordPress completo:
    - Botones de formato directo sobre la selección (B, I, U, H2, Cita, Enlace, Quitar formato).
    - Modal interno para Enlaces y para Insertar Imágenes intercaladas con Pie de Foto (cero window.prompt).
    - Publicación/Actualización directa contra Supabase REST API.
    """
    key_version = f"wp_version_editor_{scope}"
    st.session_state.setdefault(key_version, 0)

    def _limpiar_editor_callback():
        st.session_state[key_version] = st.session_state.get(key_version, 0) + 1

    ver = st.session_state[key_version]
    html_vivo = (
        _formato_metro_a_html(cuerpo_inicial)
        if (cuerpo_inicial and ver == 0)
        else "<p><br></p>"
    ).replace("</script>", "<\\/script>")

    alto_cuerpo = altura - 134
    supabase_url_js = json.dumps(SUPABASE_URL.rstrip("/"))
    supabase_key_js = json.dumps(SUPABASE_KEY)
    bucket_js = json.dumps(BUCKET_MULTIMEDIA)
    portal_url_js = json.dumps(PORTAL_BASE_URL)
    meta_js = json.dumps(metadatos_payload, ensure_ascii=False).replace("</script>", "<\\/script>")
    es_edicion_js = "true" if es_edicion else "false"
    art_id_js = json.dumps(articulo_id)

    texto_boton_principal = (
        "💾 Actualizar entrada en El Metropolitano"
        if es_edicion
        else (
            "🚀 Publicar entrada en El Metropolitano"
            if metadatos_payload.get("publicado", True)
            else "📝 Guardar como borrador"
        )
    )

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

    plantilla_html = """
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        * {
          box-sizing: border-box;
        }
        html, body {
          margin: 0;
          padding: 0;
          background: transparent;
          font-family: Inter, system-ui, -apple-system, sans-serif;
          overflow: visible;
        }
        .wp-box {
          position: relative;
          border: 1px solid #CBD5E1;
          border-radius: 8px;
          background: #FFFFFF;
          display: flex;
          flex-direction: column;
          height: __BOX_HEIGHT__px;
          overflow: hidden;
        }
        .wp-toolbar {
          position: relative;
          z-index: 20;
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 6px;
          padding: 9px 12px;
          background: #F1F5F9;
          border-bottom: 1px solid #CBD5E1;
          flex-shrink: 0;
        }
        .wp-btn {
          padding: 6px 10px;
          border: 1px solid #CBD5E1;
          background: #FFFFFF;
          color: #0F172A;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12.5px;
          line-height: 1.2;
          user-select: none;
          transition: background 0.12s, border-color 0.12s, color 0.12s;
        }
        .wp-btn:hover {
          background: #E2E8F0;
          border-color: #94A3B8;
        }
        .wp-btn.is-active {
          background: #1D4ED8;
          color: #FFFFFF;
          border-color: #1D4ED8;
        }
        .wp-btn-clear-fmt {
          padding: 6px 9px;
          border: 1px solid #CBD5E1;
          background: #F8FAFC;
          color: #475569;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12px;
          line-height: 1.2;
          user-select: none;
        }
        .wp-btn-clear-fmt:hover {
          background: #FEE2E2;
          border-color: #FCA5A5;
          color: #991B1B;
        }
        .wp-btn-img {
          padding: 6px 12px;
          border: 1px solid #1D4ED8;
          background: #EFF6FF;
          color: #1D4ED8;
          font-weight: 700;
          border-radius: 4px;
          cursor: pointer;
          font-size: 12.5px;
          line-height: 1.2;
          user-select: none;
        }
        .wp-btn-img:hover {
          background: #DBEAFE;
        }
        .wp-sep {
          width: 1px;
          height: 18px;
          background: #CBD5E1;
          margin: 0 2px;
        }
        .wp-content {
          flex: 1;
          min-height: __BODY_HEIGHT__px;
          overflow-y: auto;
          padding: 20px 24px;
          background: #FFFFFF;
          color: #111827;
          line-height: 1.75;
          font-size: 16px;
          outline: none;
          font-family: Georgia, 'Merriweather', serif;
          cursor: text;
        }
        .wp-content p {
          min-height: 1.4em;
          margin: 0 0 0.9em 0;
        }
        .wp-content h2 {
          font-size: 1.4rem;
          font-weight: 800;
          color: #0F172A;
          margin: 1.15em 0 0.45em 0;
          font-family: Inter, system-ui, sans-serif;
        }
        .wp-content blockquote {
          border-left: 4px solid #1D4ED8;
          background: #F8FAFC;
          padding: 10px 16px;
          margin: 1em 0;
          font-style: italic;
          color: #1E293B;
        }
        .wp-content a {
          color: #1D4ED8;
          text-decoration: underline;
        }
        .wp-content figure {
          margin: 16px 0;
          padding: 10px;
          border: 1px solid #CBD5E1;
          border-radius: 6px;
          background: #F8FAFC;
          position: relative;
        }
        .wp-content figure img {
          max-width: 100%;
          border-radius: 4px;
          display: block;
        }
        .wp-content figure figcaption {
          font-family: Inter, system-ui, sans-serif;
          font-size: 12.5px;
          color: #475569;
          margin-top: 7px;
          font-style: italic;
        }
        .wp-fig-del {
          position: absolute;
          top: 14px;
          right: 14px;
          background: rgba(15, 23, 42, 0.85);
          color: #FFFFFF;
          border: none;
          border-radius: 4px;
          padding: 4px 8px;
          font-size: 11px;
          font-family: Inter, system-ui, sans-serif;
          cursor: pointer;
        }
        .wp-fig-del:hover {
          background: #DC2626;
        }
        /* Modales internos (reemplazan window.prompt bloqueado por sandbox) */
        .wp-modal-backdrop {
          display: none;
          position: absolute;
          inset: 0;
          background: rgba(15, 23, 42, 0.55);
          z-index: 100;
          align-items: center;
          justify-content: center;
          padding: 16px;
        }
        .wp-modal-backdrop.is-open {
          display: flex;
        }
        .wp-modal {
          background: #FFFFFF;
          border-radius: 8px;
          width: 100%;
          max-width: 440px;
          padding: 18px 20px;
          box-shadow: 0 20px 35px rgba(15, 23, 42, 0.25);
          border: 1px solid #CBD5E1;
        }
        .wp-modal h4 {
          margin: 0 0 12px 0;
          font-size: 15px;
          color: #0F172A;
        }
        .wp-modal label {
          display: block;
          font-size: 12px;
          font-weight: 600;
          color: #334155;
          margin: 10px 0 4px 0;
        }
        .wp-modal input[type="text"],
        .wp-modal input[type="url"],
        .wp-modal input[type="file"] {
          width: 100%;
          padding: 8px 10px;
          border: 1px solid #CBD5E1;
          border-radius: 5px;
          font-size: 13px;
        }
        .wp-modal-actions {
          display: flex;
          justify-content: flex-end;
          gap: 8px;
          margin-top: 16px;
        }
        .wp-modal-cancel {
          padding: 7px 14px;
          border: 1px solid #CBD5E1;
          background: #F8FAFC;
          color: #334155;
          border-radius: 5px;
          cursor: pointer;
          font-size: 13px;
        }
        .wp-modal-ok {
          padding: 7px 16px;
          border: none;
          background: #1D4ED8;
          color: #FFFFFF;
          font-weight: 600;
          border-radius: 5px;
          cursor: pointer;
          font-size: 13px;
        }
        .wp-modal-ok:disabled {
          background: #94A3B8;
          cursor: not-allowed;
        }
        .wp-modal-msg {
          font-size: 12px;
          margin-top: 8px;
          font-weight: 600;
        }
        .wp-footer-bar {
          padding: 10px 14px;
          background: #F8FAFC;
          border-top: 1px solid #CBD5E1;
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          justify-content: space-between;
          gap: 10px;
          flex-shrink: 0;
        }
        .wp-submit-btn {
          background: #1D4ED8;
          color: #FFFFFF;
          border: none;
          border-radius: 6px;
          padding: 9px 18px;
          font-size: 13.5px;
          font-weight: 700;
          cursor: pointer;
          transition: background 0.15s;
        }
        .wp-submit-btn:hover {
          background: #1E40AF;
        }
        .wp-submit-btn:disabled {
          background: #94A3B8;
          cursor: not-allowed;
        }
        .wp-feedback {
          font-size: 13px;
          font-weight: 600;
          flex: 1;
        }
        .wp-feedback.ok {
          color: #166534;
        }
        .wp-feedback.err {
          color: #B91C1C;
        }
        .wp-x-link {
          display: inline-block;
          margin-left: 10px;
          background: #0F172A;
          color: #FFFFFF !important;
          text-decoration: none;
          padding: 5px 10px;
          border-radius: 5px;
          font-size: 12px;
        }
      </style>
    </head>
    <body>
      <div class="wp-box">
        <div class="wp-toolbar">
          <button type="button" id="btn-fmt-bold" class="wp-btn" style="font-weight:700;" data-cmd="bold">
            B · Negrita
          </button>
          <button type="button" id="btn-fmt-italic" class="wp-btn" style="font-style:italic;" data-cmd="italic">
            I · Cursiva
          </button>
          <button type="button" id="btn-fmt-underline" class="wp-btn" style="text-decoration:underline;" data-cmd="underline">
            U · Subrayar
          </button>
          <span class="wp-sep"></span>
          <button type="button" id="btn-fmt-h2" class="wp-btn" style="font-weight:600;" data-cmd="h2">
            H2 · Subtítulo
          </button>
          <button type="button" id="btn-fmt-quote" class="wp-btn" data-cmd="quote">
            “ ” Cita destacada
          </button>
          <button type="button" id="btn-fmt-link" class="wp-btn" data-cmd="link">
            🔗 Enlace
          </button>
          <button type="button" id="btn-fmt-clear" class="wp-btn-clear-fmt" data-cmd="clear" title="Quitar formato">
            Tx · Quitar formato
          </button>
          <span class="wp-sep"></span>
          <button type="button" id="btn-open-img-modal" class="wp-btn-img">
            🖼️ Insertar imagen con pie de foto
          </button>
        </div>

        <div id="__EDITOR_ID__" class="wp-content" contenteditable="true">__HTML_VIVO__</div>

        <div class="wp-footer-bar">
          <button type="button" id="wp-btn-publish" class="wp-submit-btn">
            __BTN_TEXT__
          </button>
          <div id="wp-publish-feedback" class="wp-feedback"></div>
        </div>

        <!-- Modal interno para insertar imagen intercalada + pie de foto -->
        <div id="wp-modal-img" class="wp-modal-backdrop">
          <div class="wp-modal">
            <h4>🖼️ Insertar imagen intercalada en la noticia</h4>
            <label for="wp-img-file-input">1. Selecciona una imagen (JPG, PNG o WebP)</label>
            <input type="file" id="wp-img-file-input" accept="image/png,image/jpeg,image/webp" />

            <label for="wp-img-url-input">O pega la URL directa de una imagen</label>
            <input type="url" id="wp-img-url-input" placeholder="https://..." />

            <label for="wp-img-caption-input">2. Pie de foto o crédito (aparecerá debajo de la foto)</label>
            <input type="text" id="wp-img-caption-input" placeholder="Ej. Vista general del encuentro en Caracas. Foto: Cortesía" />

            <div id="wp-modal-img-msg" class="wp-modal-msg"></div>

            <div class="wp-modal-actions">
              <button type="button" id="wp-modal-img-cancel" class="wp-modal-cancel">Cancelar</button>
              <button type="button" id="wp-modal-img-confirm" class="wp-modal-ok">Insertar imagen</button>
            </div>
          </div>
        </div>

        <!-- Modal interno para insertar enlace -->
        <div id="wp-modal-link" class="wp-modal-backdrop">
          <div class="wp-modal">
            <h4>🔗 Insertar enlace en el texto</h4>
            <label for="wp-link-url-input">URL de destino (https://...)</label>
            <input type="url" id="wp-link-url-input" placeholder="https://ejemplo.com/noticia" />

            <div id="wp-modal-link-msg" class="wp-modal-msg" style="color:#B91C1C;"></div>

            <div class="wp-modal-actions">
              <button type="button" id="wp-modal-link-cancel" class="wp-modal-cancel">Cancelar</button>
              <button type="button" id="wp-modal-link-confirm" class="wp-modal-ok">Aplicar enlace</button>
            </div>
          </div>
        </div>
      </div>

      <script>
        (function() {
          const editor = document.getElementById("__EDITOR_ID__");
          const btnPublish = document.getElementById("wp-btn-publish");
          const feedbackEl = document.getElementById("wp-publish-feedback");

          // Elementos modal imagen
          const modalImg = document.getElementById("wp-modal-img");
          const btnOpenImg = document.getElementById("btn-open-img-modal");
          const imgFileInput = document.getElementById("wp-img-file-input");
          const imgUrlInput = document.getElementById("wp-img-url-input");
          const imgCaptionInput = document.getElementById("wp-img-caption-input");
          const imgModalMsg = document.getElementById("wp-modal-img-msg");
          const imgModalCancel = document.getElementById("wp-modal-img-cancel");
          const imgModalConfirm = document.getElementById("wp-modal-img-confirm");

          // Elementos modal enlace
          const modalLink = document.getElementById("wp-modal-link");
          const linkUrlInput = document.getElementById("wp-link-url-input");
          const linkModalMsg = document.getElementById("wp-modal-link-msg");
          const linkModalCancel = document.getElementById("wp-modal-link-cancel");
          const linkModalConfirm = document.getElementById("wp-modal-link-confirm");

          const SUPABASE_URL = __SUPABASE_URL__;
          const SUPABASE_KEY = __SUPABASE_KEY__;
          const BUCKET = __BUCKET__;
          const PORTAL_URL = __PORTAL_URL__;
          const METADATOS = __METADATOS__;
          const ES_EDICION = __ES_EDICION__;
          const ART_ID = __ART_ID__;

          let rangoGuardado = null;

          function asegurarParrafoEditable() {
            if (!editor.innerHTML || editor.innerHTML.trim() === "") {
              editor.innerHTML = "<p><br></p>";
            }
            const ultimo = editor.lastElementChild;
            if (!ultimo || ultimo.tagName === "FIGURE") {
              const p = document.createElement("p");
              p.innerHTML = "<br>";
              editor.appendChild(p);
            }
          }

          function adjuntarBotonesEliminarFiguras() {
            const figuras = editor.querySelectorAll("figure");
            figuras.forEach(function(fig) {
              if (!fig.querySelector(".wp-fig-del")) {
                const delBtn = document.createElement("button");
                delBtn.type = "button";
                delBtn.className = "wp-fig-del";
                delBtn.textContent = "✕ Quitar foto";
                delBtn.addEventListener("click", function(ev) {
                  ev.preventDefault();
                  ev.stopPropagation();
                  fig.remove();
                  asegurarParrafoEditable();
                });
                fig.appendChild(delBtn);
              }
            });
          }

          function obtenerElementoAncestro(tagNames) {
            const sel = window.getSelection();
            if (!sel || sel.rangeCount === 0) return null;
            let nodo = sel.getRangeAt(0).commonAncestorContainer;
            if (nodo.nodeType === Node.TEXT_NODE) nodo = nodo.parentNode;
            while (nodo && nodo !== editor) {
              if (nodo.tagName && tagNames.includes(nodo.tagName.toUpperCase())) {
                return nodo;
              }
              nodo = nodo.parentNode;
            }
            return null;
          }

          function obtenerBloqueRaizCursor(sel) {
            if (!sel || sel.rangeCount === 0) return null;
            let nodo = sel.getRangeAt(0).commonAncestorContainer;
            if (nodo.nodeType === Node.TEXT_NODE) nodo = nodo.parentNode;
            while (nodo && nodo !== editor && nodo.parentNode !== editor) {
              nodo = nodo.parentNode;
            }
            return (nodo && nodo !== editor && nodo.parentNode === editor) ? nodo : null;
          }

          function actualizarEstadoBotones() {
            const bBold = document.getElementById("btn-fmt-bold");
            const bItalic = document.getElementById("btn-fmt-italic");
            const bUnder = document.getElementById("btn-fmt-underline");
            const bH2 = document.getElementById("btn-fmt-h2");
            const bQuote = document.getElementById("btn-fmt-quote");
            const bLink = document.getElementById("btn-fmt-link");

            try {
              if (bBold) bBold.classList.toggle("is-active", document.queryCommandState("bold") || Boolean(obtenerElementoAncestro(["STRONG", "B"])));
              if (bItalic) bItalic.classList.toggle("is-active", document.queryCommandState("italic") || Boolean(obtenerElementoAncestro(["EM", "I"])));
              if (bUnder) bUnder.classList.toggle("is-active", document.queryCommandState("underline") || Boolean(obtenerElementoAncestro(["U"])));
            } catch (e) {}

            if (bH2) bH2.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["H2"])));
            if (bQuote) bQuote.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["BLOCKQUOTE"])));
            if (bLink) bLink.classList.toggle("is-active", Boolean(obtenerElementoAncestro(["A"])));
          }

          function guardarRango() {
            const sel = window.getSelection();
            if (sel && sel.rangeCount > 0) {
              const range = sel.getRangeAt(0);
              if (editor.contains(range.commonAncestorContainer)) {
                rangoGuardado = range.cloneRange();
              }
            }
            actualizarEstadoBotones();
          }

          editor.addEventListener("mouseup", guardarRango);
          editor.addEventListener("keyup", guardarRango);
          editor.addEventListener("focus", actualizarEstadoBotones);

          function restaurarRango() {
            editor.focus();
            const sel = window.getSelection();
            if (rangoGuardado && sel) {
              sel.removeAllRanges();
              sel.addRange(rangoGuardado);
            }
            return sel;
          }

          function reemplazarTagBloque(bloqueEl, nuevoTag) {
            if (!bloqueEl || !editor.contains(bloqueEl)) return;
            const nuevoEl = document.createElement(nuevoTag);
            nuevoEl.innerHTML = bloqueEl.innerHTML || "<br>";
            bloqueEl.parentNode.replaceChild(nuevoEl, bloqueEl);

            const sel = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(nuevoEl);
            range.collapse(false);
            if (sel) {
              sel.removeAllRanges();
              sel.addRange(range);
            }
          }

          function envolverSeleccionInline(tagName, attrs) {
            const sel = window.getSelection();
            if (!sel || sel.rangeCount === 0) return;
            const range = sel.getRangeAt(0);
            if (range.collapsed) return;

            const wrapper = document.createElement(tagName);
            if (attrs) {
              Object.keys(attrs).forEach(function(k) {
                wrapper.setAttribute(k, attrs[k]);
              });
            }
            const contenido = range.extractContents();
            wrapper.appendChild(contenido);
            range.insertNode(wrapper);

            const nuevoRango = document.createRange();
            nuevoRango.selectNodeContents(wrapper);
            sel.removeAllRanges();
            sel.addRange(nuevoRango);
          }

          function ejecutarComandoFormato(accion) {
            const sel = restaurarRango();
            if (!sel || sel.rangeCount === 0) return;

            if (accion === "bold") {
              const ok = document.execCommand("bold", false, null);
              if (!ok && !sel.getRangeAt(0).collapsed) envolverSeleccionInline("strong");
            } else if (accion === "italic") {
              const ok = document.execCommand("italic", false, null);
              if (!ok && !sel.getRangeAt(0).collapsed) envolverSeleccionInline("em");
            } else if (accion === "underline") {
              const ok = document.execCommand("underline", false, null);
              if (!ok && !sel.getRangeAt(0).collapsed) envolverSeleccionInline("u");
            } else if (accion === "h2") {
              const h2Actual = obtenerElementoAncestro(["H2"]);
              if (h2Actual) {
                reemplazarTagBloque(h2Actual, "p");
              } else {
                const bloque = obtenerBloqueRaizCursor(sel);
                if (bloque && bloque.tagName !== "FIGURE") {
                  reemplazarTagBloque(bloque, "h2");
                } else {
                  document.execCommand("formatBlock", false, "H2");
                }
              }
            } else if (accion === "quote") {
              const quoteActual = obtenerElementoAncestro(["BLOCKQUOTE"]);
              if (quoteActual) {
                reemplazarTagBloque(quoteActual, "p");
              } else {
                const bloque = obtenerBloqueRaizCursor(sel);
                if (bloque && bloque.tagName !== "FIGURE") {
                  reemplazarTagBloque(bloque, "blockquote");
                } else {
                  document.execCommand("formatBlock", false, "BLOCKQUOTE");
                }
              }
            } else if (accion === "link") {
              const enlaceActual = obtenerElementoAncestro(["A"]);
              if (enlaceActual) {
                const texto = document.createTextNode(enlaceActual.textContent);
                enlaceActual.parentNode.replaceChild(texto, enlaceActual);
              } else {
                linkUrlInput.value = "https://";
                linkModalMsg.textContent = "";
                modalLink.classList.add("is-open");
                setTimeout(function() { linkUrlInput.focus(); linkUrlInput.select(); }, 30);
                return;
              }
            } else if (accion === "clear") {
              document.execCommand("removeFormat", false, null);
              document.execCommand("unlink", false, null);
              const bloqueEspecial = obtenerElementoAncestro(["H2", "BLOCKQUOTE"]);
              if (bloqueEspecial) {
                reemplazarTagBloque(bloqueEspecial, "p");
              }
            }

            guardarRango();
          }

          // Enlazar eventos de botones de formato con mousedown (preserva la selección del texto)
          document.querySelectorAll("[data-cmd]").forEach(function(btn) {
            btn.addEventListener("mousedown", function(e) {
              e.preventDefault();
              ejecutarComandoFormato(btn.getAttribute("data-cmd"));
            });
          });

          // Eventos modal Enlace
          linkModalCancel.addEventListener("click", function() {
            modalLink.classList.remove("is-open");
          });

          linkModalConfirm.addEventListener("click", function() {
            const url = (linkUrlInput.value || "").trim();
            if (!url || url === "https://") {
              linkModalMsg.textContent = "Escribe una URL válida.";
              return;
            }
            modalLink.classList.remove("is-open");
            const sel = restaurarRango();
            if (sel && sel.rangeCount > 0) {
              if (sel.getRangeAt(0).collapsed) {
                const a = document.createElement("a");
                a.href = url;
                a.target = "_blank";
                a.textContent = url;
                sel.getRangeAt(0).insertNode(a);
              } else {
                const ok = document.execCommand("createLink", false, url);
                if (!ok) envolverSeleccionInline("a", { href: url, target: "_blank" });
              }
            }
            guardarRango();
          });

          // Eventos modal Imagen intercalada + Pie de foto
          btnOpenImg.addEventListener("mousedown", function(e) {
            e.preventDefault();
            guardarRango();
            imgFileInput.value = "";
            imgUrlInput.value = "";
            imgCaptionInput.value = "";
            imgModalMsg.textContent = "";
            modalImg.classList.add("is-open");
          });

          imgModalCancel.addEventListener("click", function() {
            modalImg.classList.remove("is-open");
          });

          function insertarFigureEnCursor(url, pie) {
            const fig = document.createElement("figure");
            fig.setAttribute("contenteditable", "false");
            fig.setAttribute("data-foto-url", url);
            fig.setAttribute("data-foto-pie", pie);

            const img = document.createElement("img");
            img.src = url;
            img.alt = pie || "Imagen de la noticia";
            fig.appendChild(img);

            const cap = document.createElement("figcaption");
            cap.textContent = pie || "Imagen intercalada";
            fig.appendChild(cap);

            const pDespues = document.createElement("p");
            pDespues.innerHTML = "<br>";

            const sel = restaurarRango();
            const nodoRaiz = obtenerBloqueRaizCursor(sel);
            if (nodoRaiz) {
              editor.insertBefore(fig, nodoRaiz.nextSibling);
              editor.insertBefore(pDespues, fig.nextSibling);
            } else {
              editor.appendChild(fig);
              editor.appendChild(pDespues);
            }

            adjuntarBotonesEliminarFiguras();

            const nuevoRango = document.createRange();
            nuevoRango.selectNodeContents(pDespues);
            nuevoRango.collapse(true);
            if (sel) {
              sel.removeAllRanges();
              sel.addRange(nuevoRango);
            }
            guardarRango();
          }

          imgModalConfirm.addEventListener("click", async function() {
            const file = imgFileInput.files && imgFileInput.files[0];
            const manualUrl = (imgUrlInput.value || "").trim();
            const pie = (imgCaptionInput.value || "").trim();

            if (!file && !manualUrl) {
              imgModalMsg.style.color = "#B91C1C";
              imgModalMsg.textContent = "Selecciona un archivo de imagen o pega una URL.";
              return;
            }

            if (file) {
              imgModalConfirm.disabled = true;
              imgModalMsg.style.color = "#1D4ED8";
              imgModalMsg.textContent = "⏳ Subiendo imagen a Supabase...";
              try {
                const ext = (file.name.split(".").pop() || "jpg").toLowerCase();
                const ahora = new Date();
                const ym = ahora.getUTCFullYear() + "/" + String(ahora.getUTCMonth() + 1).padStart(2, "0");
                const rand = Math.random().toString(36).substring(2, 12) + Date.now().toString(36);
                const ruta = "el-metropolitano/" + ym + "/" + rand + "." + ext;

                const uploadUrl = SUPABASE_URL + "/storage/v1/object/" + BUCKET + "/" + ruta;
                const resp = await fetch(uploadUrl, {
                  method: "POST",
                  headers: {
                    "apikey": SUPABASE_KEY,
                    "Authorization": "Bearer " + SUPABASE_KEY,
                    "Content-Type": file.type || "image/jpeg",
                    "x-upsert": "true"
                  },
                  body: file
                });

                if (!resp.ok) {
                  const errTxt = await resp.text();
                  throw new Error(errTxt || ("HTTP " + resp.status));
                }

                const publicUrl = SUPABASE_URL + "/storage/v1/object/public/" + BUCKET + "/" + ruta;
                modalImg.classList.remove("is-open");
                insertarFigureEnCursor(publicUrl, pie);
              } catch (err) {
                imgModalMsg.style.color = "#B91C1C";
                imgModalMsg.textContent = "❌ Error al subir: " + err.message;
              } finally {
                imgModalConfirm.disabled = false;
              }
            } else {
              modalImg.classList.remove("is-open");
              insertarFigureEnCursor(manualUrl, pie);
            }
          });

          function htmlAFormatoMetro(htmlRaw) {
            if (!htmlRaw) return "";
            let txt = htmlRaw;

            txt = txt.replace(/<figure\b[^>]*>[\s\S]*?<\/figure>/gi, function(bloque) {
              const mUrl = bloque.match(/data-foto-url="([^"]+)"/i) || bloque.match(/<img[^>]+src="([^"]+)"/i);
              const url = mUrl ? mUrl[1].trim() : "";
              const mPie = bloque.match(/data-foto-pie="([^"]*)"/i);
              let pie = "";
              if (mPie) {
                pie = mPie[1].trim();
              } else {
                const mCap = bloque.match(/<figcaption[^>]*>([\s\S]*?)<\/figcaption>/i);
                pie = mCap ? mCap[1].replace(/<[^>]+>/g, "").trim() : "";
              }
              if (!url) return "";
              return "\n\n![" + pie + "](" + url + ")\n\n";
            });

            txt = txt.replace(/<a[^>]*href="(.*?)"[^>]*>([\s\S]*?)<\/a>/gi, "[$2]($1)");
            txt = txt.replace(/<strong[^>]*>([\s\S]*?)<\/strong>/gi, "**$1**");
            txt = txt.replace(/<b[^>]*>([\s\S]*?)<\/b>/gi, "**$1**");
            txt = txt.replace(/<em[^>]*>([\s\S]*?)<\/em>/gi, "*$1*");
            txt = txt.replace(/<i[^>]*>([\s\S]*?)<\/i>/gi, "*$1*");
            txt = txt.replace(/<u[^>]*>([\s\S]*?)<\/u>/gi, "<u>$1</u>");
            txt = txt.replace(/<h2[^>]*>([\s\S]*?)<\/h2>/gi, "\n\n## $1\n\n");
            txt = txt.replace(/<blockquote[^>]*>([\s\S]*?)<\/blockquote>/gi, "\n\n> $1\n\n");

            txt = txt.replace(/<br\s*\/?>\s*<br\s*\/?>/gi, "\n\n");
            txt = txt.replace(/<br\s*\/?>/gi, "\n\n");
            txt = txt.replace(/<\/p>\s*<p[^>]*>/gi, "\n\n");
            txt = txt.replace(/<\/div>\s*<div[^>]*>/gi, "\n\n");
            txt = txt.replace(/<p[^>]*>/gi, "");
            txt = txt.replace(/<\/p>/gi, "\n\n");
            txt = txt.replace(/<div[^>]*>/gi, "\n\n");
            txt = txt.replace(/<\/div>/gi, "\n\n");
            txt = txt.replace(/&nbsp;/gi, " ");
            txt = txt.replace(/&amp;/gi, "&");
            txt = txt.replace(/&lt;/gi, "<");
            txt = txt.replace(/&gt;/gi, ">");
            txt = txt.replace(/\n{3,}/g, "\n\n");
            return txt.trim();
          }

          btnPublish.addEventListener("click", async function() {
            feedbackEl.className = "wp-feedback";
            feedbackEl.textContent = "";

            const titulo = (METADATOS.titulo || "").trim();
            const autor = (METADATOS.autor || "").trim();
            const cuerpoLimpio = htmlAFormatoMetro(editor.innerHTML);

            if (!titulo) {
              feedbackEl.className = "wp-feedback err";
              feedbackEl.textContent = "⚠️ Escribe primero el Titular arriba antes de publicar.";
              return;
            }
            if (!autor) {
              feedbackEl.className = "wp-feedback err";
              feedbackEl.textContent = "⚠️ Selecciona o escribe un Autor en la columna derecha.";
              return;
            }
            if (!cuerpoLimpio) {
              feedbackEl.className = "wp-feedback err";
              feedbackEl.textContent = "⚠️ Escribe contenido en el cuerpo de la noticia antes de publicar.";
              return;
            }

            btnPublish.disabled = true;
            feedbackEl.style.color = "#1D4ED8";
            feedbackEl.textContent = "⏳ Guardando en El Metropolitano...";

            const payload = {
              titulo: titulo,
              antetitulo: METADATOS.antetitulo || null,
              bajada: METADATOS.bajada || "",
              cuerpo: cuerpoLimpio,
              seccion: METADATOS.seccion,
              tipo: METADATOS.tipo,
              autor: autor,
              rol_autor: METADATOS.rol_autor || null,
              imagen_url: METADATOS.imagen_url || null,
              audio_url: METADATOS.audio_url || null,
              publicado: Boolean(METADATOS.publicado)
            };

            try {
              let endpoint = SUPABASE_URL + "/rest/v1/articulos";
              let method = "POST";

              if (ES_EDICION && ART_ID !== null && ART_ID !== undefined) {
                endpoint = SUPABASE_URL + "/rest/v1/articulos?id=eq." + encodeURIComponent(ART_ID);
                method = "PATCH";
              }

              const resp = await fetch(endpoint, {
                method: method,
                headers: {
                  "apikey": SUPABASE_KEY,
                  "Authorization": "Bearer " + SUPABASE_KEY,
                  "Content-Type": "application/json",
                  "Prefer": "return=representation"
                },
                body: JSON.stringify(payload)
              });

              if (!resp.ok) {
                const errTxt = await resp.text();
                throw new Error(errTxt || ("HTTP " + resp.status));
              }

              const data = await resp.json();
              const registro = Array.isArray(data) && data.length > 0 ? data[0] : payload;
              const notaId = registro.id || ART_ID || "";
              const urlNota = notaId ? (PORTAL_URL + "/articulo/" + notaId) : PORTAL_URL;
              const tuitTxt = encodeURIComponent("📰 " + titulo + "\n\nLee la nota completa aquí 👇\n" + urlNota + "\n\n#ElMetropolitano");
              const urlX = "https://x.com/intent/tweet?text=" + tuitTxt;

              feedbackEl.className = "wp-feedback ok";
              feedbackEl.innerHTML = "✅ ¡Publicada correctamente!" +
                (payload.publicado
                  ? '<a class="wp-x-link" href="' + urlX + '" target="_blank" rel="noopener noreferrer">𝕏 Compartir en X ↗</a>'
                  : "");

              if (!ES_EDICION) {
                editor.innerHTML = "<p><br></p>";
              }
            } catch (err) {
              feedbackEl.className = "wp-feedback err";
              feedbackEl.textContent = "❌ Error al guardar: " + err.message;
            } finally {
              btnPublish.disabled = false;
            }
          });

          asegurarParrafoEditable();
          adjuntarBotonesEliminarFiguras();
        })();
      </script>
    </body>
    </html>
    """

    componente_html = (
        plantilla_html.replace("__BOX_HEIGHT__", str(altura - 8))
        .replace("__BODY_HEIGHT__", str(alto_cuerpo))
        .replace("__EDITOR_ID__", f"wp-editor-{scope}-{ver}")
        .replace("__HTML_VIVO__", html_vivo)
        .replace("__BTN_TEXT__", texto_boton_principal)
        .replace("__SUPABASE_URL__", supabase_url_js)
        .replace("__SUPABASE_KEY__", supabase_key_js)
        .replace("__BUCKET__", bucket_js)
        .replace("__PORTAL_URL__", portal_url_js)
        .replace("__METADATOS__", meta_js)
        .replace("__ES_EDICION__", es_edicion_js)
        .replace("__ART_ID__", art_id_js)
    )

    components.html(componente_html, height=altura, scrolling=False)


# ==============================================================================
# FORMULARIO UNIFICADO ESTILO WORDPRESS (NUEVA ENTRADA Y EDICIÓN)
# ==============================================================================
def render_formulario_wordpress(articulo_existente: dict | None = None):
    es_edicion = articulo_existente is not None
    art_id = articulo_existente["id"] if es_edicion else "nuevo"
    scope = f"editar_{art_id}" if es_edicion else "nueva_entrada"

    if es_edicion and st.session_state.get("wp_id_cargado") != art_id:
        st.session_state["wp_id_cargado"] = art_id
        st.session_state[f"wp_version_editor_{scope}"] = 0

    col_lienzo, col_inspector = st.columns([7, 3], gap="large")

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
            st.info("Usa el botón azul **Publicar / Actualizar** debajo del cuerpo de la noticia.")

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
            key_url_portada = f"wp_img_url_{scope}"
            if archivo_portada is not None:
                archivo_id = f"{archivo_portada.name}_{archivo_portada.size}"
                if st.session_state.get(f"wp_img_uploaded_{scope}") != archivo_id:
                    with st.spinner("Subiendo imagen destacada..."):
                        url_subida = subir_a_storage(archivo_portada)
                        if url_subida:
                            st.session_state[key_url_portada] = url_subida
                            st.session_state[f"wp_img_uploaded_{scope}"] = archivo_id

            url_portada_manual = st.text_input(
                "O URL de imagen destacada",
                value=url_img_actual,
                key=key_url_portada,
            )
            if url_portada_manual.strip():
                st.image(url_portada_manual.strip(), use_container_width=True)

        with st.container(border=True):
            st.markdown("#### Audio / Episodio de Podcast")
            url_aud_actual = (articulo_existente.get("audio_url") or "") if es_edicion else ""
            archivo_audio = st.file_uploader(
                "Subir archivo de audio",
                type=["mp3", "wav", "ogg", "m4a"],
                key=f"wp_aud_file_{scope}",
            )
            key_url_audio = f"wp_aud_url_{scope}"
            if archivo_audio is not None:
                audio_id = f"{archivo_audio.name}_{archivo_audio.size}"
                if st.session_state.get(f"wp_aud_uploaded_{scope}") != audio_id:
                    with st.spinner("Subiendo episodio de audio..."):
                        url_aud_subida = subir_a_storage(archivo_audio)
                        if url_aud_subida:
                            st.session_state[key_url_audio] = url_aud_subida
                            st.session_state[f"wp_aud_uploaded_{scope}"] = audio_id

            url_audio_manual = st.text_input(
                "O URL del audio",
                value=url_aud_actual,
                key=key_url_audio,
            )
            if url_audio_manual.strip():
                st.audio(url_audio_manual.strip())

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

        metadatos_actuales = {
            "titulo": titulo.strip(),
            "antetitulo": antetitulo.strip() or None,
            "bajada": bajada.strip(),
            "seccion": seccion,
            "tipo": tipo,
            "autor": autor.strip(),
            "rol_autor": rol_autor.strip() or None,
            "imagen_url": url_portada_manual.strip() or None,
            "audio_url": url_audio_manual.strip() or None,
            "publicado": publicado,
        }

        render_editor_wordpress_wysiwyg(
            scope=scope,
            cuerpo_inicial=(articulo_existente.get("cuerpo") or "") if es_edicion else "",
            metadatos_payload=metadatos_actuales,
            es_edicion=es_edicion,
            articulo_id=art_id if es_edicion else None,
        )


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
