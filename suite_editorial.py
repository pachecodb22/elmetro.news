import os
import re
import uuid
from datetime import datetime, timezone
import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client, Client

st.set_page_config(
    page_title="Suite Editorial — El Metropolitano",
    page_icon="📰",
    layout="wide",
)

# ==============================================================================
# CONFIGURACIÓN DE SUPABASE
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
FOTO_MD_RE = re.compile(r"!\[(.*?)\]\((https?://[^\s)]+)\)")


@st.cache_resource
def obtener_cliente_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ==============================================================================
# STORAGE Y BASE DE DATOS (SUPABASE)
# ==============================================================================
def subir_a_storage(archivo) -> str:
    """Sube un archivo (imagen o audio) al bucket 'multimedia' y retorna su URL pública."""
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
# CONVERSIÓN DE FORMATO E IMÁGENES INTERCALADAS
# ==============================================================================
def _html_a_formato_metro(html_raw: str) -> str:
    """Convierte el HTML generado por el editor visual al formato de El Metropolitano."""
    if not html_raw:
        return ""
    txt = html_raw

    txt = re.sub(
        r'<figure[^>]*data-foto-url="(.*?)"[^>]*data-foto-pie="(.*?)"[^>]*>.*?</figure>',
        r"\n\n![\2](\1)\n\n",
        txt,
        flags=re.S | re.I,
    )

    txt = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", txt, flags=re.S | re.I)
    txt = re.sub(r"<b[^>]*>(.*?)</b>", r"**\1**", txt, flags=re.S | re.I)
    txt = re.sub(r"<em[^>]*>(.*?)</em>", r"*\1*", txt, flags=re.S | re.I)
    txt = re.sub(r"<i[^>]*>(.*?)</i>", r"*\1*", txt, flags=re.S | re.I)
    txt = re.sub(r"<u[^>]*>(.*?)</u>", r"<u>\1</u>", txt, flags=re.S | re.I)
    txt = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n\n## \1\n\n", txt, flags=re.S | re.I)
    txt = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", r"\n\n> \1\n\n", txt, flags=re.S | re.I)

    txt = re.sub(r"<br\s*/?>", "\n", txt, flags=re.I)
    txt = re.sub(r"</p>\s*<p[^>]*>", "\n\n", txt, flags=re.S | re.I)
    txt = re.sub(r"<p[^>]*>", "", txt, flags=re.I)
    txt = re.sub(r"</p>", "\n\n", txt, flags=re.I)
    txt = re.sub(r"<div[^>]*>", "\n", txt, flags=re.I)
    txt = re.sub(r"</div>", "\n", txt, flags=re.I)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def _formato_metro_a_html(texto_metro: str) -> str:
    """Convierte el contenido del artículo a HTML visual para que el redactor seleccione texto."""
    if not texto_metro:
        return "<p><br></p>"
    bloques = [b.strip() for b in texto_metro.split("\n\n") if b.strip()]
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
                f'style="margin:14px 0;padding:8px;border:1px solid #e2e8f0;border-radius:6px;background:#f8fafc;">'
                f'<img src="{url_esc}" style="max-width:100%;border-radius:4px;display:block;" />'
                f'<figcaption style="font-size:12px;color:#475569;margin-top:6px;">{pie}</figcaption>'
                f"</figure>"
            )
        elif m_int:
            url, pie = m_int.groups()
            pie_esc = pie.replace('"', "&quot;")
            url_esc = url.replace('"', "&quot;")
            partes_html.append(
                f'<figure contenteditable="false" data-foto-url="{url_esc}" data-foto-pie="{pie_esc}" '
                f'style="margin:14px 0;padding:8px;border:1px solid #e2e8f0;border-radius:6px;background:#f8fafc;">'
                f'<img src="{url_esc}" style="max-width:100%;border-radius:4px;display:block;" />'
                f'<figcaption style="font-size:12px;color:#475569;margin-top:6px;">{pie}</figcaption>'
                f"</figure>"
            )
        elif b.startswith("## "):
            partes_html.append(f"<h2>{b[3:].strip()}</h2>")
        elif b.startswith("> "):
            partes_html.append(f"<blockquote>{b[2:].strip()}</blockquote>")
        else:
            linea = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", b)
            linea = re.sub(r"\*(.+?)\*", r"<em>\1</em>", linea)
            partes_html.append(f"<p>{linea}</p>")

    return "".join(partes_html) or "<p><br></p>"


def preparar_cuerpo_para_supabase(texto_cuerpo: str) -> str:
    """Asegura que toda foto quede como ![pie de foto](url) en la base de datos."""
    return MARCADOR_FOTO_RE.sub(r"![\2](\1)", texto_cuerpo or "")


def _cb_insertar_foto_intercalada(key_cuerpo: str, key_url: str, key_pie: str, key_pos: str, key_puente: str):
    url = (st.session_state.get(key_url) or "").strip()
    pie = (st.session_state.get(key_pie) or "").strip()
    if not url:
        return

    bloque_foto = f"![{pie}]({url})"
    actual = st.session_state.get(key_cuerpo) or ""
    bloques = [b.strip() for b in actual.split("\n\n") if b.strip()]
    idx = st.session_state.get(key_pos, -1)

    if not bloques:
        nuevo_texto = f"{bloque_foto}\n\n"
    elif isinstance(idx, int) and 0 <= idx < len(bloques):
        bloques.insert(idx + 1, bloque_foto)
        nuevo_texto = "\n\n".join(bloques) + "\n\n"
    else:
        nuevo_texto = f"{actual.rstrip()}\n\n{bloque_foto}\n\n"

    st.session_state[key_cuerpo] = nuevo_texto
    st.session_state[key_puente] = _formato_metro_a_html(nuevo_texto)
    st.session_state[key_url] = ""
    st.session_state[key_pie] = ""


def mostrar_vista_previa_nota(texto_cuerpo: str):
    """Vista previa desplegable (colapsada por defecto) para ahorrar espacio en el editor."""
    with st.expander("👀 Vista previa de lectura", expanded=False):
        bloques = [b.strip() for b in (texto_cuerpo or "").split("\n\n") if b.strip()]
        if not bloques:
            st.caption("La vista previa aparecerá aquí a medida que escribas y des formato a la nota.")
            return

        for bloque in bloques:
            m_md = FOTO_MD_RE.fullmatch(bloque)
            m_int = MARCADOR_FOTO_RE.fullmatch(bloque)
            if m_md:
                pie_f, url_f = m_md.groups()
                st.image(url_f, caption=pie_f or None, use_container_width=True)
            elif m_int:
                url_f, pie_f = m_int.groups()
                st.image(url_f, caption=pie_f or None, use_container_width=True)
            elif bloque.startswith("## "):
                st.markdown(f"### {bloque[3:]}")
            elif bloque.startswith("> "):
                st.info(bloque[2:])
            else:
                st.markdown(bloque, unsafe_allow_html=True)


def render_editor_completo_nota(key_cuerpo: str, scope: str, altura: int = 410):
    """
    Editor visual con selección de texto en tiempo real (negrita, cursiva, subrayar,
    subtítulo y cita) + asistente de imagen intercalada con pie de foto + vista previa desplegable.
    """
    st.session_state.setdefault(key_cuerpo, "")
    key_puente = f"puente_html_{scope}"
    key_version = f"version_editor_{scope}"
    st.session_state.setdefault(key_version, 0)
    st.session_state.setdefault(key_puente, _formato_metro_a_html(st.session_state.get(key_cuerpo, "")))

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
                with st.spinner("Subiendo fotografía..."):
                    url_subida = subir_a_storage(archivo_foto)
                if url_subida:
                    st.session_state[key_url] = url_subida
                    st.session_state[key_huella] = huella
                    st.success("Fotografía lista para insertar.")

        st.text_input(
            "2. Pie de foto",
            placeholder="Escribe aquí qué muestra la foto o quién la tomó",
            key=key_pie,
        )

        bloques = [
            b.strip() for b in (st.session_state.get(key_cuerpo) or "").split("\n\n") if b.strip()
        ]
        opciones_pos = [-1] + list(range(len(bloques)))

        def _fmt_pos(idx):
            if idx == -1:
                return "Al final de la nota"
            resumen = FOTO_MD_RE.sub("[Fotografía]", bloques[idx])
            resumen = MARCADOR_FOTO_RE.sub("[Fotografía]", resumen)
            resumen = re.sub(r"[*_#>`]", "", resumen).strip()[:45]
            return f"Después del párrafo {idx + 1}: “{resumen}”"

        st.selectbox(
            "3. ¿Dónde deseas colocarla?",
            options=opciones_pos,
            format_func=_fmt_pos,
            key=key_pos,
        )

        url_actual = (st.session_state.get(key_url) or "").strip()
        pie_actual = (st.session_state.get(key_pie) or "").strip()
        if url_actual:
            st.image(url_actual, caption=pie_actual or "Vista previa", use_container_width=True)

        def _on_insertar_foto():
            _cb_insertar_foto_intercalada(key_cuerpo, key_url, key_pie, key_pos, key_puente)
            st.session_state[key_version] = st.session_state.get(key_version, 0) + 1

        st.button(
            "Insertar fotografía en la nota",
            key=f"btn_ins_foto_{scope}",
            disabled=not bool(url_actual),
            on_click=_on_insertar_foto,
        )

    st.caption("Selecciona cualquier letra, palabra o frase en el texto y pulsa el formato deseado:")
    html_inicial = (
        _formato_metro_a_html(st.session_state.get(key_cuerpo, ""))
        .replace("</script>", "<\\/script>")
    )
    ver = st.session_state[key_version]

    componente_html = f"""
    <div id="wrap-{scope}-{ver}" style="font-family: Inter, system-ui, sans-serif;">
      <div style="display:flex;flex-wrap:wrap;gap:6px;padding:8px 10px;background:#f8fafc;border:1px solid #cbd5e1;border-bottom:none;border-radius:6px 6px 0 0;">
        <button type="button" onmousedown="event.preventDefault(); aplicarFormato('bold')"
          style="padding:5px 11px;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;border-radius:4px;cursor:pointer;font-weight:700;font-size:12px;">
          Negrita
        </button>
        <button type="button" onmousedown="event.preventDefault(); aplicarFormato('italic')"
          style="padding:5px 11px;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;border-radius:4px;cursor:pointer;font-style:italic;font-size:12px;">
          Cursiva
        </button>
        <button type="button" onmousedown="event.preventDefault(); aplicarFormato('underline')"
          style="padding:5px 11px;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;border-radius:4px;cursor:pointer;text-decoration:underline;font-size:12px;">
          Subrayar
        </button>
        <button type="button" onmousedown="event.preventDefault(); aplicarFormato('h2')"
          style="padding:5px 11px;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;border-radius:4px;cursor:pointer;font-weight:600;font-size:12px;">
          Subtítulo
        </button>
        <button type="button" onmousedown="event.preventDefault(); aplicarFormato('quote')"
          style="padding:5px 11px;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;border-radius:4px;cursor:pointer;font-size:12px;">
          Cita
        </button>
      </div>
      <div id="editor-{scope}-{ver}" contenteditable="true"
           oninput="sincronizar()" onblur="sincronizar()"
           style="min-height:{altura - 72}px;max-height:{altura - 42}px;overflow-y:auto;padding:14px 16px;border:1px solid #cbd5e1;border-radius:0 0 6px 6px;background:#ffffff;color:#111827;line-height:1.7;font-size:15px;outline:none;">
        {html_inicial}
      </div>
    </div>
    <script>
      (function() {{
        const editor = document.getElementById("editor-{scope}-{ver}");
        let rangoGuardado = null;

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
          }}

          guardarRango();
          sincronizar();
        }};

        window.sincronizar = function() {{
          const htmlVal = editor.innerHTML;
          const inputs = window.parent.document.querySelectorAll('input[aria-label="{key_puente}"]');
          if (inputs.length > 0) {{
            const setter = Object.getOwnPropertyDescriptor(window.parent.HTMLInputElement.prototype, "value").set;
            setter.call(inputs[0], htmlVal);
            inputs[0].dispatchEvent(new Event("input", {{ bubbles: true }}));
          }}
        }};
      }})();
    </script>
    """

    components.html(componente_html, height=altura, scrolling=False)

    html_recibido = st.text_input(
        key_puente,
        value=st.session_state.get(key_puente, ""),
        key=key_puente,
        label_visibility="collapsed",
    )
    if html_recibido:
        st.session_state[key_cuerpo] = _html_a_formato_metro(html_recibido)

    mostrar_vista_previa_nota(st.session_state.get(key_cuerpo, ""))


# ==============================================================================
# INTERFAZ PRINCIPAL
# ==============================================================================
st.title("📰 Suite Editorial — El Metropolitano")
st.caption("Redacción, edición de entradas y contenido multimedia")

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
        rol_autor = st.text_input(
            "Cargo o rol del autor (opcional)",
            placeholder="Ej. Redacción / Columnista",
            key="red_rol",
        )

    render_editor_completo_nota("cuerpo_redactar", "redactar")

    st.markdown("#### Multimedia principal (opcional)")
    col_img, col_aud = st.columns(2)
    with col_img:
        archivo_portada = st.file_uploader(
            "Imagen principal",
            type=["png", "jpg", "jpeg", "webp"],
            key="red_img_portada",
        )
        url_portada_manual = st.text_input("O URL de imagen principal", key="red_url_portada")
    with col_aud:
        archivo_audio = st.file_uploader(
            "Audio / Episodio de podcast",
            type=["mp3", "wav", "ogg", "m4a"],
            key="red_audio",
        )
        url_audio_manual = st.text_input("O URL de audio", key="red_url_audio")

    if st.button("Publicar / Guardar noticia", type="primary", key="btn_publicar_noticia"):
        cuerpo_limpio = preparar_cuerpo_para_supabase(
            st.session_state.get("cuerpo_redactar", "")
        ).strip()
        if not titulo.strip():
            st.warning("El titular es obligatorio.")
        elif not autor.strip():
            st.warning("Selecciona o escribe el nombre del autor.")
        elif not cuerpo_limpio:
            st.warning("Escribe el cuerpo de la noticia antes de guardar.")
        else:
            imagen_url = (
                subir_a_storage(archivo_portada)
                if archivo_portada
                else url_portada_manual.strip()
            )
            audio_url = (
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
                "imagen_url": imagen_url or None,
                "audio_url": audio_url or None,
                "publicado": publicado,
            }
            if guardar_articulo(payload):
                st.success("Noticia guardada en Supabase.")
                st.session_state["cuerpo_redactar"] = ""
                st.session_state["puente_html_redactar"] = ""
                st.session_state["version_editor_redactar"] = (
                    st.session_state.get("version_editor_redactar", 0) + 1
                )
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
            filtro_sec = st.selectbox(
                "Filtrar por sección",
                ["Todas"] + SECCIONES_DISPONIBLES,
                key="flt_sec",
            )
        with f_col2:
            autores_filtro = ["Todos"] + obtener_lista_autores(articulos_disponibles)
            filtro_aut = st.selectbox("Filtrar por autor", autores_filtro, key="flt_aut")
        with f_col3:
            filtro_txt = st.text_input(
                "Buscar por palabra clave",
                placeholder="Titular o texto...",
                key="flt_txt",
            ).strip().lower()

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
            seleccion_etiqueta = st.selectbox(
                "Selecciona una entrada para editar",
                list(etiquetas_map.keys()),
                key="sel_art_editar",
            )
            art_ed = etiquetas_map[seleccion_etiqueta]
            art_id = art_ed["id"]

            scope_ed = f"editar_{art_id}"
            key_cuerpo_ed = f"cuerpo_{scope_ed}"
            key_puente_ed = f"puente_html_{scope_ed}"
            key_ver_ed = f"version_editor_{scope_ed}"

            if st.session_state.get("id_articulo_en_edicion") != art_id:
                st.session_state["id_articulo_en_edicion"] = art_id
                cuerpo_inicial_ed = art_ed.get("cuerpo") or ""
                st.session_state[key_cuerpo_ed] = cuerpo_inicial_ed
                st.session_state[key_puente_ed] = _formato_metro_a_html(cuerpo_inicial_ed)
                st.session_state[key_ver_ed] = st.session_state.get(key_ver_ed, 0) + 1

            st.divider()
            e_col1, e_col2, e_col3 = st.columns(3)
            with e_col1:
                sec_actual = (
                    art_ed.get("seccion")
                    if art_ed.get("seccion") in SECCIONES_DISPONIBLES
                    else SECCIONES_DISPONIBLES[0]
                )
                ed_seccion = st.selectbox(
                    "Sección",
                    SECCIONES_DISPONIBLES,
                    index=SECCIONES_DISPONIBLES.index(sec_actual),
                    key=f"ed_sec_{art_id}",
                )
            with e_col2:
                tipo_actual = (
                    art_ed.get("tipo")
                    if art_ed.get("tipo") in TIPOS_ARTICULO
                    else "diarismo"
                )
                ed_tipo = st.selectbox(
                    "Tipo",
                    TIPOS_ARTICULO,
                    index=TIPOS_ARTICULO.index(tipo_actual),
                    key=f"ed_tipo_{art_id}",
                )
            with e_col3:
                ed_publicado = st.checkbox(
                    "Publicado",
                    value=bool(art_ed.get("publicado", True)),
                    key=f"ed_pub_{art_id}",
                )

            ed_antetitulo = st.text_input(
                "Antetitulo",
                value=art_ed.get("antetitulo") or "",
                key=f"ed_ant_{art_id}",
            )
            ed_titulo = st.text_input(
                "Titular",
                value=art_ed.get("titulo") or "",
                key=f"ed_tit_{art_id}",
            )
            ed_bajada = st.text_area(
                "Bajada",
                value=art_ed.get("bajada") or "",
                height=85,
                key=f"ed_baj_{art_id}",
            )

            ea_col1, ea_col2 = st.columns(2)
            with ea_col1:
                ed_autor = selector_autor_con_nuevo(
                    "Autor",
                    autor_actual=art_ed.get("autor") or "",
                    scope=scope_ed,
                )
            with ea_col2:
                ed_rol = st.text_input(
                    "Cargo o rol del autor",
                    value=art_ed.get("rol_autor") or "",
                    key=f"ed_rol_{art_id}",
                )

            render_editor_completo_nota(key_cuerpo_ed, scope_ed)

            em_col1, em_col2 = st.columns(2)
            with em_col1:
                ed_img_url = st.text_input(
                    "URL imagen principal",
                    value=art_ed.get("imagen_url") or "",
                    key=f"ed_img_url_{art_id}",
                )
                ed_img_file = st.file_uploader(
                    "Reemplazar imagen principal",
                    type=["png", "jpg", "jpeg", "webp"],
                    key=f"ed_img_up_{art_id}",
                )
            with em_col2:
                ed_aud_url = st.text_input(
                    "URL audio / podcast",
                    value=art_ed.get("audio_url") or "",
                    key=f"ed_aud_url_{art_id}",
                )
                ed_aud_file = st.file_uploader(
                    "Reemplazar audio",
                    type=["mp3", "wav", "ogg", "m4a"],
                    key=f"ed_aud_up_{art_id}",
                )

            btn_g, btn_del = st.columns([3, 1])
            with btn_g:
                if st.button("Guardar cambios", type="primary", key=f"btn_guardar_ed_{art_id}"):
                    cuerpo_final = preparar_cuerpo_para_supabase(
                        st.session_state.get(key_cuerpo_ed, "")
                    ).strip()
                    if not ed_titulo.strip():
                        st.warning("El titular no puede quedar vacío.")
                    elif not ed_autor.strip():
                        st.warning("Debes indicar un autor.")
                    else:
                        img_final = (
                            subir_a_storage(ed_img_file)
                            if ed_img_file
                            else ed_img_url.strip()
                        )
                        aud_final = (
                            subir_a_storage(ed_aud_file)
                            if ed_aud_file
                            else ed_aud_url.strip()
                        )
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
