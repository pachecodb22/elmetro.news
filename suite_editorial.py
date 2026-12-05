import os
import re
import uuid
import urllib.parse
from datetime import datetime, timezone
import streamlit as st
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
    .wp-preview-box {
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        background: #FFFFFF;
        padding: 20px 24px;
        font-family: Georgia, 'Merriweather', serif;
        color: #111827;
        line-height: 1.75;
        font-size: 15.5px;
    }
    .wp-preview-box h2 {
        font-family: Inter, system-ui, sans-serif;
        font-size: 1.35rem;
        font-weight: 800;
        color: #0F172A;
        margin: 1.1em 0 0.45em 0;
    }
    .wp-preview-box blockquote {
        border-left: 4px solid #1D4ED8;
        background: #F8FAFC;
        padding: 10px 14px;
        margin: 1em 0;
        font-style: italic;
        color: #1E293B;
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
# EDITOR NATIVO CON BARRA DE HERRAMIENTAS 100% FUNCIONAL (SIN IFRAME)
# ==============================================================================
def preparar_cuerpo_para_supabase(texto_cuerpo: str) -> str:
    return MARCADOR_FOTO_RE.sub(r"![\2](\1)", texto_cuerpo or "")


def _agregar_bloque_cuerpo(key_cuerpo: str, fragmento: str):
    actual = (st.session_state.get(key_cuerpo) or "").rstrip()
    if actual:
        st.session_state[key_cuerpo] = f"{actual}\n\n{fragmento}\n\n"
    else:
        st.session_state[key_cuerpo] = f"{fragmento}\n\n"


def _limpiar_cuerpo_callback(key_cuerpo: str):
    st.session_state[key_cuerpo] = ""


def render_editor_nativo_wordpress(key_cuerpo: str, scope: str):
    """
    Barra de herramientas y área de redacción 100% nativas de Streamlit.
    Funciona en todos los navegadores y en Streamlit Cloud sin bloqueos de iframe.
    """
    st.session_state.setdefault(key_cuerpo, "")

    c_lbl, c_clr = st.columns([4, 1])
    with c_lbl:
        st.markdown("**Cuerpo de la noticia**")
    with c_clr:
        st.button(
            "🗑️ Limpiar cuerpo",
            key=f"wp_clear_{scope}",
            on_click=_limpiar_cuerpo_callback,
            args=(key_cuerpo,),
            use_container_width=True,
        )

    # Barra de formato e inserción con popovers interactivos (cero window.prompt)
    b1, b2, b3, b4, b5, b6, b7 = st.columns([1.1, 1.1, 1.2, 1.3, 1.4, 1.2, 1.7])

    with b1:
        with st.popover("**B** Negrita", use_container_width=True):
            txt_b = st.text_input("Texto en negrita", key=f"pop_b_{scope}", placeholder="Ej. Última hora")
            if st.button("Insertar negrita", key=f"btn_ins_b_{scope}", type="primary", use_container_width=True):
                if txt_b.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"**{txt_b.strip()}**")
                    st.rerun()

    with b2:
        with st.popover("*I* Cursiva", use_container_width=True):
            txt_i = st.text_input("Texto en cursiva", key=f"pop_i_{scope}", placeholder="Ej. El Metropolitano")
            if st.button("Insertar cursiva", key=f"btn_ins_i_{scope}", type="primary", use_container_width=True):
                if txt_i.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"*{txt_i.strip()}*")
                    st.rerun()

    with b3:
        with st.popover("U Subrayar", use_container_width=True):
            txt_u = st.text_input("Texto subrayado", key=f"pop_u_{scope}", placeholder="Texto a subrayar")
            if st.button("Insertar subrayado", key=f"btn_ins_u_{scope}", type="primary", use_container_width=True):
                if txt_u.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"<u>{txt_u.strip()}</u>")
                    st.rerun()

    with b4:
        with st.popover("H2 Subtítulo", use_container_width=True):
            txt_h2 = st.text_input("Subtítulo de sección", key=f"pop_h2_{scope}", placeholder="Ej. Reacciones oficiales")
            if st.button("Insertar subtítulo", key=f"btn_ins_h2_{scope}", type="primary", use_container_width=True):
                if txt_h2.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"## {txt_h2.strip()}")
                    st.rerun()

    with b5:
        with st.popover("“ ” Cita", use_container_width=True):
            txt_q = st.text_area("Cita destacada", key=f"pop_q_{scope}", height=80, placeholder="Escribe la declaración textual...")
            if st.button("Insertar cita", key=f"btn_ins_q_{scope}", type="primary", use_container_width=True):
                if txt_q.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"> {txt_q.strip()}")
                    st.rerun()

    with b6:
        with st.popover("🔗 Enlace", use_container_width=True):
            lnk_txt = st.text_input("Texto visible del enlace", key=f"pop_ltxt_{scope}", placeholder="Ej. consulta el informe aquí")
            lnk_url = st.text_input("URL (https://...)", key=f"pop_lurl_{scope}", placeholder="https://...")
            if st.button("Insertar enlace", key=f"btn_ins_l_{scope}", type="primary", use_container_width=True):
                if lnk_txt.strip() and lnk_url.strip():
                    _agregar_bloque_cuerpo(key_cuerpo, f"[{lnk_txt.strip()}]({lnk_url.strip()})")
                    st.rerun()

    with b7:
        with st.popover("🖼️ Imagen", use_container_width=True):
            st.caption("Sube una foto o pega su enlace para intercalarla en la noticia:")
            foto_file = st.file_uploader(
                "Archivo de imagen",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"pop_fimg_{scope}",
            )
            foto_url_manual = st.text_input(
                "O pega la URL directa",
                key=f"pop_furl_{scope}",
                placeholder="https://...",
            )
            foto_pie = st.text_input(
                "Pie de foto o crédito (opcional)",
                key=f"pop_fpie_{scope}",
                placeholder="Ej. Foto: Cortesía / Archivo",
            )
            if st.button("Insertar imagen en el cuerpo", key=f"btn_ins_img_{scope}", type="primary", use_container_width=True):
                url_final_foto = ""
                if foto_file is not None:
                    with st.spinner("Subiendo imagen..."):
                        url_final_foto = subir_a_storage(foto_file)
                elif foto_url_manual.strip():
                    url_final_foto = foto_url_manual.strip()

                if url_final_foto:
                    _agregar_bloque_cuerpo(key_cuerpo, f"![{foto_pie.strip()}]({url_final_foto})")
                    st.rerun()
                else:
                    st.warning("Sube un archivo o pega una URL válida primero.")

    st.caption(
        "Tip: También puedes escribir formato directo en el texto: `**negrita**`, `*cursiva*`, `## Subtítulo`, `> Cita` o `[texto](https://...)`."
    )

    tab_redactar, tab_vista_previa = st.tabs(["✍️ Redactar noticia", "👁️ Vista previa como se verá publicada"])

    with tab_redactar:
        st.text_area(
            "Contenido de la noticia",
            key=key_cuerpo,
            height=430,
            label_visibility="collapsed",
            placeholder="Escribe aquí los párrafos de la noticia separados por una línea en blanco...",
        )

    with tab_vista_previa:
        contenido_actual = (st.session_state.get(key_cuerpo) or "").strip()
        if not contenido_actual:
            st.info("Aún no has escrito contenido en el cuerpo de la noticia.")
        else:
            with st.container(border=True):
                st.markdown(preparar_cuerpo_para_supabase(contenido_actual), unsafe_allow_html=True)


# ==============================================================================
# FORMULARIO UNIFICADO ESTILO WORDPRESS (NUEVA ENTRADA Y EDICIÓN)
# ==============================================================================
def render_formulario_wordpress(articulo_existente: dict | None = None):
    es_edicion = articulo_existente is not None
    art_id = articulo_existente["id"] if es_edicion else "nuevo"
    scope = f"editar_{art_id}" if es_edicion else "nueva_entrada"
    key_cuerpo = f"wp_cuerpo_{scope}"

    if es_edicion:
        if st.session_state.get("wp_id_cargado") != art_id:
            st.session_state["wp_id_cargado"] = art_id
            st.session_state[key_cuerpo] = preparar_cuerpo_para_supabase(
                articulo_existente.get("cuerpo") or ""
            )
    else:
        st.session_state.setdefault(key_cuerpo, "")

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

        render_editor_nativo_wordpress(key_cuerpo=key_cuerpo, scope=scope)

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

            texto_boton = (
                "💾 Actualizar entrada"
                if es_edicion
                else ("🚀 Publicar entrada" if publicado else "📝 Guardar borrador")
            )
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
        cuerpo_limpio = preparar_cuerpo_para_supabase(
            st.session_state.get(key_cuerpo, "")
        ).strip()

        if not titulo.strip():
            alerta_superior.warning("⚠️ Añade un **Titular** antes de publicar o guardar la entrada.")
        elif not autor.strip():
            alerta_superior.warning("⚠️ Selecciona o escribe un **Autor** para la entrada.")
        elif not cuerpo_limpio:
            alerta_superior.warning("⚠️ El **Cuerpo de la noticia** no puede estar vacío.")
        else:
            with st.spinner("Guardando entrada en El Metropolitano..."):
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
                        st.session_state["wp_flash_msg"] = "✅ Entrada publicada/guardada correctamente en El Metropolitano."
                        if publicado:
                            st.session_state["wp_articulo_difundir"] = art_creado
                        st.session_state[key_cuerpo] = ""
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
