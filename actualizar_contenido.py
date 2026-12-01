from pathlib import Path
import csv
import json

from motor_chat import normalizar


BASE = Path(__file__).resolve().parent

ruta_conocimiento = BASE / "conocimiento.json"
ruta_datos = BASE / "datos_upq.csv"
ruta_motor = BASE / "motor_chat.py"

conocimiento = json.loads(
    ruta_conocimiento.read_text(encoding="utf-8")
)

respuestas = {
    "ubicacion": (
        "La Universidad Politécnica de Querétaro se encuentra en "
        "Carretera Estatal 420 s/n, El Marqués, Querétaro, "
        "C. P. 76240.\n\n"
        "Te dejo el enlace de Google Maps para que puedas "
        "ver la ubicación exacta."
    ),

    "contacto_orientacion": (
        "Puedes comunicarte con Orientación Educativa al "
        "442 101 9000, extensiones 365 y 366.\n\n"
        "¿Necesitas información sobre algún servicio del área?"
    ),

    "seguimiento_beca": (
        "¡Claro! Para septiembre-diciembre de 2026 se publicaron "
        "estos tipos de beca institucional:\n\n"
        "1. Exención de pago por vulnerabilidad.\n"
        "2. Exención de pago por excelencia académica.\n"
        "3. Beca por proyecto.\n\n"
        "Para revisar el resultado de tu solicitud:\n\n"
        "1. Entra al Sistema Integral con tu matrícula y contraseña.\n"
        "2. Abre el apartado de Becas.\n"
        "3. Revisa el estado de tu solicitud y el porcentaje "
        "otorgado para las becas de exención.\n"
        "4. Si solicitaste beca por proyecto, revisa el área "
        "que te asignaron.\n\n"
        "Estos tipos corresponden a ese periodo. Los requisitos "
        "y fechas para solicitar una nueva beca deben confirmarse "
        "en la convocatoria vigente."
    ),

    "recuperar_contrasena": (
        "No te preocupes, vamos paso a paso para recuperar "
        "tu acceso al Sistema Integral:\n\n"
        "1. Abre el acceso de alumnos.\n"
        "2. Busca la opción «¿Olvidaste tu contraseña?».\n"
        "3. Escribe el correo que registraste en la universidad.\n"
        "4. Revisa tu bandeja de entrada y la carpeta de spam.\n"
        "5. Sigue las instrucciones del mensaje de recuperación.\n\n"
        "Si no recibes el mensaje o todavía no puedes entrar, "
        "escribe a servicios.estudiantiles@upq.edu.mx. "
        "Solicita la actualización de tu contraseña e incluye "
        "tu nombre completo y matrícula.\n\n"
        "No compartas tu contraseña en el correo ni en este chat."
    ),

    "actualizar_datos": (
        "Claro, para actualizar tus datos personales:\n\n"
        "1. Entra al Sistema Integral.\n"
        "2. Abre «Información personal».\n"
        "3. Selecciona «Actualizar».\n"
        "4. Modifica los campos disponibles.\n"
        "5. Guarda los cambios.\n\n"
        "Si algún dato no se puede editar, comunícate con "
        "Servicios Estudiantiles para solicitar la corrección."
    ),

    "acceso_sistema": (
        "Para entrar a tu cuenta de estudiante:\n\n"
        "1. Abre el acceso de alumnos del Sistema Integral.\n"
        "2. Escribe tu matrícula y contraseña.\n"
        "3. Inicia sesión para consultar tus servicios.\n\n"
        "Si olvidaste tu contraseña, puedo explicarte "
        "cómo recuperar el acceso."
    ),

    "kardex": (
        "En tu kardex puedes revisar las materias de tu plan "
        "y tu avance académico.\n\n"
        "Para consultarlo:\n\n"
        "1. Entra al Sistema Integral.\n"
        "2. Abre «Desempeño escolar».\n"
        "3. Selecciona «Kardex».\n"
        "4. Revisa tus materias cursadas, pendientes "
        "y no acreditadas."
    ),

    "calendario_escolar": (
        "¿Qué fecha necesitas consultar?\n\n"
        "Puedo ayudarte con fechas de septiembre-diciembre "
        "de 2026 sobre:\n\n"
        "• Reinscripción.\n"
        "• Inicio de clases.\n"
        "• Altas y bajas de materias.\n"
        "• Recursamientos.\n"
        "• Solicitud de transporte.\n\n"
        "También tengo fechas de titulación de octubre de 2026. "
        "Todavía no tengo las fechas oficiales de exámenes "
        "o vacaciones."
    ),

    "pagina_oficial": (
        "¡Claro! Aquí tienes la página oficial de la UPQ "
        "y los accesos al Sistema Integral y a Admisiones.\n\n"
        "Puedes abrir el que necesites desde los enlaces "
        "de abajo."
    ),

    "carreras": (
        "¡Claro! Para el ingreso de septiembre de 2026, "
        "la oferta incluyó estas carreras:\n\n"
        "1. Licenciatura en Comercio Internacional y Aduanas.\n"
        "2. Licenciatura en Administración.\n"
        "3. Ingeniería Mecatrónica.\n"
        "4. Ingeniería en Tecnología Automotriz.\n"
        "5. Ingeniería en Manufactura Avanzada.\n"
        "6. Ingeniería en Tecnologías de la Información "
        "e Innovación Digital.\n"
        "7. Ingeniería de Datos e Inteligencia Artificial.\n\n"
        "¿Cuál te interesa? Dime su nombre y te comparto "
        "las modalidades y el TSU asociado para ese periodo."
    ),

    "preregistro": (
        "Te ayudo a comenzar tu proceso de admisión:\n\n"
        "1. Abre el módulo de Admisiones.\n"
        "2. Completa el formato de pre-registro para "
        "obtener tu folio.\n"
        "3. Revisa los requisitos y fechas de la convocatoria "
        "del periodo al que deseas ingresar.\n"
        "4. Sigue las instrucciones de pago, documentos "
        "y evaluaciones.\n\n"
        "El folio es el inicio del proceso, no la inscripción. "
        "La convocatoria de ingreso de septiembre de 2026 "
        "ya cerró; para un ingreso nuevo, revisa la convocatoria "
        "que corresponda."
    ),

    "proceso_estadias": (
        "Para comenzar a revisar tu estancia o estadía:\n\n"
        "1. Entra al Sistema Integral.\n"
        "2. Abre «Estancias y estadías».\n"
        "3. Revisa los documentos e indicaciones "
        "de tu programa.\n"
        "4. Confirma los requisitos y fechas con "
        "tu coordinación o asesor.\n\n"
        "Los documentos disponibles no incluyen todos los "
        "requisitos específicos de cada programa."
    ),

    "servicio_social_orientacion": (
        "Sí, puedes consultar la opción de realizar tu "
        "servicio social en Orientación Educativa.\n\n"
        "Para esta opción se señalan al menos 45 materias "
        "aprobadas y 480 horas durante seis meses. "
        "Confirma que estos requisitos apliquen a tu plan.\n\n"
        "El proceso general es:\n\n"
        "1. Comunícate con el área para preguntar "
        "por disponibilidad.\n"
        "2. Acuerda las actividades que realizarás.\n"
        "3. Prepara los tres reportes bimestrales "
        "con las firmas correspondientes.\n"
        "4. Cárgalos al Sistema Integral y sigue las "
        "indicaciones de entrega de Vinculación.\n"
        "5. Al terminar, solicita apoyo para "
        "la carta de liberación.\n\n"
        "Esta información corresponde al servicio social "
        "en Orientación Educativa."
    )
}

conocimiento["respuestas"].update(respuestas)

# Ubicación: mostrar únicamente el enlace al mapa.
conocimiento["enlaces"]["ubicacion"] = [
    {
        "texto": "Ver ubicación exacta en Google Maps",
        "url": (
            "https://www.google.com/maps/search/"
            "?api=1&query=Universidad+Politecnica+de+Queretaro"
            "+Carretera+Estatal+420"
        )
    }
]

# Se conservan las fuentes dentro del archivo para documentación.
ruta_conocimiento.write_text(
    json.dumps(conocimiento, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

with ruta_datos.open(
    encoding="utf-8-sig",
    newline=""
) as archivo:
    filas = list(csv.DictReader(archivo))

# Mantener las respuestas del corpus iguales a las del chat.
for fila in filas:
    categoria = fila["intencion"]
    fila["respuesta_oficial"] = conocimiento["respuestas"][categoria]

# Agregar preguntas generales y variantes de becas.
# La categoría antes tenía principalmente consultas de seguimiento.
preguntas_becas = [
    "¿Cuáles son las becas?",
    "¿Qué becas tiene la UPQ?",
    "¿Qué tipos de becas hay?",
    "Dame información sobre becas",
    "Becas",
    "¿La universidad ofrece becas?",
    "¿Qué apoyos económicos hay?",
    "¿Qué becas puedo solicitar?",
    "Quiero conocer las becas de la universidad",
    "¿Hay becas por buenas calificaciones?",
    "¿Qué es la beca por excelencia académica?",
    "¿Existe una beca por vulnerabilidad?",
    "¿Tienen becas por proyecto?",
    "¿Cuáles son los apoyos para estudiantes?",
    "Necesito información de una beca",
    "¿Hay exención de pago?",
    "¿Cómo sé si me dieron beca?",
    "¿Dónde veo mi porcentaje de beca?",
    "¿Dónde consulto mi beca por proyecto?",
    "¿Qué becas institucionales existen?",
    "Hola, ¿me puedes explicar las becas?",
    "¿Me dices qué becas maneja la UPQ?",
    "Quisiera saber sobre las becas disponibles",
    "¿Cuáles son las modalidades de beca?",
    "Información de becas institucionales"
]

existentes = {
    normalizar(fila["texto"])
    for fila in filas
}

agregadas = 0

for pregunta in preguntas_becas:
    clave = normalizar(pregunta)

    if clave not in existentes:
        filas.append({
            "texto": pregunta,
            "intencion": "seguimiento_beca",
            "respuesta_oficial": conocimiento["respuestas"][
                "seguimiento_beca"
            ]
        })

        existentes.add(clave)
        agregadas += 1

with ruta_datos.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as archivo:
    escritor = csv.DictWriter(
        archivo,
        fieldnames=[
            "texto",
            "intencion",
            "respuesta_oficial"
        ]
    )

    escritor.writeheader()
    escritor.writerows(filas)

# Simplificar también respuestas que se construyen en motor_chat.py.
motor = ruta_motor.read_text(encoding="utf-8")

cambios = [
    (
        "las preguntas frecuentes de la UPQ indican:",
        "sigue estos pasos:"
    ),
    (
        "En la convocatoria del segundo proceso de admisión "
        "para septiembre de 2026 aparece ",
        "Para el ingreso de septiembre de 2026, "
        "te comparto estos datos de "
    ),
    (
        "Modalidad indicada en esa convocatoria:",
        "Modalidad para ese periodo:"
    ),
    (
        "Estas son las fechas documentadas para "
        "septiembre-diciembre de 2026. "
        "No representan un calendario completo:",
        "Estas son las fechas que tengo para "
        "septiembre-diciembre de 2026:"
    ),
    (
        "Todavía no tengo un calendario oficial para ese año. "
        "Las fechas cargadas corresponden a "
        "septiembre-diciembre de 2026 y a titulación de "
        "octubre de 2026. No sería correcto usarlas "
        "para otro periodo.",
        "Todavía no tengo las fechas oficiales de ese año. "
        "Puedo ayudarte con fechas de septiembre-diciembre "
        "de 2026 y titulación de octubre de 2026."
    )
]

for anterior, nuevo in cambios:
    motor = motor.replace(anterior, nuevo)

ruta_motor.write_text(motor, encoding="utf-8")

print("Respuestas actualizadas.")
print(f"Preguntas nuevas de becas: {agregadas}")
print("Las fuentes se conservaron en conocimiento.json.")
print("Ahora ejecuta entrenar.py y reinicia el chat.")