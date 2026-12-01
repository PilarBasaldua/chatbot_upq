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
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).resolve().parent
HISTORIAL = BASE / "historial_chat.sqlite3"


# ─────────────────────────────────────────────
# Diseño
# ─────────────────────────────────────────────

st.markdown("""
<style>
:root {
    --fondo: #071E31;
    --texto: #F3F7FC;
    --secundario: #B9CDE0;
    --rojo: #B6535C;
    --borde: rgba(205, 226, 245, .28);
    --vidrio: rgba(105, 151, 186, .10);
}

.stApp {
    background:
        radial-gradient(ellipse at 75% 20%,
            rgba(44, 100, 137, .30), transparent 65%),
        linear-gradient(125deg, #061A2B, #0C2C43);
    color: var(--texto);
    color-scheme: dark;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1500px;
    padding: 1rem 1.4rem 2rem;
}

[data-testid="stSidebar"] {
    background: rgba(5, 25, 42, .62);
    border-right: 1px solid rgba(205, 226, 245, .08);
    backdrop-filter: blur(20px);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.4rem;
}

.marca {
    text-align: center;
    padding: 8px 0 30px;
}

.marca-titulo {
    font-size: 43px;
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -1.5px;
    color: #F6FAFF;
}

.marca-subtitulo {
    color: #D0DFEC;
    font-size: 14px;
    margin-top: 7px;
}

.historial-titulo {
    color: #B9CDE0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.8px;
    margin: 28px 0 14px;
}

.fecha-historial {
    color: #8FAAC0;
    font-size: 11px;
    margin: 14px 0 5px;
}

[data-testid="stSidebar"] .stButton button {
    justify-content: flex-start;
    text-align: left;
    white-space: normal;
    min-height: 43px;
    font-size: 13px;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 11px;
    color: #E9F1F8;
    transition: background .18s ease;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(139, 181, 212, .12);
    border-color: rgba(205, 226, 245, .18);
    color: white;
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: rgba(114, 162, 198, .18);
    border: 1px solid rgba(205, 226, 245, .28);
    color: white;
}

.st-key-nueva_conversacion button {
    justify-content: center !important;
    border: 1px solid rgba(225, 238, 250, .70) !important;
    min-height: 45px !important;
    font-weight: 600;
}

.st-key-panel_chat {
    background: rgba(102, 150, 185, .10);
    border: 1px solid rgba(216, 235, 250, .35);
    border-radius: 24px;
    padding: 24px 30px 20px;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.10),
        0 20px 65px rgba(0,0,0,.12);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    min-height: calc(100vh - 90px);
}

.encabezado {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding: 0 0 18px;
    border-bottom: 1px solid rgba(205, 226, 245, .18);
}

.encabezado-titulo {
    color: #F5F9FD;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -.5px;
}

.encabezado-subtitulo {
    color: #BFD1E1;
    font-size: 13px;
    margin-top: 3px;
}

.enlace-oficial {
    color: #E7F1FA !important;
    text-decoration: none;
    font-size: 13px;
    white-space: nowrap;
}

.enlace-oficial:hover {
    text-decoration: underline;
}

.bienvenida {
    text-align: center;
    padding: 65px 12px 30px;
}

.bienvenida-etiqueta {
    color: #D27A80;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 20px;
}

.bienvenida h1 {
    color: #F5F9FE;
    font-size: clamp(30px, 3.5vw, 49px);
    font-weight: 400;
    line-height: 1.18;
    letter-spacing: -1.3px;
    margin: 0;
    padding: 0;
}

.bienvenida h1 strong {
    font-weight: 750;
}

.bienvenida p {
    color: #B9CFE2;
    font-size: 17px;
    margin-top: 20px;
}

.st-key-compositor_inicio,
.st-key-compositor_chat {
    width: min(100%, 850px);
    margin: 0 auto;
}

[data-testid="stChatInput"] {
    background: rgba(164, 201, 227, .08) !important;
    border: 1px solid rgba(213, 233, 249, .48) !important;
    border-radius: 20px !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.08),
        0 10px 30px rgba(0,0,0,.10);
    backdrop-filter: blur(18px);
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #F2F7FC !important;
    caret-color: #DF969B;
    font-size: 16px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #C4D6E5 !important;
    opacity: 1;
}

[data-testid="stChatInputSubmitButton"] {
    background: var(--rojo) !important;
    color: white !important;
    border-radius: 12px !important;
}

[data-testid="stChatInputSubmitButton"]:hover {
    background: #C0646C !important;
}

.sugerencias-titulo {
    color: #D1E0ED;
    font-size: 14px;
    text-align: center;
    margin: 26px 0 8px;
}

.st-key-sugerencias {
    max-width: 850px;
    margin: 0 auto;
}

.st-key-sugerencias button {
    background: rgba(164, 201, 227, .05);
    border: 1px solid rgba(213, 233, 249, .38);
    color: #EDF5FC;
    border-radius: 24px;
    min-height: 42px;
    font-size: 12px;
}

.st-key-sugerencias button:hover {
    background: rgba(164, 201, 227, .15);
    border-color: rgba(213, 233, 249, .7);
    color: white;
}

.nota-inicio {
    color: #ADC5D9;
    text-align: center;
    font-size: 13px;
    margin: 24px 0 55px;
}

.titulo-conversacion {
    color: #C7D9E8;
    font-size: 12px;
    text-align: center;
    margin: 24px 0;
}

.fila-mensaje {
    display: flex;
    margin: 0 auto 20px;
    max-width: 900px;
    width: 100%;
}

.fila-mensaje.usuario {
    justify-content: flex-end;
}

.fila-mensaje.asistente {
    justify-content: flex-start;
}

.burbuja {
    max-width: 84%;
    padding: 17px 20px 11px;
    border: 1px solid rgba(205, 226, 245, .20);
    box-shadow: 0 6px 20px rgba(0,0,0,.07);
}

.usuario .burbuja {
    background: rgba(69, 116, 157, .38);
    border-radius: 20px 20px 5px 20px;
}

.asistente .burbuja {
    background: rgba(157, 194, 222, .08);
    border-radius: 20px 20px 20px 5px;
    backdrop-filter: blur(15px);
}

.autor {
    color: #D98B91;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-bottom: 8px;
}

.usuario .autor {
    color: #C9DDED;
}

.contenido {
    color: #EDF4FA;
    font-size: 15px;
    line-height: 1.7;
    overflow-wrap: anywhere;
}

.contenido a {
    color: #E8A1A6;
    text-decoration: underline;
    text-underline-offset: 4px;
    font-weight: 600;
}

.enlaces-respuesta {
    margin-top: 13px;
    line-height: 2;
}

.hora {
    text-align: right;
    font-size: 10px;
    color: #AFC6D8;
    margin-top: 10px;
}

.stDownloadButton button {
    color: #EAF3FB;
    background: rgba(157, 194, 222, .08);
    border: 1px solid rgba(205, 226, 245, .28);
    border-radius: 12px;
}

.pie {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    color: #AFC5D8;
    font-size: 11px;
    border-top: 1px solid rgba(205, 226, 245, .08);
    padding-top: 18px;
    margin-top: 30px;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #C8DAE9;
}

@media (max-width: 700px) {
    [data-testid="stMainBlockContainer"] {
        padding: .7rem .65rem 1rem;
    }

    .st-key-panel_chat {
        padding: 18px 15px;
        border-radius: 19px;
    }

    .bienvenida {
        padding: 42px 0 22px;
    }

    .bienvenida h1 {
        font-size: 31px;
    }

    .bienvenida p {
        font-size: 14px;
    }

    .encabezado {
        gap: 10px;
    }

    .encabezado-titulo {
        font-size: 18px;
    }

    .encabezado-subtitulo,
    .enlace-oficial {
        font-size: 11px;
    }

    .burbuja {
        max-width: 95%;
        padding: 14px;
    }

    .contenido {
        font-size: 14px;
    }
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
/* Quita la división vertical del panel lateral */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebarContent"] {
    border: none !important;
    border-right: none !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] {
    background: transparent !important;
}

/* Evita el espacio excesivo sobre UPQ */
[data-testid="stSidebarUserContent"] {
    padding-top: 12px !important;
}

.marca {
    text-align: center;
    padding: 12px 0 24px;
}

/* Contenedor real de cada conversación */
div[class*="st-key-tarjeta_historial_"] {
    position: relative;
    padding: 4px 8px;
    margin-bottom: 9px;
    border-radius: 15px;
    border: 1px solid rgba(173, 207, 234, .20);
    background: rgba(99, 148, 184, .07);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .04),
        0 6px 16px rgba(0, 0, 0, .12);
    transition:
        background .2s ease,
        border-color .2s ease,
        transform .2s ease;
}

div[class*="st-key-tarjeta_historial_"]:hover {
    background: rgba(109, 163, 204, .15);
    border-color: rgba(184, 219, 245, .36);
    transform: translateX(2px);
}

div[class*="st-key-tarjeta_historial_activa_"] {
    background: rgba(82, 139, 185, .28);
    border-color: rgba(174, 211, 240, .28);
    border-left: 3px solid #BD626B;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .07),
        0 8px 20px rgba(0, 0, 0, .18);
}

/* Título y fecha alineados a la izquierda */
div[class*="st-key-tarjeta_historial_"] button {
    width: 100% !important;
    min-height: 62px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: 8px 10px !important;
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    transform: none !important;
}

div[class*="st-key-tarjeta_historial_"]
[data-testid="stMarkdownContainer"] {
    width: 100%;
    text-align: left !important;
}

div[class*="st-key-tarjeta_historial_"] button p {
    white-space: pre-line !important;
    text-align: left !important;
    line-height: 1.65 !important;
    color: #E8F2FA !important;
    font-size: 13px !important;
}

div[class*="st-key-tarjeta_historial_"] button p::first-line {
    font-weight: 650;
    color: #FFFFFF;
}

/* Ancho compartido del formulario y las sugerencias */
.st-key-compositor_inicio,
.st-key-compositor_chat,
.st-key-sugerencias {
    width: 100% !important;
    max-width: 850px !important;
    margin-left: auto !important;
    margin-right: auto !important;
}

/* Un único borde para el cuadro de pregunta */
.st-key-formulario_inicio,
.st-key-formulario_chat {
    background: rgba(132, 177, 209, .08) !important;
    border: 1px solid rgba(205, 228, 246, .48) !important;
    border-radius: 22px !important;
    padding: 10px 18px 12px !important;
    overflow: hidden;
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .10),
        0 14px 35px rgba(0, 0, 0, .22) !important;
    transition: border-color .2s ease, box-shadow .2s ease;
}

.st-key-formulario_inicio:focus-within,
.st-key-formulario_chat:focus-within {
    border-color: rgba(215, 236, 252, .85) !important;
    box-shadow:
        0 0 0 3px rgba(147, 191, 224, .08),
        0 16px 38px rgba(0, 0, 0, .25) !important;
}

/* Quita todas las capas y bordes propios del textarea */
div[class*="st-key-formulario_"] [data-testid="stTextArea"],
div[class*="st-key-formulario_"] [data-baseweb="textarea"],
div[class*="st-key-formulario_"] [data-baseweb="base-input"],
div[class*="st-key-formulario_"] [data-baseweb="textarea"] > div {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
}

div[class*="st-key-formulario_"] textarea {
    background: transparent !important;
    color: #F2F7FC !important;
    -webkit-text-fill-color: #F2F7FC !important;
    caret-color: #F2F7FC !important;
    border: none !important;
    box-shadow: none !important;
    font-size: 16px !important;
    line-height: 1.5 !important;
    padding: 12px 4px !important;
    resize: none !important;
}

div[class*="st-key-formulario_"] textarea::placeholder {
    color: #BED0E0 !important;
    -webkit-text-fill-color: #BED0E0 !important;
    opacity: 1 !important;
}

.compositor-etiqueta {
    color: #C7D9E8;
    font-size: 12px;
    padding: 13px 4px 0;
}

/* Botón de envío alineado abajo a la derecha */
div[class*="st-key-formulario_"]
[data-testid="stFormSubmitButton"] button {
    background: #B6535C !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, .09) !important;
    border-radius: 13px !important;
    min-height: 44px !important;
    font-size: 24px !important;
    box-shadow: 0 5px 14px rgba(0, 0, 0, .20);
    transition: transform .18s ease, background .18s ease;
}

div[class*="st-key-formulario_"]
[data-testid="stFormSubmitButton"] button:hover {
    background: #C36972 !important;
    transform: translateY(-2px);
}

div[class*="st-key-formulario_"]
[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-size: 24px !important;
}

/* Reduce espacios internos automáticos del formulario */
div[class*="st-key-formulario_"] [data-testid="stVerticalBlock"] {
    gap: 5px !important;
}

/* Profundidad del panel y de los mensajes */
.st-key-panel_chat {
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .10),
        0 24px 60px rgba(0, 0, 0, .20);
}

.burbuja {
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .06),
        0 8px 24px rgba(0, 0, 0, .15);
}

.st-key-sugerencias button {
    box-shadow: 0 5px 14px rgba(0, 0, 0, .12);
    transition: transform .18s ease, background .18s ease;
}

.st-key-sugerencias button:hover {
    transform: translateY(-2px);
}

/* Animación discreta de la bienvenida */
@keyframes entrada-suave {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

.bienvenida {
    animation: entrada-suave .4s ease-out both;
}

.st-key-borrar_conversacion button {
    color: #E4ADB3 !important;
    border: 1px solid rgba(189, 98, 107, .35) !important;
    justify-content: center !important;
}

.st-key-borrar_conversacion button:hover {
    background: rgba(182, 83, 92, .15) !important;
}

@media (prefers-reduced-motion: reduce) {
    .bienvenida {
        animation: none !important;
    }

    div[class*="st-key-tarjeta_historial_"],
    div[class*="st-key-formulario_"],
    div[class*="st-key-formulario_"] button,
    .st-key-sugerencias button {
        transition: none !important;
        transform: none !important;
    }
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Verificación del modelo
# ─────────────────────────────────────────────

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
st.markdown("""
<style>
/* SIDEBAR: elimina borde y línea del control de tamaño */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
    border: 0 !important;
    outline: 0 !important;
    box-shadow: none !important;
}

[data-testid="stSidebarResizeHandle"],
[data-testid="stSidebarResizeHandle"]::before,
[data-testid="stSidebarResizeHandle"]::after {
    background: transparent !important;
    border: 0 !important;
    outline: 0 !important;
    box-shadow: none !important;
}

/* FORMULARIO: un único contenedor de vidrio */
[data-testid="stForm"] {
    background: rgba(120, 169, 205, .10) !important;
    border: 1px solid rgba(198, 222, 241, .40) !important;
    border-radius: 22px !important;
    padding: 14px 18px !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.09),
        0 12px 32px rgba(0,0,0,.22) !important;
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
}

/* Quita el fondo blanco de TODAS las capas del textarea */
[data-testid="stForm"] [data-testid="stTextArea"],
[data-testid="stForm"] [data-testid="stTextArea"] > div,
[data-testid="stForm"] [data-baseweb="textarea"],
[data-testid="stForm"] [data-baseweb="textarea"] > div,
[data-testid="stForm"] [data-baseweb="base-input"] {
    background: transparent !important;
    background-color: transparent !important;
    border: 0 !important;
    outline: 0 !important;
    box-shadow: none !important;
}

[data-testid="stForm"] textarea {
    background: transparent !important;
    background-color: transparent !important;
    color: #F2F7FC !important;
    -webkit-text-fill-color: #F2F7FC !important;
    caret-color: #F2F7FC !important;
    border: 0 !important;
    outline: 0 !important;
    box-shadow: none !important;
    padding: 12px 4px !important;
    font-size: 16px !important;
    line-height: 1.5 !important;
    resize: none !important;
}

[data-testid="stForm"] textarea::placeholder {
    color: #BDCFDF !important;
    -webkit-text-fill-color: #BDCFDF !important;
    opacity: 1 !important;
}

/* Oculta la indicación de teclado dentro del campo */
[data-testid="stForm"] [data-testid="InputInstructions"] {
    display: none !important;
}

/* BOTÓN DE ENVÍO: fondo rojo y flecha blanca */
[data-testid="stFormSubmitButton"] button {
    background: #B6535C !important;
    background-color: #B6535C !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255,255,255,.12) !important;
    border-radius: 13px !important;
    min-height: 44px !important;
    box-shadow: 0 5px 14px rgba(0,0,0,.22) !important;
    transition: background .18s ease, transform .18s ease;
}

[data-testid="stFormSubmitButton"] button *,
[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-size: 24px !important;
}

[data-testid="stFormSubmitButton"] button:hover {
    background: #C56870 !important;
    background-color: #C56870 !important;
    transform: translateY(-2px);
}

[data-testid="stForm"]:focus-within {
    border-color: rgba(216,235,250,.75) !important;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
/* Menú lateral como panel independiente */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        165deg,
        #183D56 0%,
        #102D44 55%,
        #0B2338 100%
    ) !important;

    margin: 16px 0 16px 14px !important;
    height: calc(100dvh - 32px) !important;

    border: none !important;
    border-radius: 24px !important;

    box-shadow:
        12px 12px 32px rgba(0, 0, 0, .35),
        inset 0 1px 0 rgba(204, 229, 248, .13),
        inset -1px 0 0 rgba(204, 229, 248, .08) !important;

    overflow: hidden;
}

section[data-testid="stSidebar"] > div {
    background: transparent !important;
}

/* Marca centrada con más separación */
.marca {
    text-align: center;
    padding: 20px 0 28px !important;
}

.marca-titulo {
    text-shadow: 0 4px 15px rgba(0, 0, 0, .20);
}

.marca-subtitulo {
    color: #BCD2E4 !important;
}

/* Botón principal con mayor presencia */
.st-key-nueva_conversacion button {
    background: rgba(151, 193, 225, .12) !important;
    border: 1px solid rgba(194, 222, 243, .38) !important;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, .07),
        0 6px 16px rgba(0, 0, 0, .15) !important;
}

.st-key-nueva_conversacion button:hover {
    background: rgba(151, 193, 225, .22) !important;
}

/* Historial destacado sobre el nuevo fondo */
div[class*="st-key-tarjeta_historial_"] {
    background: rgba(4, 19, 33, .22) !important;
    border: 1px solid rgba(178, 211, 237, .18) !important;
    box-shadow: 0 5px 14px rgba(0, 0, 0, .12) !important;
}

div[class*="st-key-tarjeta_historial_"]:hover {
    background: rgba(107, 163, 205, .18) !important;
    border-color: rgba(193, 223, 246, .40) !important;
}

div[class*="st-key-tarjeta_historial_activa_"] {
    background: rgba(101, 163, 211, .26) !important;
    border-left: 3px solid #C56B75 !important;
}

/* Sin el antiguo separador blanco */
[data-testid="stSidebarResizeHandle"],
[data-testid="stSidebarResizeHandle"]::before,
[data-testid="stSidebarResizeHandle"]::after {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

@media (max-width: 700px) {
    section[data-testid="stSidebar"] {
        margin: 0 !important;
        height: 100dvh !important;
        border-radius: 0 22px 22px 0 !important;
    }
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
/* Ambos paneles comienzan a la misma altura */
[data-testid="stMainBlockContainer"] {
    padding-top: 16px !important;
    padding-bottom: 16px !important;
}

.st-key-panel_chat {
    margin-top: 0 !important;
    min-height: calc(100dvh - 32px) !important;
    box-sizing: border-box !important;
    border-radius: 24px !important;
}

section[data-testid="stSidebar"] {
    margin-top: 16px !important;
    margin-bottom: 16px !important;
    height: calc(100dvh - 32px) !important;
    box-sizing: border-box !important;
    border-radius: 24px !important;
}

/* Quita el espacio automático encima del contenido lateral */
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
    padding-top: 16px !important;
}

/* En pantallas pequeñas el menú mantiene su comportamiento desplegable */
@media (max-width: 700px) {
    section[data-testid="stSidebar"] {
        margin: 0 !important;
        height: 100dvh !important;
        border-radius: 0 22px 22px 0 !important;
    }

    .st-key-panel_chat {
        min-height: calc(100dvh - 32px) !important;
    }
}
</style>
""", unsafe_allow_html=True)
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
            st.session_state.confirmar_borrado = (
                st.session_state.conversacion_id
            )

        pendiente = st.session_state.get("confirmar_borrado")

        if pendiente == st.session_state.conversacion_id:
            st.caption("¿Quieres eliminar esta conversación del historial?")

            confirmar, cancelar = st.columns(2)

            with confirmar:
                if st.button(
                    "Eliminar",
                    key="confirmar_eliminar",
                    use_container_width=True,
                ):
                    try:
                        eliminar_conversacion(pendiente)
                        nueva_conversacion()
                        st.session_state.pop("confirmar_borrado", None)
                        st.rerun()
                    except (sqlite3.Error, OSError):
                        st.error("No se pudo eliminar la conversación.")

            with cancelar:
                if st.button(
                    "Cancelar",
                    key="cancelar_eliminar",
                    use_container_width=True,
                ):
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
    with st.form(
    key=f"formulario_{ubicacion}",
    clear_on_submit=True,
    border=True,
):
        texto = st.text_area(
            "Tu pregunta",
            placeholder=(
                "¿Qué te gustaría saber?"
                if bienvenida
                else "Escribe tu pregunta…"
            ),
            label_visibility="collapsed",
            height=90 if bienvenida else 75,
            key=f"texto_{ubicacion}",
        )

        etiqueta, boton = st.columns([12, 1])

        with etiqueta:
            st.markdown(
                '<div class="compositor-etiqueta">'
                'Asistente universitario'
                '</div>',
                unsafe_allow_html=True,
            )

        with boton:
            enviado = st.form_submit_button(
                "↑",
                use_container_width=True,
            )

    if enviado and texto.strip():
        return texto.strip()

    return None
# ─────────────────────────────────────────────
# Área principal
# ─────────────────────────────────────────────

with st.container(key="panel_chat"):
    st.markdown("""
<div class="encabezado">
    <div>
        <div class="encabezado-titulo">Asistente UPQ</div>
        <div class="encabezado-subtitulo">
            Formando talento automotriz
        </div>
    </div>
    <a class="enlace-oficial"
       href="https://www.upq.mx/#/"
       target="_blank"
       rel="noopener noreferrer">
        Página oficial ↗
    </a>
</div>
""", unsafe_allow_html=True)

    if st.session_state.get("error_guardado"):
        st.warning(st.session_state.pop("error_guardado"))

    hay_conversacion = any(
        mensaje.get("role") == "user"
        for mensaje in st.session_state.mensajes
    )

    pregunta = None

    if not hay_conversacion:
        st.markdown("""
<div class="bienvenida">
    <div class="bienvenida-etiqueta">
        INFORMACIÓN UNIVERSITARIA
    </div>
    <h1>
        Tu próxima pregunta,<br>
        <strong>un paso más cerca.</strong>
    </h1>
    <p>Resuelve tus dudas sobre la UPQ.</p>
</div>
""", unsafe_allow_html=True)

        with st.container(key="compositor_inicio"):
            pregunta = campo_pregunta(
                "inicio",
                bienvenida=True,
            )

        st.markdown(
            '<div class="sugerencias-titulo">'
            'Puedes empezar con una pregunta'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.container(key="sugerencias"):
            columnas = st.columns(3)

            sugerencias = [
                "¿Qué carreras ofrecen?",
                "¿Cómo consulto mi beca?",
                "¿Qué talleres hay?",
            ]

            for numero, (columna, texto) in enumerate(
                zip(columnas, sugerencias)
            ):
                with columna:
                    if st.button(
                        texto,
                        key=f"sugerencia_{numero}",
                        use_container_width=True,
                    ):
                        pregunta = texto

        st.markdown("""
<div class="nota-inicio">
    También puedes retomar una conversación del historial.
</div>
""", unsafe_allow_html=True)

    else:
        st.markdown(
            '<div class="titulo-conversacion">'
            'CONVERSACIÓN ACTUAL'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.container(height=480, border=False):
            for indice, mensaje in enumerate(st.session_state.mensajes):
                mostrar_mensaje(mensaje, indice)

        with st.container(key="compositor_chat"):
            pregunta = campo_pregunta("chat")

    st.markdown("""
<div class="pie">
    <span>Proyecto estudiantil</span>
    <span>Información UPQ</span>
</div>
""", unsafe_allow_html=True)

    if pregunta and pregunta.strip():
        with st.spinner("Preparando tu respuesta…"):
            procesar_pregunta(pregunta.strip())