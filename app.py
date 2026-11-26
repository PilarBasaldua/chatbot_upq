from pathlib import Path
from datetime import datetime
from html import escape
import re

import joblib
import streamlit as st


st.set_page_config(
    page_title="UPQ · Asistente universitario",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

BASE = Path(__file__).resolve().parent
UMBRAL = 0.18
DIFERENCIA_MINIMA = 0.03


@st.cache_resource
def cargar_archivos():
    return (
        joblib.load(BASE / "modelo.pkl"),
        joblib.load(BASE / "vectorizador.pkl"),
        joblib.load(BASE / "respuestas.pkl")
    )


modelo, vectorizador, respuestas = cargar_archivos()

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

    /* Entrada de mensajes */
    [data-testid="stChatInput"] {
        background: #FFFD F8;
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


if "mensajes" not in st.session_state:
    st.session_state.mensajes = [mensaje_inicial()]


with st.sidebar:
    st.header("Tu guía UPQ")
    st.caption("Consulta los temas incluidos en el asistente.")

    st.subheader("Universidad")
    st.markdown("""
- Ubicación
- Contacto de Orientación Educativa
    """)

    st.subheader("Sistema Integral")
    st.markdown("""
- Acceso y recuperación de contraseña
- Actualización de datos personales
- Calendario escolar y kardex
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


def mostrar_mensaje(mensaje):
    es_usuario = mensaje["role"] == "user"
    clase = "usuario" if es_usuario else "asistente"
    autor = "TÚ" if es_usuario else "ASISTENTE UPQ"

    # Evita interpretar como HTML el texto de las preguntas.
    contenido = escape(str(mensaje["content"])).replace("\n", "<br>")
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


for mensaje in st.session_state.mensajes:
    mostrar_mensaje(mensaje)


pregunta = st.chat_input("Escribe tu mensaje…")

if pregunta and pregunta.strip():
    texto = re.sub(r"\s+", " ", pregunta.lower()).strip()
    vector = vectorizador.transform([texto])

    probabilidades = modelo.predict_proba(vector)[0]
    orden = probabilidades.argsort()[::-1]

    posicion = orden[0]
    confianza = float(probabilidades[posicion])
    segunda_confianza = float(probabilidades[orden[1]])
    diferencia = confianza - segunda_confianza
    intencion = modelo.classes_[posicion]

    if (
        vector.nnz == 0
        or confianza < UMBRAL
        or diferencia < DIFERENCIA_MINIMA
    ):
        respuesta = (
            "No logré identificar tu consulta con suficiente confianza. "
            "¿Puedes escribirla de otra manera? En el panel lateral "
            "encontrarás los temas que puedo responder."
        )
    else:
        respuesta = respuestas[intencion]

    hora_actual = datetime.now().strftime("%H:%M")

    st.session_state.mensajes.extend([
        {
            "role": "user",
            "content": pregunta,
            "hora": hora_actual
        },
        {
            "role": "assistant",
            "content": respuesta,
            "hora": hora_actual
        }
    ])

    st.rerun()