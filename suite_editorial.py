import os
import re
import hmac
import uuid
import urllib.parse
from datetime import datetime, timezone
import streamlit as st
from streamlit_quill import st_quill
from supabase import create_client, Client

st.set_page_config(
    page_title="El Metropolitano — Escritorio Editorial",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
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
    os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im96ZWJqcnVneXFhbWl6eGtoeHp5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYzMDc2MjYsImV4cCI6MjExMTg4MzYyNn0.M-1PKRKW_qAOs0t5AT3bN8uSdNCxLpX7qVNyq6FLnq4"),
)
CODIGO_INVITACION_REDACCION = str(
    st.secrets.get("CODIGO_REDACCION", os.getenv("CODIGO_REDACCION", "ELMETRO2026"))
).strip()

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
    "diarismo": "Noticias · Al Minuto",
    "opinion": "Columna de Opinión",
    "especial": "Especial / Entrevista",
}

MARCADOR_FOTO_RE = re.compile(r"\[\[FOTO_METRO\|(.*?)\|(.*?)\]\]")
FOTO_MD_RE = re.compile(r"!\[(.*?)\]\((https?://[^\s)]+)\)")


def crear_cliente_auth_sesion() -> Client:
    """Cliente independiente por sesión para evitar colisiones de tokens entre usuarios."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def obtener_cliente_supabase() -> Client:
    """Devuelve un cliente Supabase autenticado con el token de la sesión actual (para RLS)."""
    cliente = create_client(SUPABASE_URL, SUPABASE_KEY)
    access_token = st.session_state.get("sb_access_token")
    refresh_token = st.session_state.get("sb_refresh_token")

    if access_token and refresh_token:
        try:
            res_sess = cliente.auth.set_session(access_token, refresh_token)
            if res_sess and res_sess.session:
                st.session_state["sb_access_token"] = res_sess.session.access_token
                st.session_state["sb_refresh_token"] = res_sess.session.refresh_token
        except Exception:
            pass
    return cliente


def es_usuario_columnista() -> bool:
    """True cuando el usuario tiene rol restringido exclusivamente a la sección Opinión."""
    return (st.session_state.get("rol_sistema") or "").strip().lower() == "columnista"


# ==============================================================================
# CONTROL DE ACCESO EDITORIAL (SUPABASE AUTH + PERFILES EDITORIALES + BIO + FOTO)
# ==============================================================================
def verificar_acceso() -> bool:
    if st.session_state.get("autenticado"):
        return True

    st.markdown(
        """
        <div style="max-width: 460px; margin: 2.5rem auto 1rem auto; text-align: center;">
            <h2 style="margin-bottom: 0.2rem; letter-spacing: 0.03em; color: #0F172A;">EL METROPOLITANO</h2>
            <p style="color: #64748B; font-size: 0.95rem;">Escritorio Editorial · Acceso para redactores y columnistas</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, col_centro, _ = st.columns([1.1, 1.8, 1.1])
    with col_centro:
        tab_login, tab_registro = st.tabs(["🔑 Iniciar sesión", "✍️ Registrarse como redactor"])

        with tab_login:
            with st.form("form_login_editorial"):
                identificador = st.text_input(
                    "Correo electrónico (o usuario)",
                    placeholder="redactor@elmetropolitano.com",
                ).strip().lower()
                clave = st.text_input("Contraseña", type="password")
                ingresar = st.form_submit_button("Entrar al escritorio", type="primary", use_container_width=True)

                if ingresar:
                    if not identificador or not clave:
                        st.warning("Ingresa tu correo y contraseña.")
                    elif "@" in identificador:
                        try:
                            sb_auth = crear_cliente_auth_sesion()
                            res_auth = sb_auth.auth.sign_in_with_password(
                                {"email": identificador, "password": clave}
                            )
                            user = res_auth.user
                            session = res_auth.session
                            if not user:
                                st.error("No se pudo iniciar sesión. Verifica tus credenciales.")
                            else:
                                nombre_redactor = (
                                    (user.user_metadata or {}).get("nombre_completo")
                                    or identificador.split("@")[0]
                                )
                                cargo_editorial = (user.user_metadata or {}).get("rol_editorial") or "Redactor"
                                bio_redactor = (user.user_metadata or {}).get("bio") or ""
                                foto_redactor = (user.user_metadata or {}).get("foto_url") or ""
                                rol_sistema = (
                                    "columnista"
                                    if "columnista" in cargo_editorial.lower()
                                    else "admin"
                                )

                                # 1. Consultar tabla perfiles_editoriales (RLS + roles + bio + foto)
                                try:
                                    res_perf_ed = (
                                        sb_auth.table("perfiles_editoriales")
                                        .select("*")
                                        .eq("user_id", user.id)
                                        .execute()
                                    )
                                    if res_perf_ed.data:
                                        p_ed = res_perf_ed.data[0]
                                        rol_sistema = (p_ed.get("rol") or rol_sistema).strip().lower()
                                        nombre_redactor = p_ed.get("nombre_firma") or nombre_redactor
                                        cargo_editorial = p_ed.get("cargo_firma") or (
                                            "Columnista" if rol_sistema == "columnista" else cargo_editorial
                                        )
                                        bio_redactor = p_ed.get("bio") or bio_redactor
                                        foto_redactor = p_ed.get("foto_url") or foto_redactor
                                except Exception:
                                    pass

                                # 2. Respaldo en perfiles_redactores si existe
                                try:
                                    res_perf = (
                                        sb_auth.table("perfiles_redactores")
                                        .select("*")
                                        .eq("id", user.id)
                                        .execute()
                                    )
                                    if res_perf.data:
                                        perfil = res_perf.data[0]
                                        nombre_redactor = perfil.get("nombre_completo") or nombre_redactor
                                        cargo_editorial = perfil.get("rol_editorial") or cargo_editorial
                                        if "columnista" in cargo_editorial.lower() and rol_sistema != "admin":
                                            rol_sistema = "columnista"
                                except Exception:
                                    pass

                                st.session_state["autenticado"] = True
                                st.session_state["user_id"] = user.id
                                st.session_state["usuario_actual"] = identificador
                                st.session_state["nombre_redactor"] = nombre_redactor
                                st.session_state["rol_redactor"] = cargo_editorial
                                st.session_state["rol_sistema"] = rol_sistema
                                st.session_state["bio_redactor"] = bio_redactor
                                st.session_state["foto_redactor"] = foto_redactor
                                if session:
                                    st.session_state["sb_access_token"] = session.access_token
                                    st.session_state["sb_refresh_token"] = session.refresh_token

                                st.session_state["wp_vista_activa"] = (
                                    "Añadir nueva" if rol_sistema == "columnista" else "Portada y Analítica"
                                )
                                st.rerun()
                        except Exception as exc:
                            msg = str(exc)
                            if "Email not confirmed" in msg:
                                st.warning("Tu correo aún no está confirmado. Revisa tu bandeja o pide al editor activar tu cuenta.")
                            else:
                                st.error("Correo o contraseña incorrectos.")
                    else:
                        usuarios = st.secrets.get("usuarios", {})
                        datos_usuario = usuarios.get(identificador)
                        if datos_usuario and hmac.compare_digest(clave, str(datos_usuario.get("clave", ""))):
                            cargo_local = datos_usuario.get("rol", "Redactor")
                            rol_local = "columnista" if "columnista" in cargo_local.lower() else "admin"
                            st.session_state["autenticado"] = True
                            st.session_state["user_id"] = None
                            st.session_state["usuario_actual"] = identificador
                            st.session_state["nombre_redactor"] = datos_usuario.get("nombre", identificador)
                            st.session_state["rol_redactor"] = cargo_local
                            st.session_state["rol_sistema"] = rol_local
                            st.session_state["bio_redactor"] = datos_usuario.get("bio", "")
                            st.session_state["foto_redactor"] = datos_usuario.get("foto_url", "")
                            st.session_state["wp_vista_activa"] = (
                                "Añadir nueva" if rol_local == "columnista" else "Portada y Analítica"
                            )
                            st.rerun()
                        else:
                            st.error("Usuario o contraseña incorrectos.")

        with tab_registro:
            with st.form("form_registro_redactor"):
                reg_nombre = st.text_input(
                    "Nombre y apellido (como aparecerá en tu firma)",
                    placeholder="Ej. María Isabel Barrios",
                ).strip()
                reg_rol = st.selectbox(
                    "Perfil editorial",
                    options=["Columnista", "Redactor"],
                    index=0,
                )
                reg_bio = st.text_area(
                    "Biografía breve de autor (opcional, podrás editarla luego)",
                    height=80,
                    placeholder="Ej. Economista y profesora universitaria. Analista de políticas públicas.",
                ).strip()
                reg_email = st.text_input(
                    "Correo electrónico",
                    placeholder="nombre@correo.com",
                ).strip().lower()
                reg_clave = st.text_input(
                    "Crea una contraseña (mínimo 6 caracteres)",
                    type="password",
                )
                reg_clave_conf = st.text_input(
                    "Repite la contraseña",
                    type="password",
                )
                reg_codigo = st.text_input(
                    "Código interno de redacción",
                    type="password",
                    placeholder="Solicítalo al Editor Jefe",
                ).strip()

                registrar = st.form_submit_button("Crear mi cuenta", type="primary", use_container_width=True)

                if registrar:
                    if not reg_nombre or not reg_email or not reg_clave:
                        st.warning("Completa tu nombre, correo y contraseña.")
                    elif "@" not in reg_email:
                        st.warning("Ingresa un correo electrónico válido.")
                    elif len(reg_clave) < 6:
                        st.warning("La contraseña debe tener al menos 6 caracteres.")
                    elif reg_clave != reg_clave_conf:
                        st.error("Las contraseñas no coinciden.")
                    elif not hmac.compare_digest(reg_codigo, CODIGO_INVITACION_REDACCION):
                        st.error("El código de redacción es incorrecto.")
                    else:
                        try:
                            sb_auth = crear_cliente_auth_sesion()
                            res_signup = sb_auth.auth.sign_up(
                                {
                                    "email": reg_email,
                                    "password": reg_clave,
                                    "options": {
                                        "data": {
                                            "nombre_completo": reg_nombre,
                                            "rol_editorial": reg_rol,
                                            "bio": reg_bio,
                                        }
                                    },
                                }
                            )
                            user = res_signup.user
                            session = res_signup.session
                            rol_sistema_reg = "columnista" if reg_rol == "Columnista" else "admin"

                            if user:
                                try:
                                    sb_auth.table("perfiles_editoriales").insert(
                                        {
                                            "user_id": user.id,
                                            "email": reg_email,
                                            "rol": rol_sistema_reg,
                                            "nombre_firma": reg_nombre,
                                            "cargo_firma": reg_rol,
                                            "bio": reg_bio or None,
                                        }
                                    ).execute()
                                except Exception:
                                    pass

                                try:
                                    sb_auth.table("perfiles_redactores").insert(
                                        {
                                            "id": user.id,
                                            "email": reg_email,
                                            "nombre_completo": reg_nombre,
                                            "rol_editorial": reg_rol,
                                            "aprobado": True,
                                        }
                                    ).execute()
                                except Exception:
                                    pass

                                if session:
                                    st.session_state["autenticado"] = True
                                    st.session_state["user_id"] = user.id
                                    st.session_state["usuario_actual"] = reg_email
                                    st.session_state["nombre_redactor"] = reg_nombre
                                    st.session_state["rol_redactor"] = reg_rol
                                    st.session_state["rol_sistema"] = rol_sistema_reg
                                    st.session_state["bio_redactor"] = reg_bio
                                    st.session_state["foto_redactor"] = ""
                                    st.session_state["sb_access_token"] = session.access_token
                                    st.session_state["sb_refresh_token"] = session.refresh_token
                                    st.session_state["wp_vista_activa"] = (
                                        "Añadir nueva" if rol_sistema_reg == "columnista" else "Portada y Analítica"
                                    )
                                    st.rerun()
                                else:
                                    st.success(
                                        "✅ Cuenta creada. Revisa tu correo para confirmar el enlace y luego inicia sesión en la primera pestaña."
                                    )
                            else:
                                st.error("No se pudo completar el registro. Intenta nuevamente.")
                        except Exception as exc:
                            err_txt = str(exc)
                            if "User already registered" in err_txt or "already been registered" in err_txt:
                                st.error("Este correo ya está registrado. Inicia sesión en la primera pestaña.")
                            else:
                                st.error(f"Error al registrar cuenta: {err_txt}")

    return False


if not verificar_acceso():
    st.stop()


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
    .wp-badge-vistas {
        background: #EFF6FF;
        color: #1D4ED8;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        border: 1px solid #BFDBFE;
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
    .sb-avatar-autor {
        width: 56px;
        height: 56px;
        border-radius: 999px;
        object-fit: cover;
        border: 2px solid #1D4ED8;
        display: block;
        margin-bottom: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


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
    lineas.append(
        "🔗 Lee la columna completa en el enlace de nuestra biografía."
        if seccion == "Opinión"
        else "🔗 Lee la noticia completa en el enlace de nuestra biografía."
    )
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
        query = supabase.table("articulos").select("*").order("created_at", desc=True)

        if es_usuario_columnista():
            query = query.eq("seccion", "Opinión")
            uid = st.session_state.get("user_id")
            if uid:
                query = query.eq("user_id", uid)
            else:
                nombre_col = (st.session_state.get("nombre_redactor") or "").strip()
                if nombre_col:
                    query = query.eq("autor", nombre_col)

        respuesta = query.execute()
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
    if es_usuario_columnista():
        st.error("Los perfiles de columnista no tienen permisos para eliminar entradas.")
        return False
    try:
        supabase = obtener_cliente_supabase()
        supabase.table("articulos").delete().eq("id", articulo_id).execute()
        return True
    except Exception as exc:
        st.error(f"Error al eliminar la entrada en Supabase: {exc}")
        return False


def aplicar_cascada_portada(articulo_id, tipo_nuevo: str, publicado: bool) -> None:
    if es_usuario_columnista() or not publicado or tipo_nuevo not in ("principal", "secundaria"):
        return

    try:
        supabase = obtener_cliente_supabase()

        if tipo_nuevo == "principal":
            res_prin = (
                supabase.table("articulos")
                .select("id")
                .eq("publicado", True)
                .eq("tipo", "principal")
                .neq("id", articulo_id)
                .order("created_at", desc=True)
                .execute()
            )
            principales_previas = res_prin.data or []
            if principales_previas:
                ids_prin = [a["id"] for a in principales_previas]
                supabase.table("articulos").update({"tipo": "secundaria"}).in_("id", ids_prin).execute()

        res_sec = (
            supabase.table("articulos")
            .select("id")
            .eq("publicado", True)
            .eq("tipo", "secundaria")
            .neq("id", articulo_id)
            .order("created_at", desc=True)
            .execute()
        )
        secundarias_previas = res_sec.data or []
        cupo_restante_sec = 1 if tipo_nuevo == "secundaria" else 2

        if len(secundarias_previas) > cupo_restante_sec:
            excedentes = secundarias_previas[cupo_restante_sec:]
            ids_exc = [a["id"] for a in excedentes]
            supabase.table("articulos").update({"tipo": "diarismo"}).in_("id", ids_exc).execute()

    except Exception as exc:
        st.warning(f"La nota se guardó, pero hubo un aviso al reordenar la portada: {exc}")


# ==============================================================================
# GESTIÓN DE AUTORES (CON FIRMA AUTOMÁTICA DEL REDACTOR O COLUMNISTA)
# ==============================================================================
def obtener_lista_autores(articulos: list[dict] | None = None) -> list[str]:
    autores = []
    nombre_sesion = (st.session_state.get("nombre_redactor") or "").strip()
    candidatos_base = (
        ([nombre_sesion] if nombre_sesion else [])
        + st.session_state.get("autores_personalizados", [])
        + AUTORES_PREDETERMINADOS
    )
    for candidato in candidatos_base:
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
    nombre_sesion = (st.session_state.get("nombre_redactor") or "").strip()

    if es_usuario_columnista() and nombre_sesion:
        return st.text_input(
            "Autor de la columna",
            value=autor_actual.strip() or nombre_sesion,
            disabled=True,
            key=f"wp_autor_col_{scope}",
        ).strip()

    lista = obtener_lista_autores(st.session_state.get("articulos_cache", []))
    opcion_nuevo = "➕ Agregar nuevo autor..."
    opciones = lista + [opcion_nuevo]

    autor_limpio = (autor_actual or nombre_sesion).strip()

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
# CONVERSIÓN DE FORMATO SUPABASE <-> HTML DE QUILL
# ==============================================================================
def formato_metro_a_quill_html(texto_metro: str) -> str:
    if not texto_metro or not texto_metro.strip():
        return ""
    bloques = [b.strip() for b in re.split(r"\n{2,}", texto_metro) if b.strip()]
    partes = []

    for b in bloques:
        m_md = FOTO_MD_RE.fullmatch(b)
        m_int = MARCADOR_FOTO_RE.fullmatch(b)
        if m_md or m_int:
            pie, url = m_md.groups() if m_md else (m_int.group(2), m_int.group(1))
            partes.append(f'<p><img src="{url}" alt="{pie}"></p>')
            if pie.strip():
                partes.append(f"<p><em>{pie.strip()}</em></p>")
        elif b.startswith("## "):
            partes.append(f"<h2>{b[3:].strip()}</h2>")
        elif b.startswith("### "):
            partes.append(f"<h3>{b[4:].strip()}</h3>")
        elif b.startswith("> "):
            partes.append(f"<blockquote>{b[2:].strip()}</blockquote>")
        else:
            linea = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", b)
            linea = re.sub(r"\*(.+?)\*", r"<em>\1</em>", linea)
            linea = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2">\1</a>', linea)
            partes.append(f"<p>{linea}</p>")

    return "".join(partes)


def quill_html_a_formato_metro(html_quill: str) -> str:
    if not html_quill or not html_quill.strip():
        return ""

    txt = html_quill

    txt = re.sub(
        r'<p>\s*<img[^>]+src="([^"]+)"[^>]*>\s*</p>\s*<p>\s*<em>(.*?)</em>\s*</p>',
        lambda m: f"\n\n![{re.sub(r'<[^>]+>', '', m.group(2)).strip()}]({m.group(1).strip()})\n\n",
        txt,
        flags=re.IGNORECASE | re.DOTALL,
    )

    txt = re.sub(
        r'<img[^>]+src="([^"]+)"[^>]*>',
        lambda m: f"\n\n![]({m.group(1).strip()})\n\n",
        txt,
        flags=re.IGNORECASE,
    )

    txt = re.sub(r'<a[^>]*href="(.*?)"[^>]*>(.*?)</a>', r"[\2](\1)", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<strong>(.*?)</strong>", r"**\1**", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<b>(.*?)</b>", r"**\1**", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<em>(.*?)</em>", r"*\1*", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<i>(.*?)</i>", r"*\1*", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n\n## \1\n\n", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n\n### \1\n\n", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", r"\n\n> \1\n\n", txt, flags=re.IGNORECASE | re.DOTALL)

    txt = re.sub(r"<li[^>]*>(.*?)</li>", r"\n- \1", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"</?(ul|ol)[^>]*>", "\n", txt, flags=re.IGNORECASE)

    txt = re.sub(r"<br\s*/?>", "\n", txt, flags=re.IGNORECASE)
    txt = re.sub(r"</p>\s*<p[^>]*>", "\n\n", txt, flags=re.IGNORECASE)
    txt = re.sub(r"<p[^>]*>", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"</p>", "\n\n", txt, flags=re.IGNORECASE)

    txt = re.sub(r"<(?!/?u\b)[^>]+>", "", txt, flags=re.IGNORECASE)
    txt = (
        txt.replace("&nbsp;", " ")
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
    )
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


# ==============================================================================
# EDITOR VISUAL ESTILO WORDPRESS CON ST_QUILL + INSERCIÓN DE FOTOS CON PIE DE FOTO
# ==============================================================================
def render_editor_quill_wordpress(scope: str, html_inicial: str) -> str:
    key_seed = f"wp_quill_seed_{scope}"
    key_ver = f"wp_quill_ver_{scope}"
    st.session_state.setdefault(key_seed, html_inicial)
    st.session_state.setdefault(key_ver, 0)

    solo_opinion = es_usuario_columnista()
    c_lbl, c_img_btn, c_clr = st.columns([3.5, 2.2, 1.3], vertical_alignment="center")
    with c_lbl:
        st.markdown("**Cuerpo de la columna**" if solo_opinion else "**Cuerpo de la noticia**")

    with c_img_btn:
        with st.popover("🖼️ Insertar foto con pie de foto", use_container_width=True):
            st.caption("Sube una imagen a Supabase y agrégala al cuerpo con su leyenda:")
            foto_subida = st.file_uploader(
                "Archivo (JPG, PNG, WebP)",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"q_img_file_{scope}",
            )
            foto_pie = st.text_input(
                "Pie de foto o crédito",
                placeholder="Ej. Vista del acto en Caracas. Foto: Cortesía",
                key=f"q_img_pie_{scope}",
            )
            if st.button("Insertar foto en el editor", type="primary", key=f"q_img_add_{scope}", use_container_width=True):
                if foto_subida is None:
                    st.warning("Selecciona una imagen primero.")
                else:
                    with st.spinner("Subiendo imagen..."):
                        url_pub = subir_a_storage(foto_subida)
                    if url_pub:
                        actual_html = st.session_state.get(f"wp_quill_live_{scope}") or st.session_state[key_seed]
                        bloque_foto = f'<p><img src="{url_pub}" alt="{foto_pie.strip()}"></p>'
                        if foto_pie.strip():
                            bloque_foto += f"<p><em>{foto_pie.strip()}</em></p>"
                        bloque_foto += "<p><br></p>"
                        st.session_state[key_seed] = actual_html + bloque_foto
                        st.session_state[key_ver] += 1
                        st.rerun()

    with c_clr:
        if st.button("🗑️ Limpiar cuerpo", key=f"wp_clear_{scope}", use_container_width=True):
            st.session_state[key_seed] = ""
            st.session_state[f"wp_quill_live_{scope}"] = ""
            st.session_state[key_ver] += 1
            st.rerun()

    ver = st.session_state[key_ver]
    contenido_html = st_quill(
        value=st.session_state[key_seed],
        html=True,
        toolbar=[
            ["bold", "italic", "underline", "strike"],
            [{"header": 2}, {"header": 3}],
            ["blockquote"],
            [{"list": "ordered"}, {"list": "bullet"}],
            ["link", "image"],
            ["clean"],
        ],
        placeholder="Redacta aquí tu texto. Selecciona cualquier fragmento para aplicar negrita, cursiva, subtítulos o citas...",
        key=f"quill_widget_{scope}_{ver}",
    )

    if contenido_html is not None:
        st.session_state[f"wp_quill_live_{scope}"] = contenido_html
        return contenido_html
    return st.session_state.get(f"wp_quill_live_{scope}", st.session_state[key_seed])


# ==============================================================================
# FORMULARIO UNIFICADO ESTILO WORDPRESS (NUEVA ENTRADA Y EDICIÓN)
# ==============================================================================
def render_formulario_wordpress(articulo_existente: dict | None = None):
    es_edicion = articulo_existente is not None
    solo_opinion = es_usuario_columnista()
    art_id = articulo_existente["id"] if es_edicion else "nuevo"
    scope = f"editar_{art_id}" if es_edicion else "nueva_entrada"

    if solo_opinion:
        st.info("✍️ **Modo Columnista activo:** tus publicaciones se asignan directamente a la sección **Opinión**.")

    if es_edicion and st.session_state.get("wp_id_cargado") != art_id:
        st.session_state["wp_id_cargado"] = art_id
        html_precargado = formato_metro_a_quill_html(articulo_existente.get("cuerpo") or "")
        st.session_state[f"wp_quill_seed_{scope}"] = html_precargado
        st.session_state[f"wp_quill_live_{scope}"] = html_precargado
        st.session_state[f"wp_quill_ver_{scope}"] = st.session_state.get(f"wp_quill_ver_{scope}", 0) + 1

    alerta_superior = st.empty()

    col_lienzo, col_inspector = st.columns([7, 3], gap="large")

    with col_lienzo:
        if es_edicion:
            col_top_ed1, col_top_ed2 = st.columns([3, 1])
            with col_top_ed1:
                st.markdown(f"### Editando columna #{art_id}" if solo_opinion else f"### Editando entrada #{art_id}")
            with col_top_ed2:
                if st.button("← Volver a entradas", key=f"wp_volver_{scope}", use_container_width=True):
                    st.session_state["wp_vista_activa"] = "Todas las entradas"
                    st.session_state.pop("wp_articulo_seleccionado", None)
                    st.session_state.pop("wp_id_cargado", None)
                    st.rerun()

        antetitulo = st.text_input(
            "Antetítulo / Cintillo superior (opcional)",
            value=(articulo_existente.get("antetitulo") or "") if es_edicion else "",
            placeholder="Ej. ANÁLISIS · PUNTO DE VISTA · TRIBUNA" if solo_opinion else "Ej. EXCLUSIVA · POLÍTICA · DEPORTES",
            key=f"wp_antetitulo_{scope}",
        )

        titulo = st.text_input(
            "Título de la columna" if solo_opinion else "Titular",
            value=(articulo_existente.get("titulo") or "") if es_edicion else "",
            placeholder="Escribe aquí el título de tu columna..." if solo_opinion else "Escribe aquí el titular de la noticia...",
            key=f"wp_titulo_{scope}",
        )

        bajada = st.text_area(
            "Sumario / Bajada (resumen que aparece debajo del titular y en portada)",
            value=(articulo_existente.get("bajada") or "") if es_edicion else "",
            height=90,
            placeholder="Escribe una síntesis breve de 2 o 3 líneas antes del cuerpo del texto...",
            key=f"wp_bajada_{scope}",
        )

        html_editor = render_editor_quill_wordpress(
            scope=scope,
            html_inicial=formato_metro_a_quill_html(articulo_existente.get("cuerpo") or "") if es_edicion else "",
        )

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
                "💾 Actualizar columna"
                if (es_edicion and solo_opinion)
                else (
                    "💾 Actualizar entrada"
                    if es_edicion
                    else (
                        "🚀 Publicar columna"
                        if (publicado and solo_opinion)
                        else ("🚀 Publicar entrada" if publicado else "📝 Guardar borrador")
                    )
                )
            )
            guardar_click = st.button(
                texto_boton,
                type="primary",
                key=f"wp_btn_submit_{scope}",
                use_container_width=True,
            )

            if es_edicion and not solo_opinion:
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
            if solo_opinion:
                st.selectbox(
                    "Sección (asignada por rol)",
                    ["Opinión"],
                    index=0,
                    disabled=True,
                    key=f"wp_sec_col_{scope}",
                )
                st.selectbox(
                    "Formato editorial",
                    ["opinion"],
                    index=0,
                    format_func=lambda t: ETIQUETAS_TIPO.get(t, t),
                    disabled=True,
                    key=f"wp_tipo_col_{scope}",
                )
                seccion = "Opinión"
                tipo = "opinion"
            else:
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

        # BLOQUE DE AUTORÍA, BIOGRAFÍA EDITABLE Y FOTO DEL AUTOR
        with st.container(border=True):
            st.markdown("#### Autoría y biografía")
            autor = selector_autor_wordpress(
                autor_actual=(articulo_existente.get("autor") or "") if es_edicion else "",
                scope=scope,
            )
            rol_por_defecto = "Columnista" if solo_opinion else st.session_state.get("rol_redactor", "Redactor")
            rol_autor = st.text_input(
                "Cargo o descripción breve del autor",
                value=(articulo_existente.get("rol_autor") or "") if es_edicion else rol_por_defecto,
                placeholder="Ej. Economista / Profesor universitario / Columnista",
                key=f"wp_rol_{scope}",
            )

            bio_perfil = (st.session_state.get("bio_redactor") or "").strip()
            foto_perfil = (st.session_state.get("foto_redactor") or "").strip()

            bio_inicial_art = (
                (articulo_existente.get("bio_autor") or "").strip() or bio_perfil
                if es_edicion
                else bio_perfil
            )
            foto_inicial_art = (
                (articulo_existente.get("foto_autor") or "").strip() or foto_perfil
                if es_edicion
                else foto_perfil
            )

            valor_defecto_bio = (
                bool(articulo_existente.get("mostrar_bio"))
                if es_edicion
                else (solo_opinion and bool(bio_perfil or foto_perfil))
            )
            mostrar_bio = st.toggle(
                "Mostrar biografía y foto al final del artículo",
                value=valor_defecto_bio,
                key=f"wp_mostrar_bio_{scope}",
            )

            bio_articulo_editada = bio_inicial_art
            foto_articulo_archivo = None
            foto_articulo_url = foto_inicial_art

            if mostrar_bio:
                bio_articulo_editada = st.text_area(
                    "Biografía en este artículo (editable)",
                    value=bio_inicial_art,
                    height=85,
                    placeholder="Edita aquí la reseña para esta entrada o cárgala desde tu perfil...",
                    key=f"wp_bio_art_{scope}",
                ).strip()

                foto_articulo_archivo = st.file_uploader(
                    "Foto del autor para esta nota (opcional)",
                    type=["png", "jpg", "jpeg", "webp"],
                    key=f"wp_foto_autor_file_{scope}",
                )
                foto_articulo_url = st.text_input(
                    "O URL de foto del autor",
                    value=foto_inicial_art,
                    placeholder="https://...",
                    key=f"wp_foto_autor_url_{scope}",
                ).strip()

                if foto_articulo_archivo:
                    st.image(foto_articulo_archivo, width=72)
                elif foto_articulo_url:
                    st.image(foto_articulo_url, width=72)

                if not bio_articulo_editada and not foto_articulo_archivo and not foto_articulo_url:
                    st.warning("⚠️ Escribe una biografía o sube una foto para mostrar la tarjeta de autor.")

        with st.container(border=True):
            st.markdown("#### Imagen destacada (opcional)")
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

        if not solo_opinion:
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
        else:
            archivo_audio = None
            url_audio_manual = (articulo_existente.get("audio_url") or "") if es_edicion else ""

    if guardar_click:
        cuerpo_limpio = quill_html_a_formato_metro(html_editor).strip()

        if not titulo.strip():
            alerta_superior.warning("⚠️ Añade un **Título** antes de publicar o guardar.")
        elif not autor.strip():
            alerta_superior.warning("⚠️ Selecciona o escribe un **Autor** para la entrada.")
        elif not cuerpo_limpio:
            alerta_superior.warning("⚠️ El **Cuerpo del texto** no puede estar vacío.")
        else:
            with st.spinner("Guardando en El Metropolitano..."):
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
                foto_autor_final = (
                    subir_a_storage(foto_articulo_archivo)
                    if (mostrar_bio and foto_articulo_archivo)
                    else (foto_articulo_url if mostrar_bio else "")
                )

                seccion_final = "Opinión" if solo_opinion else seccion
                tipo_final = "opinion" if solo_opinion else tipo

                bio_final_art = bio_articulo_editada if mostrar_bio else ""
                activar_bio_final = bool(mostrar_bio and (bio_final_art or foto_autor_final))

                payload = {
                    "titulo": titulo.strip(),
                    "antetitulo": antetitulo.strip() or None,
                    "bajada": bajada.strip(),
                    "cuerpo": cuerpo_limpio,
                    "seccion": seccion_final,
                    "tipo": tipo_final,
                    "autor": autor.strip(),
                    "rol_autor": rol_autor.strip() or None,
                    "imagen_url": imagen_final or None,
                    "audio_url": audio_final or None,
                    "publicado": publicado,
                    "mostrar_bio": activar_bio_final,
                    "bio_autor": bio_final_art or None,
                    "foto_autor": foto_autor_final or None,
                }

                if st.session_state.get("user_id") and not es_edicion:
                    payload["user_id"] = st.session_state["user_id"]

                if es_edicion:
                    art_guardado = actualizar_articulo(art_id, payload)
                    if art_guardado:
                        aplicar_cascada_portada(art_id, tipo_final, publicado)
                        st.session_state["wp_flash_msg"] = "✅ Entrada actualizada correctamente en El Metropolitano."
                        if publicado:
                            st.session_state["wp_articulo_difundir"] = art_guardado
                        st.session_state["wp_id_cargado"] = None
                        cargar_articulos()
                        st.rerun()
                else:
                    art_creado = guardar_articulo(payload)
                    if art_creado:
                        nuevo_id = art_creado.get("id")
                        if nuevo_id:
                            aplicar_cascada_portada(nuevo_id, tipo_final, publicado)
                        st.session_state["wp_flash_msg"] = (
                            "✅ Publicada correctamente en la sección Opinión de El Metropolitano."
                            if (publicado and solo_opinion)
                            else (
                                "✅ Entrada publicada correctamente en El Metropolitano."
                                if publicado
                                else "📝 Borrador guardado correctamente en El Metropolitano."
                            )
                        )
                        if publicado:
                            st.session_state["wp_articulo_difundir"] = art_creado
                        st.session_state[f"wp_quill_seed_{scope}"] = ""
                        st.session_state[f"wp_quill_live_{scope}"] = ""
                        st.session_state[f"wp_quill_ver_{scope}"] = st.session_state.get(f"wp_quill_ver_{scope}", 0) + 1
                        cargar_articulos()
                        st.rerun()


# ==============================================================================
# MÓDULO DE PORTADA Y ANALÍTICA (SOLO PARA ADMINISTRADORES / REDACCIÓN)
# ==============================================================================
def render_modulo_portada_analitica(articulos: list[dict]):
    publicados = [a for a in articulos if a.get("publicado")]
    total_vistas = sum(int(a.get("vistas") or 0) for a in publicados)
    promedio_vistas = round(total_vistas / len(publicados), 1) if publicados else 0

    col_h1, col_h2 = st.columns([4, 1], vertical_alignment="center")
    with col_h1:
        st.subheader("📊 Portada y Analítica en Vivo")
    with col_h2:
        if st.button("🔄 Actualizar datos", use_container_width=True):
            cargar_articulos()
            st.rerun()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Entradas publicadas", len(publicados))
    m2.metric("Visualizaciones totales", f"{total_vistas:,}".replace(",", "."))
    m3.metric("Promedio por nota", promedio_vistas)
    m4.metric("Borradores guardados", len(articulos) - len(publicados))

    st.divider()

    st.markdown("### 🗞️ Distribución actual en Portada")
    principal_actual = next((a for a in publicados if a.get("tipo") == "principal"), None)
    secundarias_actuales = [a for a in publicados if a.get("tipo") == "secundaria"][:2]
    al_minuto_actuales = [a for a in publicados if a.get("tipo") == "diarismo"][:5]

    col_prin, col_sec = st.columns(2, gap="large")

    with col_prin:
        with st.container(border=True):
            st.markdown("#### ⭐ Primera Plana (Apertura Principal)")
            if principal_actual:
                vistas_p = int(principal_actual.get("vistas") or 0)
                st.markdown(f"**{principal_actual.get('titulo', 'Sin título')}**")
                st.caption(
                    f"{principal_actual.get('seccion', 'General')} · Por {principal_actual.get('autor', 'Redacción')} · "
                    f"👁️ **{vistas_p}** vistas"
                )
                c_btn1, c_btn2 = st.columns(2)
                with c_btn1:
                    if st.button("✏️ Editar apertura", key=f"dash_edit_p_{principal_actual['id']}", use_container_width=True):
                        st.session_state["wp_articulo_seleccionado"] = principal_actual["id"]
                        st.session_state["wp_vista_activa"] = "Editar entrada"
                        st.session_state.pop("wp_id_cargado", None)
                        st.rerun()
                with c_btn2:
                    st.link_button(
                        "Ver en web ↗",
                        construir_url_articulo(principal_actual["id"]),
                        use_container_width=True,
                    )
            else:
                st.info("No hay ninguna nota asignada como Principal en este momento.")

    with col_sec:
        with st.container(border=True):
            st.markdown("#### 📌 Notas Secundarias en Portada (2 cupos)")
            if secundarias_actuales:
                for idx, sec in enumerate(secundarias_actuales, start=1):
                    vistas_s = int(sec.get("vistas") or 0)
                    c_s1, c_s2 = st.columns([4, 1.3], vertical_alignment="center")
                    with c_s1:
                        st.markdown(f"**{idx}. {sec.get('titulo', 'Sin título')}**")
                        st.caption(f"{sec.get('seccion', 'General')} · 👁️ **{vistas_s}** vistas")
                    with c_s2:
                        if st.button("✏️ Editar", key=f"dash_edit_s_{sec['id']}", use_container_width=True):
                            st.session_state["wp_articulo_seleccionado"] = sec["id"]
                            st.session_state["wp_vista_activa"] = "Editar entrada"
                            st.session_state.pop("wp_id_cargado", None)
                            st.rerun()
            else:
                st.info("No hay notas asignadas como Secundaria en este momento.")

    with st.container(border=True):
        st.markdown("#### ⚡ Noticias · Al Minuto (Top 5 en barra lateral)")
        if al_minuto_actuales:
            for idx, dia in enumerate(al_minuto_actuales, start=1):
                vistas_d = int(dia.get("vistas") or 0)
                c_d1, c_d2 = st.columns([5, 1], vertical_alignment="center")
                with c_d1:
                    st.markdown(
                        f"**{idx}.** {dia.get('titulo', 'Sin título')} "
                        f"<span class='wp-badge-vistas'>👁️ {vistas_d} vistas</span>",
                        unsafe_allow_html=True,
                    )
                with c_d2:
                    if st.button("✏️ Editar", key=f"dash_edit_d_{dia['id']}", use_container_width=True):
                        st.session_state["wp_articulo_seleccionado"] = dia["id"]
                        st.session_state["wp_vista_activa"] = "Editar entrada"
                        st.session_state.pop("wp_id_cargado", None)
                        st.rerun()
        else:
            st.caption("Aún no hay notas en Al Minuto.")

    st.divider()

    col_ult, col_top = st.columns([1.35, 1], gap="large")

    with col_ult:
        st.markdown("### 🕒 Últimas entradas publicadas")
        ultimas = publicados[:10]
        if not ultimas:
            st.info("Aún no hay entradas publicadas.")
        else:
            for art in ultimas:
                vistas_u = int(art.get("vistas") or 0)
                fecha_u = (art.get("created_at") or "")[:16].replace("T", " ")
                with st.container(border=True):
                    cu1, cu2 = st.columns([4.5, 1.2], vertical_alignment="center")
                    with cu1:
                        st.markdown(
                            f"**{art.get('titulo', 'Sin título')}** &nbsp; "
                            f"<span class='wp-badge-vistas'>👁️ {vistas_u}</span>",
                            unsafe_allow_html=True,
                        )
                        st.caption(
                            f"{art.get('seccion', 'General')} · {ETIQUETAS_TIPO.get(art.get('tipo', ''), '')} · "
                            f"Por {art.get('autor', 'Redacción')} ({fecha_u})"
                        )
                    with cu2:
                        if st.button("✏️ Editar", key=f"dash_ult_{art['id']}", use_container_width=True):
                            st.session_state["wp_articulo_seleccionado"] = art["id"]
                            st.session_state["wp_vista_activa"] = "Editar entrada"
                            st.session_state.pop("wp_id_cargado", None)
                            st.rerun()

    with col_top:
        st.markdown("### 🔥 Más leídas del portal")
        mas_leidas = sorted(publicados, key=lambda x: int(x.get("vistas") or 0), reverse=True)[:8]
        if not mas_leidas:
            st.info("Sin datos de lectura todavía.")
        else:
            for pos, art in enumerate(mas_leidas, start=1):
                vistas_m = int(art.get("vistas") or 0)
                with st.container(border=True):
                    st.markdown(
                        f"**#{pos}** · {art.get('titulo', 'Sin título')} &nbsp; "
                        f"<span class='wp-badge-vistas'>👁️ {vistas_m}</span>",
                        unsafe_allow_html=True,
                    )
                    st.caption(f"{art.get('seccion', 'General')} · {art.get('autor', 'Redacción')}")


# ==============================================================================
# BARRA LATERAL Y NAVEGACIÓN ESTILO ESCRITORIO WORDPRESS
# ==============================================================================
solo_opinion = es_usuario_columnista()
articulos_disponibles = cargar_articulos()

st.markdown(
    f"""
    <div class="wp-topbar">
      <div>
        <strong style="font-size:16px;letter-spacing:0.03em;">EL METROPOLITANO</strong>
        <span style="color:#94A3B8;font-size:12px;margin-left:10px;">
          {"Tribuna de Opinión · Columnistas" if solo_opinion else "Escritorio Editorial"}
        </span>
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
    foto_sb = (st.session_state.get("foto_redactor") or "").strip()
    if foto_sb:
        st.markdown(f'<img src="{foto_sb}" class="sb-avatar-autor" alt="Foto de perfil" />', unsafe_allow_html=True)
    st.markdown(f"👤 **{st.session_state.get('nombre_redactor', 'Redactor')}**")
    st.caption(f"{st.session_state.get('rol_redactor', 'Redactor')} · {st.session_state.get('usuario_actual', '')}")

    with st.expander("🪪 Mi biografía y foto de autor", expanded=False):
        bio_actual = st.session_state.get("bio_redactor", "")
        foto_actual = st.session_state.get("foto_redactor", "")

        subida_foto_sb = st.file_uploader(
            "Subir foto de perfil (retrato)",
            type=["png", "jpg", "jpeg", "webp"],
            key="sb_foto_autor_file",
        )
        url_foto_sb = st.text_input(
            "O URL de tu foto",
            value=foto_actual,
            placeholder="https://...",
            key="sb_foto_autor_url",
        ).strip()

        nueva_bio = st.text_area(
            "Reseña breve (aparecerá al final de tus notas si activas la opción)",
            value=bio_actual,
            height=105,
            placeholder="Ej. Periodista y analista político. Egresado de la UCV...",
            key="sb_bio_autor_input",
        )
        if st.button("Guardar perfil de autor", key="btn_guardar_bio_sb", use_container_width=True):
            foto_guardada = (
                subir_a_storage(subida_foto_sb)
                if subida_foto_sb
                else url_foto_sb
            )
            uid = st.session_state.get("user_id")
            if uid:
                try:
                    sb = obtener_cliente_supabase()
                    sb.table("perfiles_editoriales").upsert(
                        {
                            "user_id": uid,
                            "email": st.session_state.get("usuario_actual", ""),
                            "rol": st.session_state.get("rol_sistema", "admin"),
                            "nombre_firma": st.session_state.get("nombre_redactor", ""),
                            "cargo_firma": st.session_state.get("rol_redactor", ""),
                            "bio": nueva_bio.strip() or None,
                            "foto_url": foto_guardada or None,
                        }
                    ).execute()
                    st.session_state["bio_redactor"] = nueva_bio.strip()
                    st.session_state["foto_redactor"] = foto_guardada
                    st.success("✅ Biografía y foto guardadas en tu perfil.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"No se pudo guardar el perfil: {exc}")
            else:
                st.session_state["bio_redactor"] = nueva_bio.strip()
                st.session_state["foto_redactor"] = foto_guardada
                st.success("✅ Perfil guardado en esta sesión.")
                st.rerun()

    if st.button("Cerrar sesión", use_container_width=True):
        for clave_ss in [
            "autenticado",
            "user_id",
            "usuario_actual",
            "nombre_redactor",
            "rol_redactor",
            "rol_sistema",
            "bio_redactor",
            "foto_redactor",
            "sb_access_token",
            "sb_refresh_token",
            "wp_vista_activa",
            "wp_articulo_seleccionado",
            "wp_id_cargado",
        ]:
            st.session_state.pop(clave_ss, None)
        st.rerun()
    st.divider()

    st.markdown("### 📰 Opinión" if solo_opinion else "### 📰 Escritorio")
    st.session_state.setdefault(
        "wp_vista_activa",
        "Añadir nueva" if solo_opinion else "Portada y Analítica",
    )

    if st.button(
        "✍️ Escribir nueva columna" if solo_opinion else "➕ Añadir nueva entrada",
        use_container_width=True,
        type="primary",
    ):
        st.session_state["wp_vista_activa"] = "Añadir nueva"
        st.session_state.pop("wp_articulo_seleccionado", None)
        st.session_state.pop("wp_id_cargado", None)
        st.rerun()

    if not solo_opinion:
        if st.button("📊 Portada y Analítica", use_container_width=True):
            st.session_state["wp_vista_activa"] = "Portada y Analítica"
            st.session_state.pop("wp_articulo_seleccionado", None)
            st.session_state.pop("wp_id_cargado", None)
            st.rerun()

    if st.button(
        "📋 Mis columnas" if solo_opinion else "📋 Todas las entradas",
        use_container_width=True,
    ):
        st.session_state["wp_vista_activa"] = "Todas las entradas"
        st.session_state.pop("wp_articulo_seleccionado", None)
        st.session_state.pop("wp_id_cargado", None)
        st.rerun()

    st.divider()
    total_pub = sum(1 for a in articulos_disponibles if a.get("publicado"))
    total_borr = len(articulos_disponibles) - total_pub
    total_vistas_sb = sum(int(a.get("vistas") or 0) for a in articulos_disponibles if a.get("publicado"))
    st.caption(f"Total: **{len(articulos_disponibles)}** {'columnas' if solo_opinion else 'entradas'}")
    st.caption(f"Publicadas: **{total_pub}** · Borradores: **{total_borr}**")
    st.caption(f"👁️ Vistas acumuladas: **{total_vistas_sb:,}**".replace(",", "."))

vista_actual = st.session_state.get(
    "wp_vista_activa",
    "Añadir nueva" if solo_opinion else "Portada y Analítica",
)

if solo_opinion and vista_actual == "Portada y Analítica":
    vista_actual = "Añadir nueva"
    st.session_state["wp_vista_activa"] = vista_actual

if vista_actual == "Añadir nueva":
    render_formulario_wordpress(articulo_existente=None)

elif vista_actual == "Editar entrada" and st.session_state.get("wp_articulo_seleccionado"):
    art_sel_id = st.session_state["wp_articulo_seleccionado"]
    art_actual = next((a for a in articulos_disponibles if a["id"] == art_sel_id), None)
    if art_actual and (not solo_opinion or art_actual.get("seccion") == "Opinión"):
        render_formulario_wordpress(articulo_existente=art_actual)
    else:
        st.warning("No tienes permisos para editar esa entrada o no fue encontrada.")
        st.session_state["wp_vista_activa"] = "Todas las entradas"

elif vista_actual == "Portada y Analítica":
    render_modulo_portada_analitica(articulos_disponibles)

else:
    st.subheader("Mis columnas en Opinión" if solo_opinion else "Todas las entradas")

    if solo_opinion:
        f1, f4 = st.columns([2, 5])
        with f1:
            f_estado = st.selectbox("Estado", ["Todas", "Publicadas", "Borradores"], key="wp_flt_est")
        with f4:
            f_q = st.text_input("Buscar en mis columnas", placeholder="Título o contenido...", key="wp_flt_q").strip().lower()
        f_sec = "Opinión"
        f_aut = "Todos"
    else:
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
                    vistas_lista = int(art.get("vistas") or 0)
                    st.markdown(
                        f"**{art.get('titulo', 'Sin título')}** &nbsp; {badge} &nbsp; "
                        f"<span class='wp-badge-vistas'>👁️ {vistas_lista}</span>",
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
