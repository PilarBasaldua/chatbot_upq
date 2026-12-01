from pathlib import Path
from datetime import datetime
from html import escape
import re
import json
import hashlib
import sklearn
from motor_chat import responder, html_enlaces

import joblib
import streamlit as st


st.set_page_config(
    page_title="UPQ · Asistente universitario",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

BASE = Path(__file__).resolve().parent
# Los umbrales se generan en config_chat.json usando validación.
# No se fijan ni se entrenan modelos dentro de la interfaz.


def verificar_entrenamiento():
    requeridos = ["modelo.pkl", "vectorizador.pkl", "respuestas.pkl", "alcance.pkl",
                  "entrenamiento_manifest.json", "config_chat.json",
                  "conocimiento.json", "eventos.json", "datos_upq.csv"]
    if any(not (BASE / nombre).exists() for nombre in requeridos):
        st.info("Primero ejecuta entrenamiento.ipynb completo o ejecuta entrenar.py en tu entorno virtual. Después reinicia el chat.")
        st.stop()
    manifiesto = json.loads((BASE / "entrenamiento_manifest.json").read_text(encoding="utf-8"))
    if manifiesto["sklearn"] != sklearn.__version__:
        st.error("El modelo se entrenó con otra versión de scikit-learn. Ejecuta el entrenamiento en este entorno antes de abrir el chat.")
        st.stop()
    for nombre, esperado in manifiesto["archivos"].items():
        archivo = BASE / nombre
        if not archivo.exists() or hashlib.sha256(archivo.read_bytes()).hexdigest() != esperado:
            st.error("Los datos o los archivos entrenados cambiaron y no pertenecen a la misma versión. Ejecuta de nuevo el entrenamiento completo y reinicia el chat.")
            st.stop()
    return manifiesto


@st.cache_resource
def cargar_archivos(firma):
    return (
        joblib.load(BASE / "modelo.pkl"),
        joblib.load(BASE / "vectorizador.pkl"),
        joblib.load(BASE / "respuestas.pkl"),
        joblib.load(BASE / "alcance.pkl")
    )


manifiesto = verificar_entrenamiento()
firma = json.dumps(manifiesto["archivos"], sort_keys=True)
modelo, vectorizador, respuestas, modelo_alcance = cargar_archivos(firma)

st.markdown("""
<style>
    /* Paleta aproximada 60 / 30 / 10 */
    :root {
        --crema: #F7F3EA;
        --oliva: #DEE2D2;
        --guinda: #702D43;
        --tinta: #30382E;
    }

    .stApp,
    [data-testid="stMain"],
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div {
        background: var(--crema);
        color: var(--tinta);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 920px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Encabezado */
    .cabecera {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 24px 0;
        border-bottom: 1px solid #D8D7CB;
        margin-bottom: 16px;
    }

    .monograma {
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        width: 68px;
        height: 68px;
        border-radius: 20px;
        background: var(--guinda);
        color: #FFFFFF;
        font-family: Georgia, serif;
        font-size: 23px;
        letter-spacing: 1px;
    }

    .sobretitulo {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 2.5px;
        color: #626C56;
        margin-bottom: 5px;
    }

    .cabecera h1 {
        margin: 0;
        padding: 0;
        font-family: Georgia, serif;
        font-weight: 400;
        font-size: clamp(25px, 4vw, 36px);
        color: var(--tinta);
        line-height: 1.2;
    }

    .cabecera p {
        margin: 7px 0 0;
        color: #6B705F;
        font-size: 14px;
    }

    /* Conversación */
    .separador {
        text-align: center;
        margin: 20px 0 26px;
        color: #737968;
        font-size: 11px;
        letter-spacing: 1.5px;
    }

    .fila-mensaje {
        display: flex;
        width: 100%;
        margin-bottom: 18px;
    }

    .fila-mensaje.usuario {
        justify-content: flex-end;
    }

    .fila-mensaje.asistente {
        justify-content: flex-start;
    }

    .burbuja {
        max-width: 78%;
        padding: 15px 19px 10px;
        box-shadow: 0 2px 5px rgba(48, 56, 46, 0.04);
    }

    .usuario .burbuja {
        background: var(--guinda);
        color: #FFFFFF;
        border-radius: 20px 20px 5px 20px;
    }

    .asistente .burbuja {
        background: var(--oliva);
        color: var(--tinta);
        border-radius: 20px 20px 20px 5px;
    }

    .autor {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 7px;
        opacity: 0.8;
    }

    .contenido {
        font-size: 15px;
        line-height: 1.65;
        overflow-wrap: anywhere;
    }

    .hora {
        text-align: right;
        font-size: 10px;
        margin-top: 7px;
        opacity: 0.75;
    }

    .contenido a {
        color: #702D43;
        text-decoration: underline;
        text-underline-offset: 3px;
        font-weight: 600;
    }
    .usuario .contenido a { color: #FFFFFF; }
    .enlaces-respuesta { margin-top: 14px; line-height: 2; }
    /* Entrada de mensajes */
    [data-testid="stChatInput"] {
        background: #FFFDF8;
        border: 1px solid #B8BEAA;
        border-radius: 18px;
    }

    [data-testid="stChatInput"] textarea {
        color: var(--tinta);
        caret-color: var(--guinda);
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #777C6B;
    }

    [data-testid="stChatInputSubmitButton"] {
        color: var(--guinda);
    }

    /* Panel lateral */
    [data-testid="stSidebar"] {
        background: #E9EBDD;
        border-right: 1px solid #D3D8C4;
    }

    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] li {
        color: var(--tinta);
    }

    .stButton > button {
        background: #FFFDF8;
        color: var(--guinda);
        border: 1px solid #C9CDBD;
        border-radius: 12px;
        min-height: 44px;
    }

    .stButton > button:hover {
        background: #F0E8E6;
        color: var(--guinda);
        border-color: var(--guinda);
    }

    .nota {
        font-size: 11px;
        text-align: center;
        color: #747967;
        margin: 12px 0;
        line-height: 1.6;
    }

    @media (max-width: 600px) {
        .block-container {
            padding-top: 1rem;
        }

        .cabecera {
            gap: 12px;
        }

        .monograma {
            width: 54px;
            height: 54px;
            font-size: 19px;
            border-radius: 16px;
        }

        .burbuja {
            max-width: 90%;
            padding: 13px 15px 9px;
        }
    }
</style>
""", unsafe_allow_html=True)


def mensaje_inicial():
    return {
        "role": "assistant",
        "content": (
            "Hola, soy tu asistente de información UPQ. "
            "¿Qué te gustaría consultar hoy?"
        ),
        "hora": datetime.now().strftime("%H:%M")
    }


if "contexto_upq" not in st.session_state:
    st.session_state.contexto_upq = {}

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [mensaje_inicial()]


with st.sidebar:
    st.header("Tu guía UPQ")
    st.caption("Consulta los temas incluidos en el asistente.")

    st.subheader("Universidad")
    st.markdown("""
- Ubicación
- Carreras y modalidades documentadas
- Página oficial y accesos
- Contacto de Orientación Educativa
    """)

    st.subheader("Sistema Integral")
    st.markdown("""
- Acceso y recuperación de contraseña
- Actualización de datos personales
- Fechas documentadas de 2026 y kardex
- Consulta de cuotas
    """)

    st.subheader("Trámites y servicios")
    st.markdown("""
- Pre-registro de admisión
- Seguimiento de becas
- Proceso de estadías
- Servicio social en Orientación Educativa
    """)

    st.divider()

    if st.button("Nueva conversación", use_container_width=True):
        st.session_state.mensajes = [mensaje_inicial()]
        st.session_state.contexto_upq = {}
        st.rerun()

    st.caption(
        "Proyecto académico. Confirma fechas, costos y requisitos "
        "vigentes con el área correspondiente."
    )


st.markdown("""
<div class="cabecera">
    <div class="monograma">UPQ</div>
    <div>
        <div class="sobretitulo">INFORMACIÓN UNIVERSITARIA</div>
        <h1>Un espacio para tus dudas</h1>
        <p>Consulta, descubre y continúa con tu día.</p>
    </div>
</div>
<div class="nota">
    Abre el panel lateral para consultar los temas disponibles
    o iniciar una nueva conversación.
</div>
<div class="separador">CONVERSACIÓN ACTUAL</div>
""", unsafe_allow_html=True)


def mostrar_mensaje(mensaje, indice):
    es_usuario = mensaje["role"] == "user"
    clase = "usuario" if es_usuario else "asistente"
    autor = "TÚ" if es_usuario else "ASISTENTE UPQ"

    # Evita interpretar como HTML el texto de las preguntas.
    contenido = escape(str(mensaje["content"])).replace("\n", "<br>")
    if not es_usuario:
        enlaces_html = html_enlaces(mensaje.get("enlaces", []))
        if enlaces_html:
            contenido += '<div class="enlaces-respuesta">' + enlaces_html + '</div>'
    hora = escape(mensaje.get("hora", ""))

    st.markdown(
        f"""
        <div class="fila-mensaje {clase}">
            <div class="burbuja">
                <div class="autor">{autor}</div>
                <div class="contenido">{contenido}</div>
                <div class="hora">{hora}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


    if not es_usuario:
        fuente = mensaje.get("fuente")
        if fuente:
            st.caption("Fuente: " + fuente.get("documento", "Documentos del proyecto"))
        for j, enlace in enumerate(mensaje.get("enlaces", [])):
            relativo = enlace.get("archivo")
            if relativo:
                archivo = (BASE / relativo).resolve()
                carpeta = (BASE / "documentos").resolve()
                if archivo.is_relative_to(carpeta) and archivo.is_file():
                    st.download_button(
                        enlace["texto"], data=archivo.read_bytes(),
                        file_name=archivo.name, mime="application/pdf",
                        key=f"documento_{indice}_{j}"
                    )


for indice, mensaje in enumerate(st.session_state.mensajes):
    mostrar_mensaje(mensaje, indice)

pregunta = st.chat_input("Escribe tu mensaje…")

if pregunta and pregunta.strip():
    resultado = responder(
        pregunta, modelo, vectorizador, BASE,
        contexto=st.session_state.contexto_upq, modelo_alcance=modelo_alcance
    )
    st.session_state.contexto_upq = resultado["contexto"]
    hora_actual = datetime.now().strftime("%H:%M")
    st.session_state.mensajes.extend([
        {"role": "user", "content": pregunta, "hora": hora_actual},
        {
            "role": "assistant", "content": resultado["content"],
            "hora": hora_actual, "enlaces": resultado["enlaces"],
            "fuente": resultado["fuente"]
        }
    ])
    st.rerun()
