from pathlib import Path
from datetime import datetime, timedelta
from html import escape
from uuid import uuid4
import hashlib
import inspect
import json
import sqlite3

import joblib
import sklearn
import streamlit as st

from motor_chat import responder, html_enlaces, normalizar


st.set_page_config(
    page_title="UPQ · Asistente universitario",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).resolve().parent
HISTORIAL = BASE / "historial_chat.sqlite3"


# ─────────────────────────────────────────────
# Diseño
# ─────────────────────────────────────────────


# ─────────────────────────────────────────────
# Verificación del modelo
# ─────────────────────────────────────────────

st.markdown('''<style>
:root {color-scheme:dark; --text:#edf5fc; --muted:#b7cddd; --red:#b6535c;}
.stApp {background:radial-gradient(ellipse at 80% 15%,#173c53 0%,#0c283d 55%,#071c2d 100%);color:var(--text);}
[data-testid="stHeader"] {background:transparent;height:0;}
[data-testid="stToolbar"],footer {display:none!important;}
[data-testid="stMain"] {position:relative;height:100dvh!important;overflow:hidden!important;}
[data-testid="stMainBlockContainer"] {position:absolute!important;inset:16px 20px!important;width:auto!important;max-width:none!important;height:auto!important;padding:0!important;box-sizing:border-box;}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {height:100%!important;min-height:0!important;gap:0!important;}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(style) {height:0!important;min-height:0!important;overflow:hidden!important;}
section[data-testid="stSidebar"] {top:16px!important;margin:0 0 0 16px!important;height:calc(100dvh - 32px)!important;min-width:280px;max-width:340px;border:0!important;border-radius:24px;background:linear-gradient(160deg,#183d55,#0b2438)!important;box-shadow:8px 12px 30px #0005,inset 0 1px 0 #cbe5ff1a!important;overflow:hidden;}
[data-testid="stSidebarContent"] {height:100%;overflow-y:auto;padding-top:0!important;}
[data-testid="stSidebarUserContent"] {padding:24px 20px!important;}
[data-testid="stSidebarHeader"] {padding:4px 12px!important;min-height:28px;}
[data-testid="stSidebarResizeHandle"],[data-testid="stSidebarResizeHandle"]::before,[data-testid="stSidebarResizeHandle"]::after {background:transparent!important;border:0!important;box-shadow:none!important;}
.marca {text-align:center;padding:0 0 24px;}
.marca-titulo {display:block;font-size:42px;line-height:1.2;letter-spacing:-1.5px;color:#fff;}
.marca-subtitulo {display:block;font-size:13px;margin-top:7px;color:#c0d4e4;}
.historial-titulo {font-size:11px;letter-spacing:1.8px;color:#b8cfdf;font-weight:700;margin:26px 0 14px;}
[data-testid="stSidebar"] button {color:#eff6fc!important;}
.st-key-nueva_conversacion button {width:100%;min-height:44px;background:#91c0e318!important;border:1px solid #c3dff15c!important;border-radius:12px;color:#fff!important;}
div[class*="st-key-tarjeta_historial_"] {padding:3px 6px;margin-bottom:9px;background:#04132138;border:1px solid #aecde52e;border-radius:14px;box-shadow:0 6px 15px #0002;transition:background .18s,transform .18s;}
div[class*="st-key-tarjeta_historial_activa_"] {background:#639dcb38;border-left:3px solid #c56b75;}
div[class*="st-key-tarjeta_historial_"]:hover {background:#6ba3cd26;transform:translateX(2px);}
div[class*="st-key-tarjeta_historial_"] button {width:100%;min-height:60px;border:0!important;box-shadow:none!important;background:transparent!important;text-align:left!important;justify-content:flex-start!important;padding:6px 10px!important;}
div[class*="st-key-tarjeta_historial_"] button [data-testid="stMarkdownContainer"] {width:100%;text-align:left!important;}
div[class*="st-key-tarjeta_historial_"] button p {white-space:pre-line!important;line-height:1.65;font-size:13px;color:#d6e5f1!important;}
div[class*="st-key-tarjeta_historial_"] button p::first-line {font-weight:650;color:#fff;}
.st-key-borrar_conversacion button {width:100%;margin-top:15px;background:transparent;color:#e5a5ae!important;border:1px solid #b6535c66;border-radius:12px;}
/* Marco de altura única. La cuadrícula reserva espacio real para cada zona. */
.st-key-panel_chat {height:100%!important;min-height:0!important;box-sizing:border-box;padding:22px 26px 16px;border:1px solid #d2eaff4a;border-radius:24px;background:#8bbadc12;backdrop-filter:blur(22px);box-shadow:inset 0 1px 0 #fff1,0 18px 45px #0003;display:grid!important;grid-template-columns:minmax(0,1fr)!important;grid-template-rows:auto minmax(0,1fr) auto auto;gap:12px!important;overflow:hidden!important;}
/* Los anchos de Streamlit son flexibles: al usar grid deben ocupar la columna completa. */
.st-key-panel_chat > div {grid-column:1 / -1!important;width:100%!important;max-width:100%!important;min-width:0!important;justify-self:stretch!important;box-sizing:border-box!important;}
.st-key-panel_chat > [data-testid="stLayoutWrapper"] {align-self:stretch!important;}
.st-key-panel_chat .topbar {width:100%!important;box-sizing:border-box;}
.st-key-area_mensajes {width:100%!important;box-sizing:border-box!important;}
.st-key-area_mensajes > [data-testid="stElementContainer"] {width:100%!important;max-width:100%!important;}
.st-key-composer {width:100%!important;max-width:850px!important;margin-left:auto!important;margin-right:auto!important;}
[data-testid="stLayoutWrapper"]:has(> .st-key-panel_chat) {height:100%!important;min-height:0!important;flex:1 1 0!important;}
.st-key-panel_chat > div:has(.topbar) {grid-row:1;min-height:0!important;}
.st-key-panel_chat > div:has(> .st-key-area_mensajes),
.st-key-panel_chat > div:has(> div > .st-key-area_mensajes),
.st-key-panel_chat > .st-key-area_mensajes {grid-row:2;min-height:0!important;height:100%!important;overflow:hidden;}
.st-key-panel_chat > div:has(.st-key-composer),
.st-key-panel_chat > .st-key-composer {grid-row:3;min-height:0!important;height:auto!important;}
.st-key-panel_chat > div:has(.bottom-note) {grid-row:4;min-height:0!important;}
/* Cada mensaje toma su altura natural: los textos largos nunca se comprimen. */
.st-key-area_mensajes {display:block!important;min-height:0!important;height:100%!important;overflow-y:auto!important;overflow-x:hidden!important;border:0!important;padding:8px 10px!important;scrollbar-width:thin;scrollbar-color:#789cb766 transparent;overscroll-behavior:contain;}
.st-key-area_mensajes > [data-testid="stElementContainer"],
.st-key-area_mensajes > [data-testid="stLayoutWrapper"] {height:auto!important;max-height:none!important;min-height:min-content!important;flex:none!important;contain:none!important;overflow:visible!important;}
.st-key-area_mensajes [data-testid="stMarkdownContainer"] {height:auto!important;overflow:visible!important;}
.topbar {display:flex;justify-content:space-between;align-items:center;gap:16px;padding-bottom:16px;border-bottom:1px solid #cde3f425;}
.topbar strong {font-size:20px;color:#f3f8fc;}
.topbar small {display:block;margin-top:4px;font-size:12px;color:#b9cede;}
.topbar a {font-size:12px;text-decoration:none;color:#e3eff9!important;white-space:nowrap;}
.welcome {max-width:850px;margin:clamp(18px,5vh,55px) auto 12px;text-align:center;}
.eyebrow {font-size:11px;font-weight:700;letter-spacing:1.8px;color:#d18088;margin-bottom:20px;}
.welcome h1 {font-size:clamp(28px,3vw,46px);line-height:1.2;font-weight:400;color:#f4f8fc;padding:0;margin:0;letter-spacing:-1px;}
.welcome h1 b {
    font-weight: 750;
    color: #B9DFF8;
}
.welcome p {font-size:16px;color:#bad0e1;margin-top:18px;}
.st-key-suggestions {max-width:850px;margin:20px auto 0;}
.st-key-suggestions button {background:#9ac4e00b!important;border:1px solid #c7e3f54d!important;color:#edf5fc!important;border-radius:24px;min-height:40px;font-size:12px;box-shadow:0 5px 14px #0002;transition:transform .18s,background .18s;}
.st-key-suggestions button:hover {transform:translateY(-2px);background:#9ac4e020!important;}
.hint {text-align:center;color:#a9c2d5;font-size:12px;margin:20px 0 8px;}
.thread-title {text-align:center;color:#afc9dc;font-size:11px;letter-spacing:1px;margin:8px 0 24px;}
.fila-mensaje {max-width:900px;margin:0 auto 20px;display:flex;}
.fila-mensaje.usuario {justify-content:flex-end;}
.burbuja {max-width:85%;padding:15px 19px 10px;border:1px solid #c5e1f42e;box-shadow:inset 0 1px 0 #fff1,0 7px 20px #0002;}
.usuario .burbuja {border-radius:20px 20px 5px 20px;background:#477ca266;}
.asistente .burbuja {border-radius:20px 20px 20px 5px;background:#9ac4e014;}
.autor {font-size:10px;font-weight:700;letter-spacing:1px;color:#df929b;margin-bottom:8px;}
.usuario .autor {color:#bed7e9;}
.contenido {font-size:15px;line-height:1.7;color:#edf5fb;overflow-wrap:anywhere;}
.contenido a {color:#e8a1aa!important;text-underline-offset:4px;}
.enlaces-respuesta {margin-top:12px;line-height:2;}
.hora {text-align:right;font-size:10px;color:#aac3d7;margin-top:8px;}
.stDownloadButton button {background:#8bbadc14!important;border:1px solid #b7d5ec40!important;color:#edf5fc!important;border-radius:12px;}
/* Entrada nativa: Enter envía y Shift+Enter agrega otra línea. */
.st-key-composer {width:100%;max-width:850px;margin:0 auto;flex-shrink:0;}
[data-testid="stChatInput"] {background:#8bbadc16!important;border:1px solid #cde6fa66!important;border-radius:20px!important;box-shadow:inset 0 1px 0 #fff1,0 10px 26px #0003!important;overflow:hidden;}
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="textarea"] > div,
[data-testid="stChatInput"] [data-baseweb="base-input"] {background:transparent!important;border:0!important;box-shadow:none!important;}
[data-testid="stChatInput"] textarea {background:transparent!important;color:#f4f8fc!important;-webkit-text-fill-color:#f4f8fc!important;caret-color:#fff!important;font-size:16px!important;line-height:1.5;padding:15px 14px!important;border:0!important;box-shadow:none!important;}
[data-testid="stChatInput"] textarea::placeholder {color:#bdd2e4!important;-webkit-text-fill-color:#bdd2e4!important;opacity:1;}
[data-testid="stChatInputSubmitButton"] {background:#b6535c!important;color:#fff!important;border-radius:12px!important;box-shadow:0 4px 12px #0003;}
[data-testid="stChatInputSubmitButton"] svg {fill:currentColor;color:white!important;}
[data-testid="stChatInput"]:focus-within {border-color:#d4eaffbb!important;}
.bottom-note {display:flex;justify-content:space-between;color:#9fbdd2;font-size:10px;max-width:850px;margin:0 auto;}
[data-testid="stSidebarCollapsedControl"] {z-index:1000;}
@media(max-width:700px) {
 [data-testid="stMainBlockContainer"] {inset:10px!important;padding:0!important;}
 .st-key-panel_chat {height:100%!important;padding:18px 12px 12px;border-radius:18px;}
 section[data-testid="stSidebar"] {top:10px!important;margin-left:10px!important;height:calc(100dvh - 20px)!important;}
 .topbar strong {font-size:17px;}.topbar small,.topbar a {font-size:10px;}
 .welcome {margin-top:20px;}.welcome p {font-size:14px;}.burbuja {max-width:96%;padding:12px;}.contenido {font-size:14px;}
}
@media(prefers-reduced-motion:reduce) {* {scroll-behavior:auto!important;transition:none!important;}}
@keyframes entrada-mensaje {from {opacity:0;transform:translateY(6px)} to {opacity:1;transform:translateY(0)}}
.mensaje-nuevo {animation:entrada-mensaje .25s ease-out;}
@media(prefers-reduced-motion:reduce) {.mensaje-nuevo {animation:none;}}
/* Campo más corto, centrado y separado del texto */
.st-key-compositor_bienvenida {
    width: 100% !important;
    max-width: 760px !important;
    margin: 0 auto !important;
    padding-top: 24px !important;
    box-sizing: border-box !important;
}

.st-key-area_mensajes > div:has(> .st-key-compositor_bienvenida) {
    width: 100% !important;
    max-width: 760px !important;
    margin-left: auto !important;
    margin-right: auto !important;
}

.hint {
    margin-bottom: 0 !important;
    padding-bottom: 8px;
}
/* Marca: conserva su posición y añade los cardenales */
.marca-titulo {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    font-weight: 800;
    font-size: 42px;
    padding-bottom: 12px;
    background:
        linear-gradient(#B95B65, #B95B65)
        center bottom / 42px 3px no-repeat;
}

.marca-titulo::before,
.marca-titulo::after {
    content: "";
    display: block;
    flex: 0 0 36px;
    width: 36px;
    height: 42px;
    background: center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 72'%3E%3Cpath fill='%23B95B65' d='M8 65L22 43Q19 31 33 24L35 9L44 18L50 22L48 31Q49 45 35 51L15 67Z'/%3E%3Cpath fill='%23D97B7F' d='M24 39Q31 29 42 32Q39 43 26 47Z'/%3E%3Cpath fill='%23203A4D' d='M42 21L49 23L47 32L41 28Z'/%3E%3Cpath fill='%23D58B65' d='M49 23L59 27L48 30Z'/%3E%3Ccircle cx='46' cy='24' r='1.6' fill='%230C2132'/%3E%3Cpath d='M29 51L29 58M35 50L37 57M25 58L32 58M34 58L41 58' stroke='%238FA8BA' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E");
}

.marca-titulo::after {
    transform: scaleX(-1);
}
</style>''', unsafe_allow_html=True)

@st.cache_resource
def cargar_archivos(firma):
    return joblib.load(BASE / "modelo.pkl")


def verificar_entrenamiento():
    necesarios = [
        "modelo.pkl",
        "conocimiento.json",
        "datos_upq.csv",
    ]

    if not all((BASE / nombre).is_file() for nombre in necesarios):
        st.info(
            "Abre entrenamiento.ipynb, selecciona tu entorno virtual "
            "y ejecuta todas las celdas. Después reinicia el chat."
        )
        st.stop()

    conocimiento = json.loads(
        (BASE / "conocimiento.json").read_text(encoding="utf-8")
    )

    version = conocimiento.get("configuracion", {}).get("sklearn")

    if version and version != sklearn.__version__:
        st.info(
            "Este modelo se entrenó con otra versión de scikit-learn. "
            "Ejecuta entrenamiento.ipynb en tu entorno y reinicia el chat, "
            "o instala las versiones de requirements.txt."
        )
        st.stop()

    firma = hashlib.sha256(
        (BASE / "modelo.pkl").read_bytes()
    ).hexdigest()

    paquete = cargar_archivos(firma)

    requeridas = {"modelo", "vectorizador", "alcance", "metadatos"}

    if not isinstance(paquete, dict) or not requeridas.issubset(paquete):
        st.error(
            "El modelo pertenece a la estructura anterior. "
            "Ejecuta entrenamiento.ipynb completo."
        )
        st.stop()

    for nombre, esperado in paquete["metadatos"]["archivos"].items():
        archivo = BASE / nombre

        if (
            not archivo.is_file()
            or hashlib.sha256(archivo.read_bytes()).hexdigest() != esperado
        ):
            st.info(
                "La información cambió después del entrenamiento. "
                "Ejecuta entrenamiento.ipynb completo, guarda "
                "y reinicia el chat."
            )
            st.stop()

    firma_normalizacion = hashlib.sha256(
        inspect.getsource(normalizar).encode()
    ).hexdigest()

    if (
        firma_normalizacion
        != paquete["metadatos"]["normalizacion_sha256"]
    ):
        st.info(
            "Cambió la limpieza del texto. Ejecuta entrenamiento.ipynb "
            "completo para actualizar el modelo."
        )
        st.stop()

    return paquete
paquete = verificar_entrenamiento()
modelo = paquete["modelo"]
vectorizador = paquete["vectorizador"]
modelo_alcance = paquete["alcance"]


# ─────────────────────────────────────────────
# Historial persistente
# ─────────────────────────────────────────────

def conectar_historial():
    conexion = sqlite3.connect(HISTORIAL, timeout=15)

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS conversaciones (
            id TEXT PRIMARY KEY,
            titulo TEXT NOT NULL,
            actualizado TEXT NOT NULL,
            mensajes TEXT NOT NULL,
            contexto TEXT NOT NULL
        )
    """)

    conexion.commit()
    return conexion


def listar_conversaciones():
    with conectar_historial() as conexion:
        return conexion.execute("""
            SELECT id, titulo, actualizado
            FROM conversaciones
            ORDER BY actualizado DESC
        """).fetchall()


def guardar_conversacion():
    mensajes = st.session_state.mensajes

    if not any(m.get("role") == "user" for m in mensajes):
        return

    primera_pregunta = next(
        m["content"] for m in mensajes if m.get("role") == "user"
    )

    titulo = " ".join(str(primera_pregunta).split())
    titulo = titulo[:49] + "…" if len(titulo) > 50 else titulo

    # Convierte tipos de numpy, si el contexto los utiliza.
    def serializar(valor):
        if hasattr(valor, "item"):
            return valor.item()
        if isinstance(valor, set):
            return list(valor)
        raise TypeError(f"Tipo no compatible: {type(valor).__name__}")

    mensajes_json = json.dumps(
        mensajes, ensure_ascii=False, default=serializar
    )

    contexto_json = json.dumps(
        st.session_state.contexto_upq,
        ensure_ascii=False,
        default=serializar,
    )

    with conectar_historial() as conexion:
        conexion.execute("""
            INSERT INTO conversaciones
                (id, titulo, actualizado, mensajes, contexto)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                titulo = excluded.titulo,
                actualizado = excluded.actualizado,
                mensajes = excluded.mensajes,
                contexto = excluded.contexto
        """, (
            st.session_state.conversacion_id,
            titulo,
            datetime.now().isoformat(timespec="seconds"),
            mensajes_json,
            contexto_json,
        ))


def abrir_conversacion(identificador):
    with conectar_historial() as conexion:
        fila = conexion.execute("""
            SELECT mensajes, contexto
            FROM conversaciones
            WHERE id = ?
        """, (identificador,)).fetchone()

    if fila:
        mensajes = json.loads(fila[0])
        contexto = json.loads(fila[1])

        st.session_state.conversacion_id = identificador
        st.session_state.mensajes = mensajes
        st.session_state.contexto_upq = contexto


def nueva_conversacion():
    st.session_state.conversacion_id = uuid4().hex
    st.session_state.mensajes = []
    st.session_state.contexto_upq = {}


def grupo_fecha(fecha):
    dia = datetime.fromisoformat(fecha).date()
    hoy = datetime.now().date()

    if dia == hoy:
        return "Hoy"
    if dia == hoy - timedelta(days=1):
        return "Ayer"
    return "Anteriores"


if "conversacion_id" not in st.session_state:
    st.session_state.conversacion_id = uuid4().hex

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

if "contexto_upq" not in st.session_state:
    st.session_state.contexto_upq = {}

# Conserva conversaciones de la interfaz anterior al actualizar.
if any(m.get("role") == "user" for m in st.session_state.mensajes):
    try:
        if not st.session_state.get("historial_migrado", False):
            guardar_conversacion()
            st.session_state.historial_migrado = True
    except (sqlite3.Error, OSError, TypeError):
        st.warning(
            "No se pudo guardar la conversación anterior. "
            "Puedes seguir usando el chat."
        )


# ─────────────────────────────────────────────
# Panel lateral
# ─────────────────────────────────────────────

# ─────────────────────────────────────────────
# Panel lateral
# ─────────────────────────────────────────────

def eliminar_conversacion(identificador):
    with conectar_historial() as conexion:
        conexion.execute(
            "DELETE FROM conversaciones WHERE id = ?",
            (identificador,),
        )


def fecha_corta(fecha):
    momento = datetime.fromisoformat(fecha)
    grupo = grupo_fecha(fecha)

    if grupo in ("Hoy", "Ayer"):
        return f"{grupo}, {momento.strftime('%H:%M')}"

    meses = [
        "ene", "feb", "mar", "abr", "may", "jun",
        "jul", "ago", "sep", "oct", "nov", "dic",
    ]

    return f"{momento.day} {meses[momento.month - 1]}"


with st.sidebar:
    st.markdown("""
    <div class="marca">
        <div class="marca-titulo">UPQ</div>
        <div class="marca-subtitulo">Asistente universitario</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "＋ Nueva conversación",
        key="nueva_conversacion",
        use_container_width=True,
    ):
        nueva_conversacion()
        st.session_state.pop("confirmar_borrado", None)
        st.rerun()

    st.markdown(
        '<div class="historial-titulo">RECIENTES</div>',
        unsafe_allow_html=True,
    )

    try:
        conversaciones = listar_conversaciones()
    except (sqlite3.Error, OSError):
        conversaciones = []
        st.caption("El historial no está disponible en este momento.")

    if not conversaciones:
        st.caption("Tus conversaciones aparecerán aquí.")

    for identificador, titulo, fecha in conversaciones:
        activa = identificador == st.session_state.conversacion_id

        tipo_tarjeta = "activa" if activa else "normal"
        clave_tarjeta = (
            f"tarjeta_historial_{tipo_tarjeta}_{identificador}"
        )

        with st.container(key=clave_tarjeta):
            etiqueta = f"{titulo}\n{fecha_corta(fecha)}"

            if st.button(
                etiqueta,
                key=f"historial_{identificador}",
                icon=":material/chat_bubble_outline:",
                use_container_width=True,
            ):
                try:
                    abrir_conversacion(identificador)
                    st.session_state.pop("confirmar_borrado", None)
                    st.rerun()
                except (sqlite3.Error, OSError, ValueError):
                    st.error("No se pudo abrir esta conversación.")
    hay_mensajes = any(
        m.get("role") == "user"
        for m in st.session_state.mensajes
    )

    if hay_mensajes:
        st.divider()

        if st.button(
            "Borrar esta conversación",
            key="borrar_conversacion",
            use_container_width=True,
        ):
            try:
                eliminar_conversacion(
                    st.session_state.conversacion_id
                )
            except (sqlite3.Error, OSError):
                st.error("No se pudo borrar la conversación.")
            else:
                nueva_conversacion()
                st.session_state.pop("confirmar_borrado", None)
                st.rerun()

# ─────────────────────────────────────────────
# Mensajes y documentos
# ─────────────────────────────────────────────

def mostrar_mensaje(mensaje, indice):
    es_usuario = mensaje["role"] == "user"
    clase = "usuario" if es_usuario else "asistente"
    autor = "TÚ" if es_usuario else "ASISTENTE UPQ"

    es_ultimo = indice == len(st.session_state.mensajes) - 1

    firma_animacion = (
        st.session_state.conversacion_id,
        len(st.session_state.mensajes),
    )

    animacion = ""

    if (
        es_ultimo
        and st.session_state.get("ultimo_mensaje_animado")
        != firma_animacion
    ):
        animacion = "mensaje-nuevo"
        st.session_state.ultimo_mensaje_animado = firma_animacion

    contenido = escape(str(mensaje["content"])).replace("\n", "<br>")

    if not es_usuario:
        enlaces = html_enlaces(mensaje.get("enlaces", []))
        if enlaces:
            contenido += (
                '<div class="enlaces-respuesta">'
                + enlaces
                + "</div>"
            )

    hora = escape(str(mensaje.get("hora", "")))

    st.markdown(
        f"""
<div class="fila-mensaje {clase} {animacion}">
    <div class="burbuja">
        <div class="autor">{autor}</div>
        <div class="contenido">{contenido}</div>
        <div class="hora">{hora}</div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    if not es_usuario:
        for numero, enlace in enumerate(mensaje.get("enlaces", [])):
            relativo = enlace.get("archivo")

            if relativo:
                archivo = (BASE / relativo).resolve()
                carpeta = (BASE / "documentos").resolve()

                if archivo.is_relative_to(carpeta) and archivo.is_file():
                    st.download_button(
                        enlace["texto"],
                        data=archivo.read_bytes(),
                        file_name=archivo.name,
                        mime="application/pdf",
                        key=(
                            f"documento_{st.session_state.conversacion_id}"
                            f"_{indice}_{numero}"
                        ),
                    )


def procesar_pregunta(pregunta):
    resultado = responder(
        pregunta,
        modelo,
        vectorizador,
        BASE,
        contexto=st.session_state.contexto_upq,
        modelo_alcance=modelo_alcance,
    )

    st.session_state.contexto_upq = resultado["contexto"]
    hora = datetime.now().strftime("%H:%M")

    st.session_state.mensajes.extend([
        {
            "role": "user",
            "content": pregunta,
            "hora": hora,
        },
        {
            "role": "assistant",
            "content": resultado["content"],
            "hora": hora,
            "enlaces": resultado.get("enlaces", []),
            "fuente": resultado.get("fuente", ""),
        },
    ])

    try:
        guardar_conversacion()
    except (sqlite3.Error, OSError, TypeError) as error:
        st.session_state.error_guardado = (
            "La respuesta está disponible, pero no se pudo guardar "
            "esta conversación. Comprueba que la carpeta del proyecto "
            "permita escribir archivos."
        )

    st.rerun()

def campo_pregunta(ubicacion, bienvenida=False):
    # La entrada nativa envía con Enter; Shift+Enter añade una línea.
    return st.chat_input(
        "¿Qué te gustaría saber?" if bienvenida else "Escribe tu pregunta…",
        key=f"pregunta_{ubicacion}",
    )

# ─────────────────────────────────────────────
# Área principal
# ─────────────────────────────────────────────

hay_chat = any(m['role'] == 'user' for m in st.session_state.mensajes)
pregunta = None
with st.container(key='panel_chat', height=800, border=False):
    if st.session_state.get('error_guardado'):
        st.warning(st.session_state.pop('error_guardado'))
    st.markdown('''<div class="topbar"><div><strong>Asistente UPQ</strong><small>Formando talento automotriz</small></div><a href="https://www.upq.mx/#/" target="_blank" rel="noopener noreferrer">Página oficial ↗</a></div>''', unsafe_allow_html=True)
    with st.container(height=400, border=False, key='area_mensajes', autoscroll=True):
        if hay_chat:
            st.markdown('<div class="thread-title">CONVERSACIÓN ACTUAL</div>', unsafe_allow_html=True)
            for indice, mensaje in enumerate(st.session_state.mensajes):
                mostrar_mensaje(mensaje, indice)
        else:
            st.markdown('''<div class="welcome"><div class="eyebrow">INFORMACIÓN UNIVERSITARIA</div><h1>Tu próxima pregunta,<br><b>un paso más cerca.</b></h1><p>Resuelve tus dudas sobre la UPQ.</p></div>''', unsafe_allow_html=True)
            with st.container(key='suggestions'):
                columnas = st.columns(3)
                for i, texto in enumerate(['¿Qué carreras ofrecen?', '¿Cómo consulto mi beca?', '¿Qué talleres hay?']):
                    if columnas[i].button(
                            texto,
                            key=f"suggestion_{i}",
                            icon=[
                                ":material/menu_book:",
                                ":material/workspace_premium:",
                                ":material/directions_run:",
                            ][i],
                            use_container_width=True,
                    ):
                        pregunta = texto
            st.markdown('<div class="hint">También puedes retomar una conversación del historial.</div>', unsafe_allow_html=True)
            with st.container(key="compositor_bienvenida"):
                entrada = campo_pregunta("inicio", bienvenida=True)
                if entrada:
                    pregunta = entrada
        if hay_chat:
            with st.container(key="composer"):
                entrada = campo_pregunta("principal")
            if entrada:
                pregunta = entrada
    st.markdown('<div class="bottom-note"><span>Proyecto estudiantil</span><span>Enter para enviar · Shift + Enter para otra línea</span></div>', unsafe_allow_html=True)

if pregunta and pregunta.strip():
    with st.spinner("Preparando tu respuesta…"):
        procesar_pregunta(pregunta.strip())
