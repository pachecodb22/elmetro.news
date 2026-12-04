import json
import re
import uuid

from google import genai
from pydantic import BaseModel, Field
import streamlit as st
import streamlit.components.v1 as components
from supabase import Client, create_client

st.set_page_config(page_title="Suite Editorial · El Metropolitano", page_icon="📰", layout="wide")

st.markdown("""
<style>
    .header-box {
        background-color: #0F172A;
        color: white;
        padding: 1.2rem 1.5rem;
        border-bottom: 4px solid #1D4ED8;
        border-radius: 4px;
        margin-bottom: 1.5rem;
    }
    .header-box h1 { margin: 0; font-family: Georgia, serif; font-size: 1.8rem; }
    .header-box p { margin: 0.2rem 0 0 0; color: #FEF9C3; font-size: 0.85rem; }
    textarea {
        font-family: Georgia, 'Times New Roman', serif !important;
        font-size: 1.05rem !important;
        line-height: 1.65 !important;
    }
    /* Evita que contenedores ancestros bloqueen position: sticky */
    section.main, .stMain, .stMainBlockContainer, [data-testid="stVerticalBlock"] {
        overflow: visible !important;
    }
    /* Acompaña el desplazamiento vertical mientras se baja en el texto */
    .barra-formato-sticky {
        position: sticky;
        top: 3.1rem;
        z-index: 60;
        background-color: #FFFFFF;
        padding-top: 2px;
        padding-bottom: 2px;
    }
</style>
<div class="header-box">
    <h1>EL METROPOLITANO · Suite Editorial</h1>
    <p>Mesa de Redacción · Publicación Directa, Multimedia y Asistencia Opcional con IA</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.subheader("🔐 Acceso Redacción")
    clave_ingresada = st.text_input("Clave de editor", type="password")
    clave_correcta = st.secrets.get("EDITOR_PASSWORD", "metropolitano2026")
    if clave_ingresada != clave_correcta:
        st.warning("Ingresa la clave editorial para habilitar la publicación.")
        st.stop()
    st.success("Sesión editorial activa")

@st.cache_resource
def init_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

supabase = init_supabase()
gemini_client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

def subir_a_storage(archivo, carpeta: str) -> str:
    """Sube un archivo al bucket público 'multimedia' de Supabase y devuelve su URL pública."""
    ext = archivo.name.split(".")[-1].lower()
    nombre_limpio = re.sub(r"[^a-zA-Z0-9_-]", "", archivo.name.rsplit(".", 1)[0])[:30]
    ruta = f"{carpeta}/{uuid.uuid4().hex[:8]}_{nombre_limpio}.{ext}"
    datos = archivo.getvalue()
    content_type = archivo.type or "application/octet-stream"
    supabase.storage.from_("multimedia").upload(
        path=ruta,
        file=datos,
        file_options={"content-type": content_type}
    )
    return supabase.storage.from_("multimedia").get_public_url(ruta)

def render_barra_formato(indice_textarea: int = 2):
    """Barra interactiva fija al desplazarse con Negrita, Cursiva, Subrayado, Cita, Subtítulo, Enlace e Imagen."""
    st.markdown('<div class="barra-formato-sticky">', unsafe_allow_html=True)
    components.html(f"""
    <div style="display:flex; flex-wrap:wrap; gap:6px; align-items:center; background:#F8FAFC; border:1px solid #CBD5E1; border-left:4px solid #1D4ED8; border-radius:6px; padding:6px 10px; font-family:Inter, sans-serif; box-shadow: 0 4px 12px rgba(15,23,42,0.08);">
        <span style="font-size:11px; font-weight:700; color:#475569; text-transform:uppercase; letter-spacing:0.05em; margin-right:4px;">Formato:</span>
        <button type="button" onclick="aplicar('**','**','Texto en negrita')" title="Negrita"
            style="background:white; border:1px solid #94A3B8; border-radius:4px; padding:4px 10px; font-weight:800; font-size:13px; color:#0F172A; cursor:pointer;">B</button>
        <button type="button" onclick="aplicar('*','*','Texto en cursiva')" title="Cursiva"
            style="background:white; border:1px solid #94A3B8; border-radius:4px; padding:4px 11px; font-style:italic; font-family:Georgia,serif; font-weight:700; font-size:13px; color:#0F172A; cursor:pointer;">I</button>
        <button type="button" onclick="aplicar('<u>','</u>','Texto subrayado')" title="Subrayado"
            style="background:white; border:1px solid #94A3B8; border-radius:4px; padding:4px 10px; text-decoration:underline; font-weight:700; font-size:13px; color:#0F172A; cursor:pointer;">U</button>
        <span style="color:#CBD5E1;">|</span>
        <button type="button" onclick="aplicarLinea('> ','Escribe aquí la cita textual o declaración destacada...')" title="Cita destacada"
            style="background:white; border:1px solid #1D4ED8; border-radius:4px; padding:4px 10px; font-weight:600; font-size:12px; color:#1D4ED8; cursor:pointer;">❝ Cita</button>
        <button type="button" onclick="aplicarLinea('## ','Intertítulo o texto grande')" title="Intertítulo / Texto grande"
            style="background:white; border:1px solid #0F172A; border-radius:4px; padding:4px 10px; font-weight:700; font-size:12px; color:#0F172A; cursor:pointer;">H Subtítulo</button>
        <span style="color:#CBD5E1;">|</span>
        <button type="button" onclick="insertarEnlace()" title="Insertar hipervínculo"
            style="background:white; border:1px solid #1D4ED8; border-radius:4px; padding:4px 10px; font-weight:600; font-size:12px; color:#1D4ED8; cursor:pointer;">🔗 Enlace</button>
        <button type="button" onclick="insertarImagen()" title="Insertar imagen intercalada"
            style="background:white; border:1px solid #0F172A; border-radius:4px; padding:4px 10px; font-weight:600; font-size:12px; color:#0F172A; cursor:pointer;">🖼️ Imagen</button>
    </div>
    <script>
    (function activarStickyEnParent() {{
        try {{
            const parentDoc = window.parent.document;
            const iframes = parentDoc.querySelectorAll('iframe');
            for (const iframe of iframes) {{
                if (iframe.contentWindow === window) {{
                    // Subimos al contenedor de Streamlit que envuelve este iframe
                    let wrapper = iframe.closest('[data-testid="stIFrame"]') || iframe.parentElement;
                    if (wrapper && wrapper.parentElement) {{
                        const stickyBox = wrapper.parentElement;
                        stickyBox.style.position = 'sticky';
                        stickyBox.style.top = '3.1rem';
                        stickyBox.style.zIndex = '65';
                        stickyBox.style.backgroundColor = '#FFFFFF';
                    }}
                    break;
                }}
            }}
        }} catch (e) {{}}
    }})();

    function obtenerTextarea() {{
        const areas = window.parent.document.querySelectorAll('textarea');
        return areas[{indice_textarea}] || areas[areas.length - 1];
    }}
    function sincronizarReact(ta, nuevoValor, posCursor) {{
        const setter = Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype, 'value').set;
        setter.call(ta, nuevoValor);
        ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
        ta.focus();
        ta.setSelectionRange(posCursor, posCursor);
    }}
    function aplicar(prefijo, sufijo, placeholder) {{
        const ta = obtenerTextarea();
        if (!ta) return;
        const start = ta.selectionStart;
        const end = ta.selectionEnd;
        const val = ta.value;
        const sel = val.substring(start, end) || placeholder;
        const reemplazo = prefijo + sel + sufijo;
        const nuevo = val.substring(0, start) + reemplazo + val.substring(end);
        sincronizarReact(ta, nuevo, start + reemplazo.length);
    }}
    function aplicarLinea(prefijo, placeholder) {{
        const ta = obtenerTextarea();
        if (!ta) return;
        const start = ta.selectionStart;
        const end = ta.selectionEnd;
        const val = ta.value;
        const sel = val.substring(start, end) || placeholder;
        const saltoAntes = (start > 0 && val[start - 1] !== '\\n') ? '\\n\\n' : '';
        const saltoDespues = (end < val.length && val[end] !== '\\n') ? '\\n\\n' : '';
        const reemplazo = saltoAntes + prefijo + sel + saltoDespues;
        const nuevo = val.substring(0, start) + reemplazo + val.substring(end);
        sincronizarReact(ta, nuevo, start + reemplazo.length);
    }}
    function insertarEnlace() {{
        const ta = obtenerTextarea();
        if (!ta) return;
        const start = ta.selectionStart;
        const end = ta.selectionEnd;
        const val = ta.value;
        const textoSel = val.substring(start, end) || window.prompt("Texto visible del enlace:", "leer informe completo");
        if (!textoSel) return;
        const url = window.prompt("Pega la dirección web (URL):", "https://");
        if (!url) return;
        const reemplazo = "[" + textoSel + "](" + url.trim() + ")";
        const nuevo = val.substring(0, start) + reemplazo + val.substring(end);
        sincronizarReact(ta, nuevo, start + reemplazo.length);
    }}
    function insertarImagen() {{
        const ta = obtenerTextarea();
        if (!ta) return;
        const url = window.prompt("Pega la URL de la imagen (puedes subirla en el panel de abajo para obtener su URL):", "https://");
        if (!url) return;
        const pie = window.prompt("Pie de foto o crédito (opcional):", "Foto: Archivo El Metropolitano") || "";
        const start = ta.selectionStart;
        const end = ta.selectionEnd;
        const val = ta.value;
        const saltoAntes = (start > 0 && val[start - 1] !== '\\n') ? '\\n\\n' : '';
        const saltoDespues = (end < val.length && val[end] !== '\\n') ? '\\n\\n' : '';
        const reemplazo = saltoAntes + "![" + pie.trim() + "](" + url.trim() + ")" + saltoDespues;
        const nuevo = val.substring(0, start) + reemplazo + val.substring(end);
        sincronizarReact(ta, nuevo, start + reemplazo.length);
    }}
    </script>
    """, height=48)
    st.markdown('</div>', unsafe_allow_html=True)

SECCIONES = ["Venezuela", "Internacional", "Deportes", "Cultura", "Opinión", "Especiales", "Podcast"]
TIPOS_PORTADA = {
    "diarismo": "Diarismo · Columna Al Minuto",
    "principal": "Apertura Principal (Foto Grande)",
    "secundaria": "Noticia Secundaria (Bajo Principal)",
    "opinion": "Opinión y Análisis (Franja Amarilla)",
    "especial": "Especiales / Entrevista a Profundidad"
}

class BorradorPeriodistico(BaseModel):
    antetitulo: str = Field(description="Etiqueta corta en mayúsculas de 2 a 4 palabras")
    titulo: str = Field(description="Titular periodístico riguroso y claro")
    bajada: str = Field(description="Sumario de 1 a 2 oraciones")
    cuerpo: str = Field(description="Cuerpo del artículo dividido en párrafos separados por doble salto de línea")
    seccion_sugerida: str = Field(description="Una de: Venezuela, Internacional, Deportes, Cultura, Opinión, Especiales, Podcast")

CAMPOS_DEFECTO = {
    "ed_antetitulo": "",
    "ed_titulo": "",
    "ed_sumario": "",
    "ed_cuerpo": "",
    "ed_imagen": "",
    "ed_video": "",
    "ed_audio": "",
    "ed_autor": "Daeni Pacheco",
    "ed_rol": "",
    "ed_fuente": "El Metropolitano",
    "ed_seccion_idx": 0
}

if st.session_state.get("reset_editor", False):
    for k, v in CAMPOS_DEFECTO.items():
        st.session_state[k] = v
    st.session_state["reset_editor"] = False
else:
    for k, v in CAMPOS_DEFECTO.items():
        if k not in st.session_state:
            st.session_state[k] = v

if st.session_state.pop("publicado_ok", False):
    st.toast("¡Publicación guardada en El Metropolitano!", icon="✅")

if st.session_state.pop("edicion_guardada_ok", False):
    st.toast("¡Cambios de la entrada guardados con éxito!", icon="💾")

tab_editor, tab_gestion = st.tabs([
    "✍️ Redactar y Publicar",
    "🗂️ Editar / Gestionar Publicaciones"
])

# ==========================================
# PESTAÑA 1: EDITOR UNIFICADO (IA OPCIONAL)
# ==========================================
with tab_editor:
    with st.expander("🤖 Asistente de IA con Gemini (Opcional — despliega si quieres redactar o curar desde apuntes)", expanded=False):
        col_ia1, col_ia2 = st.columns([1, 2])
        with col_ia1:
            modo_ia = st.radio("Modo de asistencia:", [
                "Redacción propia (Apuntes / Nota de prensa)",
                "Curaduría de otro medio (Síntesis con atribución)",
                "Estructura de Entrevista o Reportaje",
                "Columna de Opinión (Pulido de estilo)"
            ])
            fuente_ia = st.text_input("Atribución / Fuente", value="Redacción El Metropolitano")
        with col_ia2:
            material_crudo = st.text_area(
                "Pega aquí tus apuntes, transcripción o texto base:",
                height=180,
                placeholder="Escribe tus ideas o pega el texto que quieres transformar en noticia..."
            )

        if st.button("✨ Rellenar casillas con Gemini"):
            if not material_crudo.strip():
                st.error("Escribe o pega primero el texto base.")
            else:
                with st.spinner("Generando propuesta y rellenando casillas..."):
                    prompt = f"""
                    Eres el editor jefe de 'El Metropolitano', diario digital serio inspirado en El País y El Mundo.
                    Modo: {modo_ia}. Fuente: {fuente_ia}.
                    Redacta en español neutro, periodístico y preciso. Si es curaduría, sintetiza atribuyendo a '{fuente_ia}' sin copiar párrafos literales. Divide el cuerpo con \\n\\n.
                    Material: {material_crudo}
                    """
                    try:
                        response = gemini_client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt,
                            config={"response_mime_type": "application/json", "response_schema": BorradorPeriodistico, "temperature": 0.3}
                        )
                        borrador = json.loads(response.text)
                        st.session_state["ed_antetitulo"] = borrador["antetitulo"]
                        st.session_state["ed_titulo"] = borrador["titulo"]
                        st.session_state["ed_sumario"] = borrador["bajada"]
                        st.session_state["ed_cuerpo"] = borrador["cuerpo"]
                        st.session_state["ed_fuente"] = fuente_ia
                        if borrador["seccion_sugerida"] in SECCIONES:
                            st.session_state["ed_seccion_idx"] = SECCIONES.index(borrador["seccion_sugerida"])
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error con Gemini: {e}")

    st.markdown("### 📝 Casillas de Redacción")

    c_meta1, c_meta2, c_meta3, c_meta4 = st.columns(4)
    with c_meta1:
        sec_final = st.selectbox("Sección", SECCIONES, index=st.session_state["ed_seccion_idx"])
    with c_meta2:
        tipo_final = st.selectbox("Ubicación en Portada", options=list(TIPOS_PORTADA.keys()), format_func=lambda k: TIPOS_PORTADA[k])
    with c_meta3:
        autor_final = st.text_input("Firma / Autor", key="ed_autor")
    with c_meta4:
        fuente_final = st.text_input("Fuente", key="ed_fuente", placeholder="Ej: El Metropolitano, EFE, Prensa UCV")

    antetitulo_final = st.text_input(
        "Antetítulo",
        key="ed_antetitulo",
        placeholder="Ej: ANÁLISIS URBANO · EPISODIO 01"
    )
    titulo_final = st.text_input(
        "Título *",
        key="ed_titulo",
        placeholder="Escribe aquí el titular principal..."
    )
    sumario_final = st.text_area(
        "Sumario / Bajada *",
        key="ed_sumario",
        height=100,
        placeholder="Resumen en 1 o 2 líneas que acompaña al titular..."
    )

    # Barra de formato editorial para el cuerpo
    render_barra_formato(indice_textarea=2)

    # Cargador auxiliar para subir fotos desde el teléfono/PC y obtener la etiqueta lista
    with st.expander("📤 Subir imagen adicional para intercalar entre párrafos", expanded=False):
        c_sub1, c_sub2 = st.columns([2, 2])
        with c_sub1:
            img_extra = st.file_uploader("Selecciona imagen (.jpg, .png, .webp)", type=["jpg", "jpeg", "png", "webp"], key="up_img_inline")
        with c_sub2:
            pie_extra = st.text_input("Pie de foto", placeholder="Ej: Vista del viaducto en Caracas. Foto: Archivo", key="pie_img_inline")
        if img_extra is not None and st.button("⬆️ Generar etiqueta de imagen intercalada"):
            with st.spinner("Subiendo imagen..."):
                url_extra = subir_a_storage(img_extra, "imagenes")
                etiqueta = f"![{pie_extra.strip()}]({url_extra})"
                st.success("Copia esta línea y pégala entre los párrafos del cuerpo:")
                st.code(etiqueta, language="markdown")

    cuerpo_final = st.text_area(
        "Cuerpo de la noticia / Notas del episodio *",
        key="ed_cuerpo",
        height=520,
        placeholder="Selecciona una palabra o frase y usa los botones superiores para Negrita, Cursiva, Subrayado, Cita, Subtítulo, Enlace o Imagen..."
    )
    palabras_cuerpo = len(cuerpo_final.split()) if cuerpo_final.strip() else 0
    st.caption(f"Extensión actual: **{palabras_cuerpo} palabras** · {len(cuerpo_final)} caracteres")

    st.markdown("#### 🎬 Multimedia Principal: Portada, Audio (Podcast) y Video")
    c_med1, c_med2, c_med3 = st.columns(3)

    with c_med1:
        st.markdown("**🖼️ Imagen de Portada**")
        archivo_img = st.file_uploader("Subir desde dispositivo", type=["jpg", "jpeg", "png", "webp"], key="up_img")
        img_final = st.text_input("O pegar URL de imagen", key="ed_imagen", placeholder="https://...")
        if archivo_img is not None:
            st.image(archivo_img, caption="Imagen lista para subir", use_container_width=True)
        elif img_final.strip():
            st.image(img_final.strip(), caption="Vista previa URL", use_container_width=True)

    with c_med2:
        st.markdown("**🎧 Audio (Sección Podcast)**")
        archivo_audio = st.file_uploader("Subir episodio (.mp3, .m4a, .wav)", type=["mp3", "m4a", "wav", "ogg"], key="up_aud")
        audio_final = st.text_input("O pegar URL directa de audio", key="ed_audio", placeholder="https://.../episodio.mp3")
        if archivo_audio is not None:
            st.audio(archivo_audio)
        elif audio_final.strip():
            st.audio(audio_final.strip())

    with c_med3:
        st.markdown("**🎥 Video (YouTube o MP4)**")
        video_final = st.text_input("URL de YouTube o .mp4", key="ed_video", placeholder="https://www.youtube.com/watch?v=...")
        if video_final.strip():
            st.video(video_final.strip())

    with st.expander("⚙️ Opciones adicionales (Cargo / Rol del autor para Opinión)"):
        rol_final = st.text_input("Cargo / Rol (para Opinión)", key="ed_rol", placeholder="Ej: Columnista · El Metropolitano")

    col_act1, col_act2 = st.columns([3, 1])
    with col_act1:
        if st.button("🚀 Publicar en El Metropolitano", type="primary", use_container_width=True):
            if not titulo_final.strip() or not sumario_final.strip():
                st.error("Las casillas de Título y Sumario son obligatorias para publicar.")
            else:
                try:
                    url_imagen_final = img_final.strip() if img_final.strip() else None
                    url_audio_final = audio_final.strip() if audio_final.strip() else None

                    if archivo_img is not None:
                        with st.spinner("Subiendo imagen a Supabase Storage..."):
                            url_imagen_final = subir_a_storage(archivo_img, "imagenes")

                    if archivo_audio is not None:
                        with st.spinner("Subiendo episodio de audio a Supabase Storage..."):
                            url_audio_final = subir_a_storage(archivo_audio, "podcasts")

                    res = supabase.table("articulos").insert({
                        "tipo": tipo_final,
                        "seccion": sec_final,
                        "antetitulo": antetitulo_final.strip(),
                        "titulo": titulo_final.strip(),
                        "bajada": sumario_final.strip(),
                        "cuerpo": cuerpo_final.strip() if cuerpo_final.strip() else sumario_final.strip(),
                        "autor": autor_final.strip() or "Redacción El Metropolitano",
                        "rol_autor": rol_final.strip(),
                        "fuente": fuente_final.strip() or "El Metropolitano",
                        "imagen_url": url_imagen_final,
                        "video_url": video_final.strip() if video_final.strip() else None,
                        "audio_url": url_audio_final,
                        "publicado": True
                    }).execute()

                    if res.data:
                        st.session_state["reset_editor"] = True
                        st.session_state["publicado_ok"] = True
                        st.rerun()
                    else:
                        st.error("No se pudo guardar la publicación en Supabase.")
                except Exception as e:
                    st.error(f"Error al subir archivos o publicar: {e}")

    with col_act2:
        if st.button("🧹 Limpiar casillas", use_container_width=True):
            st.session_state["reset_editor"] = True
            st.rerun()

# ==========================================
# PESTAÑA 2: GESTOR DE PUBLICACIONES
# ==========================================
with tab_gestion:
    # Aviso persistente tras guardar cambios en una entrada editada
    if "aviso_edicion" in st.session_state:
        st.success(st.session_state.pop("aviso_edicion"))

    col_top1, col_top2 = st.columns([4, 1])
    with col_top1:
        st.markdown("### 🔎 Buscar y Filtrar Publicaciones")
    with col_top2:
        if st.button("🔄 Actualizar lista", use_container_width=True):
            st.rerun()

    resp = supabase.table("articulos").select("*").order("created_at", desc=True).limit(300).execute()
    articulos = resp.data or []

    if articulos:
        c_f1, c_f2, c_f3, c_f4 = st.columns([2, 1.2, 1.2, 1])
        with c_f1:
            busq_texto = st.text_input(
                "Palabra clave (título, sumario o cuerpo)",
                placeholder="Ej: Metro, Caracas, economía...",
                key="gestion_busq_texto"
            ).strip().lower()

        autores_unicos = ["Todos"] + sorted({(a.get("autor") or "Sin autor").strip() for a in articulos if a.get("autor")})
        fuentes_unicas = ["Todas"] + sorted({(a.get("fuente") or "Sin fuente").strip() for a in articulos if a.get("fuente")})
        secciones_unicas = ["Todas"] + sorted({(a.get("seccion") or "Sin sección").strip() for a in articulos if a.get("seccion")})

        with c_f2:
            filtro_autor = st.selectbox("Autor", autores_unicos, key="gestion_filtro_autor")
        with c_f3:
            filtro_fuente = st.selectbox("Fuente", fuentes_unicas, key="gestion_filtro_fuente")
        with c_f4:
            filtro_seccion = st.selectbox("Sección", secciones_unicas, key="gestion_filtro_seccion")

        articulos_filtrados = []
        for a in articulos:
            autor_a = (a.get("autor") or "Sin autor").strip()
            fuente_a = (a.get("fuente") or "Sin fuente").strip()
            seccion_a = (a.get("seccion") or "Sin sección").strip()
            texto_completo = f"{a.get('titulo', '')} {a.get('antetitulo', '')} {a.get('bajada', '')} {a.get('cuerpo', '')}".lower()

            if busq_texto and busq_texto not in texto_completo:
                continue
            if filtro_autor != "Todos" and autor_a != filtro_autor:
                continue
            if filtro_fuente != "Todas" and fuente_a != filtro_fuente:
                continue
            if filtro_seccion != "Todas" and seccion_a != filtro_seccion:
                continue

            articulos_filtrados.append(a)

        st.caption(f"Mostrando **{len(articulos_filtrados)}** de **{len(articulos)}** publicaciones")

        if not articulos_filtrados:
            st.info("No se encontraron artículos con esa combinación de filtros.")
        else:
            opciones = {
                f"[{a['id']}] {a['seccion']} · {a['titulo'][:58]}... ({a.get('autor') or 'Sin autor'} | {a.get('fuente') or 'Sin fuente'})": a
                for a in articulos_filtrados
            }
            art_sel = opciones[st.selectbox("Selecciona una publicación para editar:", list(opciones.keys()))]

            with st.form("form_editar"):
                e_c1, e_c2, e_c3 = st.columns(3)
                with e_c1:
                    idx_s = SECCIONES.index(art_sel["seccion"]) if art_sel["seccion"] in SECCIONES else 0
                    e_sec = st.selectbox("Sección", SECCIONES, index=idx_s)
                with e_c2:
                    tipos_keys = list(TIPOS_PORTADA.keys())
                    idx_t = tipos_keys.index(art_sel["tipo"]) if art_sel["tipo"] in tipos_keys else 0
                    e_tipo = st.selectbox("Ubicación", tipos_keys, index=idx_t, format_func=lambda k: TIPOS_PORTADA[k])
                with e_c3:
                    e_autor = st.text_input("Autor", value=art_sel.get("autor") or "")

                e_m_ext1, e_m_ext2, e_m_ext3 = st.columns(3)
                with e_m_ext1:
                    e_fuente = st.text_input("Fuente", value=art_sel.get("fuente") or "El Metropolitano")
                with e_m_ext2:
                    e_rol = st.text_input("Cargo / Rol del autor", value=art_sel.get("rol_autor") or "")
                with e_m_ext3:
                    e_ante = st.text_input("Antetítulo", value=art_sel.get("antetitulo") or "")

                e_titulo = st.text_input("Título", value=art_sel["titulo"])
                e_bajada = st.text_area("Sumario / Bajada", value=art_sel["bajada"], height=95)

                # Barra de formato que acompaña al bajar por el cuerpo dentro del editor
                render_barra_formato(indice_textarea=2)

                e_cuerpo = st.text_area("Cuerpo", value=art_sel["cuerpo"], height=480)

                e_m1, e_m2, e_m3 = st.columns(3)
                with e_m1:
                    e_img = st.text_input("URL Imagen", value=art_sel.get("imagen_url") or "")
                with e_m2:
                    e_aud = st.text_input("URL Audio Podcast", value=art_sel.get("audio_url") or "")
                with e_m3:
                    e_vid = st.text_input("URL Video", value=art_sel.get("video_url") or "")

                e_pub = st.checkbox("Visible al público", value=art_sel["publicado"])

                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    guardar = st.form_submit_button("💾 Guardar Cambios", type="primary")
                with col_b2:
                    eliminar = st.form_submit_button("🗑️ Eliminar")

                if guardar:
                    titulo_limpio = e_titulo.strip()
                    supabase.table("articulos").update({
                        "seccion": e_sec,
                        "tipo": e_tipo,
                        "autor": e_autor.strip() or "Redacción El Metropolitano",
                        "fuente": e_fuente.strip() or "El Metropolitano",
                        "rol_autor": e_rol.strip(),
                        "antetitulo": e_ante.strip(),
                        "titulo": titulo_limpio,
                        "bajada": e_bajada.strip(),
                        "cuerpo": e_cuerpo.strip(),
                        "imagen_url": e_img.strip() if e_img.strip() else None,
                        "audio_url": e_aud.strip() if e_aud.strip() else None,
                        "video_url": e_vid.strip() if e_vid.strip() else None,
                        "publicado": e_pub
                    }).eq("id", art_sel["id"]).execute()
                    st.session_state["aviso_edicion"] = f"✅ Cambios guardados con éxito en «{titulo_limpio}»."
                    st.session_state["edicion_guardada_ok"] = True
                    st.rerun()

                if eliminar:
                    supabase.table("articulos").delete().eq("id", art_sel["id"]).execute()
                    st.warning("Artículo eliminado.")
                    st.rerun()
    else:
        st.info("Aún no hay artículos registrados en Supabase.")
