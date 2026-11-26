from pathlib import Path
import re

import joblib
import streamlit as st

st.set_page_config(
    page_title="Asistente UPQ",
    page_icon="🎓",
    layout="centered"
)

BASE = Path(__file__).resolve().parent


@st.cache_resource
def cargar_archivos():
    modelo = joblib.load(BASE / "modelo.pkl")
    vectorizador = joblib.load(BASE / "vectorizador.pkl")
    respuestas = joblib.load(BASE / "respuestas.pkl")
    return modelo, vectorizador, respuestas


modelo, vectorizador, respuestas = cargar_archivos()

UMBRAL = 0.18
DIFERENCIA_MINIMA = 0.03

st.markdown("""
<style>
    .stApp {
        background: #fff8fb;
        color: #392d35;
    }

    .block-container {
        max-width: 850px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .encabezado {
        background: linear-gradient(120deg, #f8dce8, #eee4fa);
        padding: 30px;
        border-radius: 24px;
        margin-bottom: 18px;
        border: 1px solid #eed5e1;
    }

    .etiqueta {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        color: #82556c;
        margin-bottom: 10px;
    }

    .encabezado h1 {
        font-size: 34px;
        color: #472e40;
        padding: 0;
        margin: 0 0 10px;
    }

    .encabezado p {
        color: #715a69;
        font-size: 16px;
        margin: 0;
        line-height: 1.6;
    }

    .bienvenida {
        text-align: center;
        padding: 25px 12px 15px;
    }

    .bienvenida h3 {
        color: #604657;
        margin-bottom: 8px;
    }

    .bienvenida p {
        color: #826e7b;
    }

    div[data-testid="stChatMessage"] {
        background: #ffffff;
        border: 1px solid #f0e1e8;
        border-radius: 18px;
        margin-bottom: 14px;
        padding: 18px;
    }

    div[data-testid="stChatMessage"] p {
        color: #392d35;
    }

    div[data-testid="stChatInput"] {
        border-radius: 18px;
        border: 1px solid #dfbacd;
    }

    .stButton > button {
        border-radius: 12px;
        border: 1px solid #e8cddd;
        background: #ffffff;
        color: #75465f;
        min-height: 44px;
    }

    .stButton > button:hover {
        border-color: #bd789b;
        background: #fcecf4;
        color: #75465f;
    }

    div[data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid #f0e1e8;
        border-radius: 14px;
    }

    .nota {
        text-align: center;
        color: #8c7784;
        font-size: 12px;
        margin-top: 18px;
    }
</style>
""", unsafe_allow_html=True)

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

st.markdown("""
<div class="encabezado">
    <div class="etiqueta">TU GUÍA UNIVERSITARIA</div>
    <h1>🎓 Asistente UPQ</h1>
    <p>Encuentra información para tu vida universitaria.<br>
    Escribe tu pregunta y consulta los servicios incluidos.</p>
</div>
""", unsafe_allow_html=True)

col_info, col_limpiar = st.columns([3, 1])

with col_info:
    st.caption("Proyecto estudiantil · Información de la UPQ")

with col_limpiar:
    if st.button("↻ Nuevo chat", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()

with st.expander("¿Sobre qué puedo preguntar?"):
    st.markdown("""
- **Universidad:** ubicación y contacto de Orientación Educativa.
- **Sistema Integral:** acceso, contraseña y datos personales.
- **Servicios académicos:** calendario, kardex y cuotas.
- **Trámites:** pre-registro, seguimiento de becas, proceso de
  estadías y servicio social en Orientación Educativa.
    """)

pregunta_ejemplo = None

if not st.session_state.mensajes:
    st.markdown("""
    <div class="bienvenida">
        <h3>Hola, ¿en qué puedo ayudarte?</h3>
        <p>Escribe una consulta o elige una de estas preguntas.</p>
    </div>
    """, unsafe_allow_html=True)

    ejemplos = [
        ("📍 Ubicación", "¿Dónde está la UPQ?"),
        ("🔑 Contraseña", "¿Cómo recupero mi contraseña?"),
        ("📅 Calendario", "¿Dónde consulto el calendario escolar?")
    ]

    columnas = st.columns(3)

    for columna, (titulo, consulta) in zip(columnas, ejemplos):
        with columna:
            if st.button(titulo, use_container_width=True):
                pregunta_ejemplo = consulta

for mensaje in st.session_state.mensajes:
    avatar = "🌷" if mensaje["role"] == "user" else "🎓"

    with st.chat_message(mensaje["role"], avatar=avatar):
        st.write(mensaje["content"])

pregunta_escrita = st.chat_input("¿Qué te gustaría saber de la UPQ?")
pregunta = pregunta_escrita or pregunta_ejemplo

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
            "No logré identificar tu consulta con suficiente "
            "confianza. Puedes escribirla de otra manera o "
            "consultar los temas disponibles arriba."
        )
    else:
        respuesta = respuestas[intencion]

    st.session_state.mensajes.extend([
        {"role": "user", "content": pregunta},
        {"role": "assistant", "content": respuesta}
    ])

    st.rerun()

st.markdown("""
<div class="nota">
    Asistente creado como proyecto académico.
    Confirma fechas, costos y requisitos vigentes con el área correspondiente.
</div>
""", unsafe_allow_html=True)