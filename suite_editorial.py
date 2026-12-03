import streamlit as st
from supabase import create_client, Client
from google import genai
from pydantic import BaseModel, Field
import json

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
</style>
<div class="header-box">
    <h1>EL METROPOLITANO · Suite Editorial</h1>
    <p>Mesa de Redacción · Publicación Directa y Asistencia Opcional con IA</p>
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

# Inicializar estado de las casillas del editor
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
for k, v in CAMPOS_DEFECTO.items():
    if k not in st.session_state:
        st.session_state[k] = v

tab_editor, tab_gestion = st.tabs([
    "✍️ Redactar y Publicar",
    "🗂️ Editar / Gestionar Publicaciones"
])

# ==========================================
# PESTAÑA 1: EDITOR UNIFICADO (IA OPCIONAL)
# ==========================================
with tab_editor:
    # Bloque opcional de IA colapsable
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
                height=160,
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
                        st.success("¡Casillas rellenadas! Revisa y edita abajo antes de publicar.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error con Gemini: {e}")

    st.markdown("### 📝 Casillas de Redacción")

    # Metadatos de ubicación
    c_meta1, c_meta2, c_meta3 = st.columns(3)
    with c_meta1:
        sec_final = st.selectbox("Sección", SECCIONES, index=st.session_state["ed_seccion_idx"])
    with c_meta2:
        tipo_final = st.selectbox("Ubicación en Portada", options=list(TIPOS_PORTADA.keys()), format_func=lambda k: TIPOS_PORTADA[k])
    with c_meta3:
        autor_final = st.text_input("Firma / Autor", key="ed_autor")

    # Casillas principales de texto
    antetitulo_final = st.text_input(
        "Antetítulo",
        key="ed_antetitulo",
        placeholder="Ej: ANÁLISIS URBANO · EN VIVO"
    )
    titulo_final = st.text_input(
        "Título *",
        key="ed_titulo",
        placeholder="Escribe aquí el titular principal de la noticia..."
    )
    sumario_final = st.text_area(
        "Sumario / Bajada *",
        key="ed_sumario",
        height=90,
        placeholder="Resumen en 1 o 2 líneas que acompaña al titular..."
    )
    cuerpo_final = st.text_area(
        "Cuerpo de la noticia *",
        key="ed_cuerpo",
        height=300,
        placeholder="Escribe o pega aquí el desarrollo completo del artículo. Separa los párrafos con Enter..."
    )

    # Casillas multimedia (Imágenes, Videos y Audio)
    st.markdown("#### 🎬 Multimedia (Opcional)")
    c_med1, c_med2 = st.columns(2)
    with c_med1:
        img_final = st.text_input(
            "🖼️ Añadir Imagen (URL)",
            key="ed_imagen",
            placeholder="https://ejemplo.com/foto.jpg"
        )
        if img_final.strip():
            st.image(img_final.strip(), caption="Vista previa de imagen", use_container_width=True)

    with c_med2:
        video_final = st.text_input(
            "🎥 Añadir Video (URL de YouTube o enlace directo .mp4)",
            key="ed_video",
            placeholder="https://www.youtube.com/watch?v=... o https://.../video.mp4"
        )
        if video_final.strip():
            st.video(video_final.strip())

    with st.expander("⚙️ Opciones adicionales (Fuente, Cargo para Opinión, Audio Podcast)"):
        c_ext1, c_ext2, c_ext3 = st.columns(3)
        with c_ext1:
            fuente_final = st.text_input("Etiqueta de Fuente", key="ed_fuente")
        with c_ext2:
            rol_final = st.text_input("Cargo / Rol (para Opinión)", key="ed_rol", placeholder="Ej: Columnista · El Metropolitano")
        with c_ext3:
            audio_final = st.text_input("🎧 URL Audio MP3 (Podcast)", key="ed_audio", placeholder="https://.../episodio.mp3")

    col_act1, col_act2 = st.columns([3, 1])
    with col_act1:
        if st.button("🚀 Publicar en El Metropolitano", type="primary", use_container_width=True):
            if not titulo_final.strip() or not sumario_final.strip():
                st.error("Las casillas de Título y Sumario son obligatorias para publicar.")
            else:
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
                    "imagen_url": img_final.strip() if img_final.strip() else None,
                    "video_url": video_final.strip() if video_final.strip() else None,
                    "audio_url": audio_final.strip() if audio_final.strip() else None,
                    "publicado": True
                }).execute()
                if res.data:
                    st.success("¡Noticia publicada! Ya está visible en portada.")
                    for k, v in CAMPOS_DEFECTO.items():
                        st.session_state[k] = v
                    st.rerun()
                else:
                    st.error("No se pudo guardar la publicación en Supabase.")

    with col_act2:
        if st.button("🧹 Limpiar casillas", use_container_width=True):
            for k, v in CAMPOS_DEFECTO.items():
                st.session_state[k] = v
            st.rerun()

# ==========================================
# PESTAÑA 2: GESTOR DE PUBLICACIONES
# ==========================================
with tab_gestion:
    if st.button("🔄 Actualizar lista"):
        st.rerun()
    resp = supabase.table("articulos").select("*").order("created_at", desc=True).limit(30).execute()
    articulos = resp.data or []
    if articulos:
        opciones = {f"[{a['id']}] {a['seccion']} · {a['titulo'][:65]}...": a for a in articulos}
        art_sel = opciones[st.selectbox("Selecciona un artículo:", list(opciones.keys()))]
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
                e_autor = st.text_input("Autor", value=art_sel["autor"])

            e_ante = st.text_input("Antetítulo", value=art_sel.get("antetitulo") or "")
            e_titulo = st.text_input("Título", value=art_sel["titulo"])
            e_bajada = st.text_area("Sumario / Bajada", value=art_sel["bajada"], height=80)
            e_cuerpo = st.text_area("Cuerpo", value=art_sel["cuerpo"], height=220)

            e_m1, e_m2 = st.columns(2)
            with e_m1:
                e_img = st.text_input("URL Imagen", value=art_sel.get("imagen_url") or "")
            with e_m2:
                e_vid = st.text_input("URL Video", value=art_sel.get("video_url") or "")

            e_pub = st.checkbox("Visible al público", value=art_sel["publicado"])

            col_b1, col_b2 = st.columns(2)
            with col_b1:
                guardar = st.form_submit_button("💾 Guardar Cambios", type="primary")
            with col_b2:
                eliminar = st.form_submit_button("🗑️ Eliminar")

            if guardar:
                supabase.table("articulos").update({
                    "seccion": e_sec,
                    "tipo": e_tipo,
                    "autor": e_autor,
                    "antetitulo": e_ante,
                    "titulo": e_titulo,
                    "bajada": e_bajada,
                    "cuerpo": e_cuerpo,
                    "imagen_url": e_img.strip() if e_img.strip() else None,
                    "video_url": e_vid.strip() if e_vid.strip() else None,
                    "publicado": e_pub
                }).eq("id", art_sel["id"]).execute()
                st.success("Cambios guardados.")
                st.rerun()

            if eliminar:
                supabase.table("articulos").delete().eq("id", art_sel["id"]).execute()
                st.warning("Artículo eliminado.")
                st.rerun()
