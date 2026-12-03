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
    <p>Sala de Redacción Asistida por IA · Conexión en tiempo real con el-metronews</p>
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

tab_ia, tab_manual, tab_gestion = st.tabs([
    "🤖 Redacción y Curaduría con IA",
    "✍️ Publicación Manual Directa",
    "🗂️ Editar / Gestionar Publicaciones"
])

with tab_ia:
    col_in1, col_in2 = st.columns([1, 2])
    with col_in1:
        modo_ia = st.radio("Modo de trabajo:", [
            "Curaduría de otro medio (Síntesis con atribución)",
            "Redacción propia (Apuntes / Nota de prensa)",
            "Estructura de Entrevista o Reportaje",
            "Columna de Opinión (Pulido de estilo)"
        ])
        fuente_origen = st.text_input("Atribución / Fuente", value="Redacción El Metropolitano")
    with col_in2:
        material_crudo = st.text_area("Pega aquí el texto base o apuntes:", height=220)

    if st.button("✨ Procesar con Gemini", type="primary"):
        if not material_crudo.strip():
            st.error("Pega primero el texto a procesar.")
        else:
            with st.spinner("Redactando bajo el manual de estilo de El Metropolitano..."):
                prompt = f"""
                Eres el editor jefe de 'El Metropolitano', diario digital serio inspirado en El País y El Mundo.
                Modo: {modo_ia}. Fuente: {fuente_origen}.
                Redacta en español neutro, periodístico y preciso. Si es curaduría, sintetiza los hechos atribuyendo a '{fuente_origen}' sin copiar párrafos literales. Divide el cuerpo con \\n\\n.
                Material: {material_crudo}
                """
                try:
                    response = gemini_client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt,
                        config={"response_mime_type": "application/json", "response_schema": BorradorPeriodistico, "temperature": 0.3}
                    )
                    st.session_state["borrador_ia"] = json.loads(response.text)
                    st.session_state["fuente_ia"] = fuente_origen
                except Exception as e:
                    st.error(f"Error con Gemini: {e}")

    if "borrador_ia" in st.session_state:
        st.markdown("---")
        b = st.session_state["borrador_ia"]
        with st.form("form_publicar_ia"):
            c1, c2, c3 = st.columns(3)
            with c1:
                idx_sec = SECCIONES.index(b["seccion_sugerida"]) if b["seccion_sugerida"] in SECCIONES else 0
                sec_final = st.selectbox("Sección", SECCIONES, index=idx_sec)
            with c2:
                tipo_final = st.selectbox("Ubicación en Portada", options=list(TIPOS_PORTADA.keys()), format_func=lambda k: TIPOS_PORTADA[k])
            with c3:
                autor_final = st.text_input("Firma / Autor", value="Daeni Pacheco")

            antetitulo_final = st.text_input("Antetítulo", value=b["antetitulo"])
            titulo_final = st.text_input("Titular", value=b["titulo"])
            bajada_final = st.text_area("Bajada / Sumario", value=b["bajada"], height=80)
            cuerpo_final = st.text_area("Cuerpo del artículo", value=b["cuerpo"], height=260)
            c4, c5 = st.columns(2)
            with c4: img_final = st.text_input("URL de Imagen (opcional)")
            with c5: fuente_final = st.text_input("Etiqueta de Fuente", value=st.session_state.get("fuente_ia", "El Metropolitano"))

            if st.form_submit_button("🚀 Publicar en El Metropolitano", type="primary"):
                res = supabase.table("articulos").insert({
                    "tipo": tipo_final, "seccion": sec_final, "antetitulo": antetitulo_final,
                    "titulo": titulo_final, "bajada": bajada_final, "cuerpo": cuerpo_final,
                    "autor": autor_final, "fuente": fuente_final,
                    "imagen_url": img_final if img_final.strip() else None, "publicado": True
                }).execute()
                if res.data:
                    st.success("¡Artículo publicado en vivo!")
                    del st.session_state["borrador_ia"]

with tab_manual:
    with st.form("form_manual"):
        col1, col2, col3 = st.columns(3)
        with col1: m_sec = st.selectbox("Sección", SECCIONES, key="m_sec")
        with col2: m_tipo = st.selectbox("Ubicación", options=list(TIPOS_PORTADA.keys()), format_func=lambda k: TIPOS_PORTADA[k], key="m_tipo")
        with col3: m_autor = st.text_input("Autor", value="Daeni Pacheco", key="m_autor")
        col4, col5 = st.columns(2)
        with col4: m_rol = st.text_input("Cargo / Rol (para Opinión)")
        with col5: m_ante = st.text_input("Antetítulo")
        m_titulo = st.text_input("Titular")
        m_bajada = st.text_area("Bajada", height=80)
        m_cuerpo = st.text_area("Cuerpo del texto", height=250)
        col6, col7 = st.columns(2)
        with col6: m_img = st.text_input("URL de Imagen")
        with col7: m_audio = st.text_input("URL de Audio MP3 (Podcast)")

        if st.form_submit_button("📤 Publicar Directamente"):
            if m_titulo.strip() and m_bajada.strip():
                supabase.table("articulos").insert({
                    "tipo": m_tipo, "seccion": m_sec, "antetitulo": m_ante, "titulo": m_titulo,
                    "bajada": m_bajada, "cuerpo": m_cuerpo if m_cuerpo.strip() else m_bajada,
                    "autor": m_autor, "rol_autor": m_rol,
                    "imagen_url": m_img if m_img.strip() else None,
                    "audio_url": m_audio if m_audio.strip() else None, "publicado": True
                }).execute()
                st.success("¡Publicado correctamente!")
            else:
                st.error("Titular y bajada son obligatorios.")

with tab_gestion:
    if st.button("🔄 Actualizar lista"): st.rerun()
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
            e_titulo = st.text_input("Titular", value=art_sel["titulo"])
            e_bajada = st.text_area("Bajada", value=art_sel["bajada"], height=80)
            e_cuerpo = st.text_area("Cuerpo", value=art_sel["cuerpo"], height=220)
            e_img = st.text_input("URL Imagen", value=art_sel.get("imagen_url") or "")
            e_pub = st.checkbox("Visible al público", value=art_sel["publicado"])

            col_b1, col_b2 = st.columns(2)
            with col_b1: guardar = st.form_submit_button("💾 Guardar Cambios", type="primary")
            with col_b2: eliminar = st.form_submit_button("🗑️ Eliminar")

            if guardar:
                supabase.table("articulos").update({
                    "seccion": e_sec, "tipo": e_tipo, "autor": e_autor, "titulo": e_titulo,
                    "bajada": e_bajada, "cuerpo": e_cuerpo,
                    "imagen_url": e_img if e_img.strip() else None, "publicado": e_pub
                }).eq("id", art_sel["id"]).execute()
                st.success("Cambios guardados.")
                st.rerun()
            if eliminar:
                supabase.table("articulos").delete().eq("id", art_sel["id"]).execute()
                st.warning("Artículo eliminado.")
                st.rerun()
