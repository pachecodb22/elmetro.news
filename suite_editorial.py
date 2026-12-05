import os
import re
import uuid
from datetime import datetime, timezone
import streamlit as st
from supabase import create_client, Client

st.set_page_config(
    page_title="Suite Editorial — El Metropolitano",
    page_icon="📰",
    layout="wide",
)

# ==============================================================================
# CONFIGURACIÓN DE SUPABASE
# ==============================================================================
SUPABASE_URL = st.secrets.get("SUPABASE_URL", os.getenv("SUPABASE_URL", "https://ozebjrugyqamizxkhxzy.supabase.co"))
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", os.getenv("SUPABASE_KEY", "PEGA_AQUI_TU_SUPABASE_KEY"))
BUCKET_MULTIMEDIA = "multimedia"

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

MARCADOR_FOTO_RE = re.compile(r"\[\[FOTO_METRO\|(.*?)\|(.*?)\]\]")


@st.cache_resource
def obtener_cliente_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ==============================================================================
# STORAGE Y BASE DE DATOS (SUPABASE)
# ==============================================================================
def subir_a_storage(archivo) -> str:
    """Sube un archivo (imagen o audio) al bucket público 'multimedia' y devuelve su URL pública."""
    if archivo is None:
        return ""
    try:
        supabase = obtener_cliente_supabase()
        nombre_original = archivo.name or "archivo"
        extension = os.path.splitext(nombre_original)[1].lower()
        if not extension:
            mime = (archivo.type or "").lower()
            extension = ".jpg" if "jpeg" in mime else (".png" if "png" in mime else ".bin")

        ruta_storage = f"el-metropolitano/{datetime.now(timezone.utc).strftime('%Y/%m')}/{uuid.uuid4().hex}{extension}"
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


def guardar_articulo(payload: dict) -> bool:
    try:
        supabase = obtener_cliente_supabase()
        supabase.table("articulos").insert(payload).execute()
        return True
    except Exception as exc:
        st.error(f"Error al guardar la noticia en Supabase: {exc}")
        return False


def actualizar_articulo(articulo_id, payload: dict) -> bool:
    try:
        supabase = obtener_cliente_supabase()
        supabase.table("articulos").update(payload).eq("id", articulo_id).execute()
        return True
    except Exception as exc:
        st.error(f"Error al actualizar la noticia en Supabase: {exc}")
        return False


def eliminar_articulo(articulo_id) -> bool:
    try:
        supabase = obtener_cliente_supabase()
        supabase.table("articulos").delete().eq("id", articulo_id).execute()
        return True
    except Exception as exc:
        st.error(f"Error al eliminar la noticia en Supabase: {exc}")
        return False


# ==============================================================================
# AUTORES PREDETERMINADOS + NUEVO AUTOR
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


def selector_autor_con_nuevo(etiqueta: str, autor_actual: str = "", scope: str = "red") -> str:
    lista = obtener_lista_autores(st.session_state.get("articulos_cache", []))
    opcion_nuevo = "➕ Agregar nuevo autor..."
    opciones = lista + [opcion_nuevo]

    autor_limpio = (autor_actual or "").strip()
    key_select = f"autor_select_{scope}"
    key_nuevo = f"nuevo_autor_input_{scope}"
    key_init = f"autor_init_{scope}"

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

    seleccion = st.selectbox(etiqueta, options=opciones, key=key_select)

    if seleccion == opcion_nuevo:
        nombre_nuevo = st.text_input(
            "Nombre del nuevo autor",
            placeholder="Ej. Nombre y Apellido",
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
# FORMATO E IMÁGENES INTERCALADAS SIN CÓDIGO PARA EL EDITOR
# ==============================================================================
def _cb_formato_texto(key_cuerpo: str, estilo: str):
    actual = (st.session_state.get(key_cuerpo) or "").rstrip()
    if estilo == "negrita":
        agregado = "**texto destacado**"
        st.session_state[key_cuerpo] = f"{actual} {agregado}".strip() if actual else agregado
    elif estilo == "cursiva":
        agregado = "*texto en cursiva*"
        st.session_state[key_cuerpo] = f"{actual} {agregado}".strip() if actual else agregado
    elif estilo == "subrayado":
        agregado = "<u>texto subrayado</u>"
        st.session_state[key_cuerpo] = f"{actual} {agregado}".strip() if actual else agregado
    elif estilo == "subtitulo":
        agregado = "## Subtítulo"
        st.session_state[key_cuerpo] = f"{actual}\n\n{agregado}\n\n" if actual else f"{agregado}\n\n"
    elif estilo == "cita":
        agregado = "> Cita textual"
        st.session_state[key_cuerpo] = f"{actual}\n\n{agregado}\n\n" if actual else f"{agregado}\n\n"


def _cb_insertar_foto_intercalada(key_cuerpo: str, key_url: str, key_pie: str, key_pos: str):
    url = (st.session_state.get(key_url) or "").strip()
    pie = (st.session_state.get(key_pie) or "").strip()
    if not url:
        return

    marcador = f"[[FOTO_METRO|{url}|{pie}]]"
    actual = st.session_state.get(key_cuerpo) or ""
    bloques = [b.strip() for b in actual.split("\n\n") if b.strip()]
    idx = st.session_state.get(key_pos, -1)

    if not bloques:
        st.session_state[key_cuerpo] = f"{marcador}\n\n"
    elif isinstance(idx, int) and 0 <= idx < len(bloques):
        bloques.insert(idx + 1, marcador)
        st.session_state[key_cuerpo] = "\n\n".join(bloques) + "\n\n"
    else:
        st.session_state[key_cuerpo] = f"{actual.rstrip()}\n\n{marcador}\n\n"

    st.session_state[key_url] = ""
    st.session_state[key_pie] = ""


def preparar_cuerpo_para_supabase(texto_cuerpo: str) -> str:
    """Convierte los marcadores internos al formato estándar ![pie](url)."""
    return MARCADOR_FOTO_RE.sub(r"![\2](\1)", texto_cuerpo or "")


def normalizar_cuerpo_para_editor(texto_cuerpo: str) -> str:
    """Convierte ![pie](url) en marcador interno para no exponer sintaxis técnica al editor."""
    return re.sub(r"!\[(.*?)\]\((https?://[^\s)]+)\)", r"[[FOTO_METRO|\2|\1]]", texto_cuerpo or "")


def mostrar_vista_previa_nota(texto_cuerpo: str):
    st.markdown("#### 👀 Vista previa de lectura")
    bloques = [b.strip() for b in (texto_cuerpo or "").split("\n\n") if b.strip()]
    if not bloques:
        st.caption("Aquí verás cómo quedará la nota con sus subtítulos, citas y fotografías.")
        return

    with st.container(border=True):
        for bloque in bloques:
            m_interna = MARCADOR_FOTO_RE.fullmatch(bloque)
            m_md = re.fullmatch(r"!\[(.*?)\]\((https?://[^\s)]+)\)", bloque)
            if m_interna:
                url_f, pie_f = m_interna.groups()
                st.image(url_f, caption=pie_f or None, use_container_width=True)
            elif m_md:
                pie_f, url_f = m_md.groups()
                st.image(url_f, caption=pie_f or None, use_container_width=True)
            elif bloque.startswith("## "):
                st.markdown(f"### {bloque[3:]}")
            elif bloque.startswith("> "):
                st.info(bloque[2:])
            else:
                st.markdown(bloque, unsafe_allow_html=True)


def render_editor_con_formato_y_fotos(key_cuerpo: str, scope: str):
    st.session_state.setdefault(key_cuerpo, "")

    st.caption("Formato del texto")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.button(
            "Negrita",
            key=f"fmt_b_{scope}",
            use_container_width=True,
            on_click=_cb_formato_texto,
            args=(key_cuerpo, "negrita"),
        )
    with c2:
        st.button(
            "Cursiva",
            key=f"fmt_i_{scope}",
            use_container_width=True,
            on_click=_cb_formato_texto,
            args=(key_cuerpo, "cursiva"),
        )
    with c3:
        st.button(
            "Subrayar",
            key=f"fmt_u_{scope}",
            use_container_width=True,
            on_click=_cb_formato_texto,
            args=(key_cuerpo, "subrayado"),
        )
    with c4:
        st.button(
            "Subtítulo",
            key=f"fmt_h_{scope}",
            use_container_width=True,
            on_click=_cb_formato_texto,
            args=(key_cuerpo, "subtitulo"),
        )
    with c5:
        st.button(
            "Cita",
            key=f"fmt_q_{scope}",
            use_container_width=True,
            on_click=_cb_formato_texto,
            args=(key_cuerpo, "cita"),
        )

    key_url = f"url_foto_int_{scope}"
    key_pie = f"pie_foto_int_{scope}"
    key_pos = f"pos_foto_int_{scope}"
    key_huella = f"huella_foto_int_{scope}"

    st.session_state.setdefault(key_url, "")
    st.session_state.setdefault(key_pie, "")
    st.session_state.setdefault(key_huella, "")

    with st.expander("🖼️ Agregar imagen intercalada con pie de foto", expanded=False):
        archivo_foto = st.file_uploader(
            "1. Selecciona la fotografía",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"up_foto_int_{scope}",
        )
        if archivo_foto is not None:
            huella = f"{archivo_foto.name}_{archivo_foto.size}"
            if st.session_state.get(key_huella) != huella:
                with st.spinner("Subiendo fotografía al almacenamiento..."):
                    url_subida = subir_a_storage(archivo_foto)
                if url_subida:
                    st.session_state[key_url] = url_subida
                    st.session_state[key_huella] = huella
                    st.success("Fotografía cargada.")

        st.text_input(
            "2. Pie de foto",
            placeholder="Escribe aquí la descripción de la foto o el crédito",
            key=key_pie,
        )

        bloques = [
            b.strip() for b in (st.session_state.get(key_cuerpo) or "").split("\n\n") if b.strip()
        ]
        opciones_pos = [-1] + list(range(len(bloques)))

        def _fmt_pos(idx):
            if idx == -1:
                return "Al final de la nota"
            resumen = MARCADOR_FOTO_RE.sub("[Fotografía]", bloques[idx])
            resumen = re.sub(r"[*_#>`]", "", resumen).strip()[:45]
            return f"Después del párrafo {idx + 1}: “{resumen}”"

        st.selectbox(
            "3. ¿Dónde deseas insertarla?",
            options=opciones_pos,
            format_func=_fmt_pos,
            key=key_pos,
        )

        url_actual = (st.session_state.get(key_url) or "").strip()
        pie_actual = (st.session_state.get(key_pie) or "").strip()

        if url_actual:
            st.image(url_actual, caption=pie_actual or "Vista previa", use_container_width=True)

        st.button(
            "Insertar fotografía en la nota",
            key=f"btn_ins_foto_{scope}",
            disabled=not bool(url_actual),
            on_click=_cb_insertar_foto_intercalada,
            args=(key_cuerpo, key_url, key_pie, key_pos),
        )

    st.text_area("Cuerpo de la noticia", height=320, key=key_cuerpo)
    mostrar_vista_previa_nota(st.session_state.get(key_cuerpo, ""))


# ==============================================================================
# INTERFAZ PRINCIPAL
# ==============================================================================
st.title("📰 Suite Editorial — El Metropolitano")
st.caption("Redacción, gestión de publicaciones y contenido multimedia")

articulos_disponibles = cargar_articulos()
tab_redactar, tab_gestion = st.tabs(["✍️ Redactar noticia", "🗂️ Gestión y edición"])

# ------------------------------------------------------------------------------
# PESTAÑA 1: REDACTAR
# ------------------------------------------------------------------------------
with tab_redactar:
    st.subheader("Nueva publicación")

    col1, col2, col3 = st.columns(3)
    with col1:
        seccion = st.selectbox("Sección", SECCIONES_DISPONIBLES, key="red_seccion")
    with col2:
        tipo = st.selectbox("Ubicación / Tipo", TIPOS_ARTICULO, index=2, key="red_tipo")
    with col3:
        publicado = st.checkbox("Publicar de inmediato", value=True, key="red_publicado")

    antetitulo = st.text_input("Antetitulo (opcional)", key="red_antetitulo")
    titulo = st.text_input("Titular", key="red_titulo")
    bajada = st.text_area("Bajada o sumario", height=85, key="red_bajada")

    col_aut, col_rol = st.columns(2)
    with col_aut:
        autor = selector_autor_con_nuevo("Autor", autor_actual="", scope="redactar")
    with col_rol:
        rol_autor = st.text_input("Cargo o rol del autor (opcional)", placeholder="Ej. Redacción / Columnista", key="red_rol")

    st.session_state.setdefault("cuerpo_redactar", "")
    render_editor_con_formato_y_fotos("cuerpo_redactar", "redactar")

    st.markdown("#### Multimedia principal (opcional)")
    col_img, col_aud = st.columns(2)
    with col_img:
        archivo_portada = st.file_uploader("Imagen principal", type=["png", "jpg", "jpeg", "webp"], key="red_img_portada")
        url_portada_manual = st.text_input("O URL de imagen principal", key="red_url_portada")
    with col_aud:
        archivo_audio = st.file_uploader("Audio / Episodio de podcast", type=["mp3", "wav", "ogg", "m4a"], key="red_audio")
        url_audio_manual = st.text_input("O URL de audio", key="red_url_audio")

    if st.button("Publicar / Guardar noticia", type="primary", key="btn_publicar_noticia"):
        cuerpo_limpio = preparar_cuerpo_para_supabase(st.session_state.get("cuerpo_redactar", "")).strip()
        if not titulo.strip():
            st.warning("El titular es obligatorio.")
        elif not autor.strip():
            st.warning("Selecciona o escribe el nombre del autor.")
        elif not cuerpo_limpio:
            st.warning("Escribe el cuerpo de la noticia antes de guardar.")
        else:
            imagen_url = subir_a_storage(archivo_portada) if archivo_portada else url_portada_manual.strip()
            audio_url = subir_a_storage(archivo_audio) if archivo_audio else url_audio_manual.strip()

            payload = {
                "titulo": titulo.strip(),
                "antetitulo": antetitulo.strip() or None,
                "bajada": bajada.strip(),
                "cuerpo": cuerpo_limpio,
                "seccion": seccion,
                "tipo": tipo,
                "autor": autor.strip(),
                "rol_autor": rol_autor.strip() or None,
                "imagen_url": imagen_url or None,
                "audio_url": audio_url or None,
                "publicado": publicado,
            }
            if guardar_articulo(payload):
                st.success("Noticia guardada en Supabase.")
                st.session_state["cuerpo_redactar"] = ""
                cargar_articulos()
                st.rerun()

# ------------------------------------------------------------------------------
# PESTAÑA 2: GESTIÓN Y EDICIÓN
# ------------------------------------------------------------------------------
with tab_gestion:
    st.subheader("Artículos publicados y borradores")

    if not articulos_disponibles:
        st.info("No hay artículos registrados todavía.")
    else:
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            filtro_sec = st.selectbox("Filtrar por sección", ["Todas"] + SECCIONES_DISPONIBLES, key="flt_sec")
        with f_col2:
            autores_filtro = ["Todos"] + obtener_lista_autores(articulos_disponibles)
            filtro_aut = st.selectbox("Filtrar por autor", autores_filtro, key="flt_aut")
        with f_col3:
            filtro_txt = st.text_input("Buscar por palabra clave", placeholder="Titular o texto...", key="flt_txt").strip().lower()

        filtrados = []
        for art in articulos_disponibles:
            if filtro_sec != "Todas" and (art.get("seccion") or "") != filtro_sec:
                continue
            if filtro_aut != "Todos" and (art.get("autor") or "") != filtro_aut:
                continue
            if filtro_txt:
                pajar = f"{art.get('titulo', '')} {art.get('bajada', '')} {art.get('cuerpo', '')}".lower()
                if filtro_txt not in pajar:
                    continue
            filtrados.append(art)

        if not filtrados:
            st.warning("Ningún artículo coincide con los filtros actuales.")
        else:
            etiquetas_map = {
                f"[{a.get('seccion', 'Sin sección')}] {a.get('titulo', 'Sin título')} — {a.get('autor', 'Sin autor')}": a
                for a in filtrados
            }
            seleccion_etiqueta = st.selectbox("Selecciona una entrada para editar", list(etiquetas_map.keys()), key="sel_art_editar")
            art_ed = etiquetas_map[seleccion_etiqueta]
            art_id = art_ed["id"]

            key_cuerpo_ed = f"cuerpo_editar_{art_id}"
            if st.session_state.get("id_articulo_en_edicion") != art_id:
                st.session_state["id_articulo_en_edicion"] = art_id
                st.session_state[key_cuerpo_ed] = normalizar_cuerpo_para_editor(art_ed.get("cuerpo") or "")

            st.divider()
            e_col1, e_col2, e_col3 = st.columns(3)
            with e_col1:
                sec_actual = art_ed.get("seccion") if art_ed.get("seccion") in SECCIONES_DISPONIBLES else SECCIONES_DISPONIBLES[0]
                ed_seccion = st.selectbox("Sección", SECCIONES_DISPONIBLES, index=SECCIONES_DISPONIBLES.index(sec_actual), key=f"ed_sec_{art_id}")
            with e_col2:
                tipo_actual = art_ed.get("tipo") if art_ed.get("tipo") in TIPOS_ARTICULO else "diarismo"
                ed_tipo = st.selectbox("Tipo", TIPOS_ARTICULO, index=TIPOS_ARTICULO.index(tipo_actual), key=f"ed_tipo_{art_id}")
            with e_col3:
                ed_publicado = st.checkbox("Publicado", value=bool(art_ed.get("publicado", True)), key=f"ed_pub_{art_id}")

            ed_antetitulo = st.text_input("Antetitulo", value=art_ed.get("antetitulo") or "", key=f"ed_ant_{art_id}")
            ed_titulo = st.text_input("Titular", value=art_ed.get("titulo") or "", key=f"ed_tit_{art_id}")
            ed_bajada = st.text_area("Bajada", value=art_ed.get("bajada") or "", height=85, key=f"ed_baj_{art_id}")

            ea_col1, ea_col2 = st.columns(2)
            with ea_col1:
                ed_autor = selector_autor_con_nuevo("Autor", autor_actual=art_ed.get("autor") or "", scope=f"editar_{art_id}")
            with ea_col2:
                ed_rol = st.text_input("Cargo o rol del autor", value=art_ed.get("rol_autor") or "", key=f"ed_rol_{art_id}")

            render_editor_con_formato_y_fotos(key_cuerpo_ed, f"editar_{art_id}")

            em_col1, em_col2 = st.columns(2)
            with em_col1:
                ed_img_url = st.text_input("URL imagen principal", value=art_ed.get("imagen_url") or "", key=f"ed_img_url_{art_id}")
                ed_img_file = st.file_uploader("Reemplazar imagen principal", type=["png", "jpg", "jpeg", "webp"], key=f"ed_img_up_{art_id}")
            with em_col2:
                ed_aud_url = st.text_input("URL audio / podcast", value=art_ed.get("audio_url") or "", key=f"ed_aud_url_{art_id}")
                ed_aud_file = st.file_uploader("Reemplazar audio", type=["mp3", "wav", "ogg", "m4a"], key=f"ed_aud_up_{art_id}")

            btn_g, btn_del = st.columns([3, 1])
            with btn_g:
                if st.button("Guardar cambios", type="primary", key=f"btn_guardar_ed_{art_id}"):
                    cuerpo_final = preparar_cuerpo_para_supabase(st.session_state.get(key_cuerpo_ed, "")).strip()
                    if not ed_titulo.strip():
                        st.warning("El titular no puede quedar vacío.")
                    elif not ed_autor.strip():
                        st.warning("Debes indicar un autor.")
                    else:
                        img_final = subir_a_storage(ed_img_file) if ed_img_file else ed_img_url.strip()
                        aud_final = subir_a_storage(ed_aud_file) if ed_aud_file else ed_aud_url.strip()
                        payload_ed = {
                            "titulo": ed_titulo.strip(),
                            "antetitulo": ed_antetitulo.strip() or None,
                            "bajada": ed_bajada.strip(),
                            "cuerpo": cuerpo_final,
                            "seccion": ed_seccion,
                            "tipo": ed_tipo,
                            "autor": ed_autor.strip(),
                            "rol_autor": ed_rol.strip() or None,
                            "imagen_url": img_final or None,
                            "audio_url": aud_final or None,
                            "publicado": ed_publicado,
                        }
                        if actualizar_articulo(art_id, payload_ed):
                            st.success("Cambios guardados en Supabase.")
                            cargar_articulos()
                            st.rerun()

            with btn_del:
                if st.button("Eliminar entrada", key=f"btn_eliminar_{art_id}"):
                    if eliminar_articulo(art_id):
                        st.success("Entrada eliminada.")
                        st.session_state.pop("id_articulo_en_edicion", None)
                        cargar_articulos()
                        st.rerun()
