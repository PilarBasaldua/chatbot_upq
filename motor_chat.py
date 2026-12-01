from pathlib import Path
from datetime import datetime, date
from zoneinfo import ZoneInfo
from html import escape
from urllib.parse import urlsplit
import json
import re
import unicodedata


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    texto = "".join(
        letra for letra in texto
        if not unicodedata.combining(letra)
    )

    equivalencias = {
        "cont5rasela": "contrasena",
        "contrasela": "contrasena",
        "contrasea": "contrasena",
        "ubi": "ubicacion",

        # Tecnología e Innovación Digital
        "tiid": "tecnologias de la informacion e innovacion digital",
        "tiidi": "tecnologias de la informacion e innovacion digital",

        # Nombres cortos y equivalencias configurables.
        # Las siglas no se presentan como denominaciones oficiales.
        "lcia": "comercio internacional y aduanas",
        "comercio": "comercio internacional y aduanas",

        "ladm": "administracion",
        "admin": "administracion",

        "im": "mecatronica",
        "meca": "mecatronica",

        "ita": "tecnologia automotriz",
        "automotriz": "tecnologia automotriz",

        "ima": "manufactura avanzada",
        "manu": "manufactura avanzada",

        "idia": "ingenieria de datos e inteligencia artificial",
    }

    for anterior, nuevo in equivalencias.items():
        texto = re.sub(
            rf"\b{re.escape(anterior)}\b",
            nuevo,
            texto
        )

    return re.sub(r"\s+", " ", texto).strip()


def fecha_local():
    return datetime.now(
        ZoneInfo("America/Mexico_City")
    ).date()


def formato_fecha(valor):
    meses = [
        "enero", "febrero", "marzo", "abril",
        "mayo", "junio", "julio", "agosto",
        "septiembre", "octubre", "noviembre", "diciembre"
    ]

    fecha = date.fromisoformat(valor)

    return (
        f"{fecha.day} de {meses[fecha.month - 1]} "
        f"de {fecha.year}"
    )


def seleccionar_carrera(texto, carreras):
    texto = normalizar(texto)

    for carrera in carreras:
        for alias in carrera["alias"]:
            patron = rf"\b{re.escape(normalizar(alias))}\b"

            if re.search(patron, texto):
                return carrera

    return None


def preparar_consulta(texto, contexto):
    tema = contexto.get("intencion")

    if any(
        expresion in texto
        for expresion in [
            "cambiando de tema",
            "otra cosa",
            "ahora quiero"
        ]
    ):
        return texto

    if tema == "seguimiento_beca":
        continuacion = any(
            palabra in texto
            for palabra in [
                "aprobaron", "resultado", "porcentaje",
                "solicitarla", "requisitos", "me la dieron",
                "beneficiaron", "cuanto dan", "cuanto pagan",
                "otorgaron", "area", "asignaron", "asignada",
                "asignado", "asignacion",
            ]
        )

        otro_tema = any(
            palabra in texto
            for palabra in [
                "carrera", "modalidad", "contrasena",
                "ubicacion", "kardex", "boleta"
            ]
        )

        if continuacion and not otro_tema:
            return "seguimiento de beca " + texto

    if tema == "carreras":
        if (
            any(
                palabra in texto
                for palabra in [
                    "modalidad", "presencial", "mixta",
                    "sabatina", "horario", "tsu"
                ]
            )
            and "beca" not in texto
        ):
            return "informacion de carreras " + texto

    if tema == "calendario_escolar":
        if re.match(
            r"^[¿¡ ]*(y |la fecha|el plazo|cuando)",
            texto
        ):
            return "calendario escolar fechas " + texto

    return texto


PERIODO_BECAS = (
    "Estos requisitos corresponden a enero–abril de 2026. "
    "La solicitud para ese periodo ya cerró. "
    "Para solicitar un apoyo nuevo, revisa la convocatoria vigente."
)

BECAS = {
    "excelencia": (
        "La beca por excelencia académica es una opción "
        "que puedes revisar si tienes un desempeño académico alto.\n\n"
        "Para enero–abril de 2026 se pedía:\n"
        "1. Estar inscrito en el cuatrimestre en curso.\n"
        "2. Tener promedio general de 9.5 o más.\n"
        "3. No tener ninguna materia reprobada en el historial.\n"
        "4. No haber incumplido el reglamento universitario.\n\n"
        "El beneficio es una exención del pago de reinscripción. "
        "El porcentaje depende de la asignación del Comité "
        "de Becas y del presupuesto disponible.\n\n"
        "Las solicitudes fueron del 10 de noviembre "
        "al 5 de diciembre de 2025."
    ),

    "vulnerabilidad": (
        "La exención de pago por vulnerabilidad es una opción "
        "que puedes revisar si tienes dificultades económicas.\n\n"
        "Para enero–abril de 2026 se pedía:\n"
        "1. Estar inscrito en el cuatrimestre en curso.\n"
        "2. No recibir otro beneficio económico de la UPQ.\n"
        "3. Haber respondido el cuestionario socioeconómico "
        "y demográfico del periodo.\n"
        "4. Asistir a una entrevista si Orientación Educativa "
        "la solicitaba.\n"
        "5. No haber incumplido el reglamento universitario.\n\n"
        "El Comité evaluaba el grado de vulnerabilidad. "
        "El beneficio se aplicaba al pago de reinscripción.\n\n"
        "Las solicitudes fueron del 18 al 23 de noviembre de 2025."
    ),

    "proyecto": (
        "La beca por proyecto consiste en colaborar en "
        "actividades administrativas o proyectos de la UPQ.\n\n"
        "Para enero–abril de 2026 incluía:\n"
        "• Apoyo mensual de $2,500.\n"
        "• Participación del 7 de enero al 24 de abril de 2026.\n"
        "• Dedicación de 20 horas semanales, cuatro horas diarias.\n\n"
        "Requisitos principales:\n"
        "1. Estar inscrito en el cuatrimestre en curso.\n"
        "2. Tener promedio general mínimo de 8.0.\n"
        "3. No haber incumplido proyectos anteriores "
        "o el reglamento universitario.\n"
        "4. Solicitar el apoyo en el SII dentro del periodo.\n\n"
        "Las solicitudes fueron del 10 de noviembre "
        "al 5 de diciembre de 2025.\n\n"
        "Las personas seleccionadas debían firmar carta "
        "compromiso y acuerdo de confidencialidad, "
        "y presentar reportes de actividades."
    )
}


def responder_becas(texto, contexto):
    seleccionadas = []
    nuevo = {"intencion": "seguimiento_beca"}
    pregunta_area = bool(re.search(
        r"\b(area|asignacion|asignaron|asignada|asignado)\b",
        texto
    ))

    es_proyecto = (
        "proyecto" in texto
        or (
            contexto.get("intencion") == "seguimiento_beca"
            and contexto.get("beca") == "proyecto"
        )
    )

    if pregunta_area and es_proyecto:
        nuevo["beca"] = "proyecto"

        return (
            "Para revisar qué área te asignaron "
            "en tu beca por proyecto:\n\n"
            "1. Entra al Sistema Integral con tu matrícula "
            "y contraseña.\n"
            "2. Consulta la información de tu beca por proyecto.\n"
            "3. Revisa el área asignada y las indicaciones "
            "que recibiste por correo.\n\n"
            "Si el área no aparece, comunícate con "
            "Servicios Estudiantiles para consultar "
            "el seguimiento de tu asignación.\n\n"
            "La instrucción de consultar el área en el sistema "
            "corresponde al periodo septiembre-diciembre de 2026.",
            nuevo
        )

    if any(
        palabra in texto
        for palabra in [
            "excelencia", "buen promedio",
            "buenas calificaciones", "alto promedio"
        ]
    ):
        seleccionadas.append("excelencia")

    if any(
        palabra in texto
        for palabra in [
            "vulnerabilidad", "problemas economicos",
            "dificultades economicas", "bajos recursos",
            "no tengo dinero"
        ]
    ):
        seleccionadas.append("vulnerabilidad")

    if "proyecto" in texto:
        seleccionadas.append("proyecto")

    promedio = re.search(
        r"promedio\s*(?:general\s*)?(?:de\s*|es\s*)?"
        r"(10(?:[.,]0+)?|[0-9](?:[.,][0-9]+)?)\b",
        texto
    )

    introduccion = ""

    if promedio and not seleccionadas:
        valor = float(promedio.group(1).replace(",", "."))

        if valor >= 9.5:
            seleccionadas = ["excelencia"]

        elif valor >= 8:
            seleccionadas = ["proyecto"]
            introduccion = (
                "Por tu promedio puedes revisar la beca por "
                "proyecto, si puedes cumplir su dedicación "
                "y los demás requisitos. Excelencia pedía "
                "un mínimo de 9.5 para ese periodo.\n\n"
            )

        else:
            seleccionadas = ["vulnerabilidad"]
            introduccion = (
                "Para ese periodo, excelencia pedía 9.5 "
                "y proyecto un mínimo de 8.0. Si también "
                "tienes dificultades económicas, puedes "
                "revisar vulnerabilidad.\n\n"
            )

    if seleccionadas:
        nuevo["beca"] = seleccionadas[0]

    elif contexto.get("intencion") == "seguimiento_beca":
        nuevo["beca"] = contexto.get("beca")

    consulta_resultado = any(
        palabra in texto
        for palabra in [
            "aprobaron", "resultado", "porcentaje",
            "me la dieron", "beneficiaron", "otorgaron"
        ]
    )

    if consulta_resultado:
        return (
            "Para revisar si te aprobaron la beca:\n\n"
            "1. Entra al Sistema Integral.\n"
            "2. Abre el apartado de Becas y consulta "
            "el estado de tu solicitud.\n"
            "3. Si es excelencia o vulnerabilidad, "
            "revisa el porcentaje asignado.\n"
            "4. Si es por proyecto, revisa el área asignada "
            "y las indicaciones recibidas por correo.\n\n"
            "Para enero–abril de 2026, los resultados se "
            "enviaron por correo el 17 de diciembre de 2025. "
            "El porcentaje de exención podía consultarse "
            "desde el 5 de enero de 2026.\n\n"
            "No tengo acceso a tu resultado personal.",
            nuevo
        )

    pide_detalle = any(
        palabra in texto
        for palabra in [
            "requisito", "cuanto", "consiste",
            "caracteristica", "solicitar"
        ]
    )

    if not seleccionadas and pide_detalle and nuevo.get("beca"):
        seleccionadas = [nuevo["beca"]]

    if seleccionadas:
        respuesta = introduccion + "\n\n".join(
            BECAS[nombre]
            for nombre in dict.fromkeys(seleccionadas)
        )

        if len(seleccionadas) > 1:
            respuesta += (
                "\n\nPuedes revisar ambas opciones, pero "
                "no significa que puedas recibirlas juntas: "
                "se establece una beca por cuatrimestre."
            )

        respuesta += (
            "\n\nCumplir los requisitos no garantiza "
            "la asignación.\n\n" + PERIODO_BECAS
        )

        return respuesta, nuevo

    return (
        "Puedes consultar estas becas institucionales:\n\n"
        "1. Exención de pago por excelencia académica.\n"
        "2. Exención de pago por vulnerabilidad.\n"
        "3. Beca por proyecto.\n\n"
        "¿Cuál te interesa? Dime su nombre para explicarte "
        "las características y requisitos disponibles.",
        nuevo
    )


def fechas_documentadas(texto, eventos, hoy):
    if re.search(r"\b(202[7-9]|203\d)\b", texto):
        return (
            "Todavía no tengo las fechas oficiales de ese año. "
            "Puedo ayudarte con fechas de septiembre-diciembre "
            "de 2026 y titulación de octubre de 2026.",
            []
        )

    if any(
        palabra in texto
        for palabra in [
            "examen", "vacacion", "navidad",
            "puente", "festivo"
        ]
    ):
        return (
            "Todavía no tengo las fechas oficiales de "
            "exámenes, vacaciones o días de descanso. "
            "Para incorporarlas necesito el calendario "
            "escolar completo.",
            []
        )

    elegidos = [
        evento for evento in eventos
        if any(alias in texto for alias in evento["alias"])
    ]

    if not elegidos:
        elegidos = eventos

    lineas = [
        "Estas son las fechas que tengo para "
        "septiembre-diciembre de 2026:"
    ]
    archivos = []

    for evento in elegidos:
        inicio = date.fromisoformat(evento["inicio"])
        fin = date.fromisoformat(evento["fin"])

        if hoy > fin:
            estado = "Periodo cerrado"
        elif inicio <= hoy:
            estado = "En curso"
        else:
            estado = "Próximo"

        if inicio == fin:
            periodo = formato_fecha(evento["inicio"])
        else:
            periodo = (
                f"del {formato_fecha(evento['inicio'])} "
                f"al {formato_fecha(evento['fin'])}"
            )

        lineas.append(
            f"• {evento['evento']}: {periodo}. "
            f"Estado: {estado}."
        )

        if evento["archivo"] not in archivos:
            archivos.append(evento["archivo"])

    enlaces = [
        {
            "texto": "Ver documento: "
            + Path(archivo).stem.replace("_", " "),
            "archivo": archivo
        }
        for archivo in archivos
    ]

    return "\n\n".join(lineas), enlaces


def responder(
    pregunta,
    modelo,
    vectorizador,
    base,
    contexto=None,
    hoy=None,
    modelo_alcance=None
):
    base = Path(base)
    contexto = dict(contexto or {})

    conocimiento = json.loads(
        (base / "conocimiento.json").read_text(encoding="utf-8")
    )
    config = json.loads(
        (base / "config_chat.json").read_text(encoding="utf-8")
    )
    eventos = json.loads(
        (base / "eventos.json").read_text(encoding="utf-8")
    )

    texto = normalizar(pregunta)
    consulta = preparar_consulta(texto, contexto)
    vector = vectorizador.transform([consulta])

    probabilidades = modelo.predict_proba(vector)[0]
    orden = probabilidades.argsort()[::-1]

    categoria = str(modelo.classes_[orden[0]])
    confianza = float(probabilidades[orden[0]])
    margen = confianza - float(probabilidades[orden[1]])

    alcance = 1.0

    if modelo_alcance is not None:
        indice = list(modelo_alcance.classes_).index(1)
        alcance = float(
            modelo_alcance.predict_proba(vector)[0, indice]
        )

    metadatos = {
        "intencion": categoria,
        "confianza": confianza,
        "margen": margen,
        "alcance": alcance
    }

    if (
        not texto
        or vector.nnz == 0
        or categoria == "fuera_de_tema"
        or confianza < config["umbral"]
        or margen < config["margen"]
        or alcance < config.get("limite_alcance", 0)
    ):
        return {
            "content": (
                "No estoy segura de qué información necesitas. "
                "¿Puedes decirme el trámite o tema de la UPQ "
                "que quieres consultar?"
            ),
            "enlaces": [],
            "fuente": None,
            "fallback": True,
            "contexto": {},
            **metadatos
        }

    respuesta = conocimiento["respuestas"][categoria]
    enlaces = list(
        conocimiento["enlaces"].get(categoria, [])
    )
    fuente = conocimiento["fuentes"].get(categoria)
    nuevo = {"intencion": categoria}

    if categoria == "seguimiento_beca":
        respuesta, nuevo = responder_becas(texto, contexto)

    elif categoria == "saludo":
        if any(
            palabra in texto
            for palabra in [
                "gracias", "adios", "hasta luego", "nos vemos"
            ]
        ):
            respuesta = (
                "¡Con gusto! Si tienes otra duda sobre "
                "la UPQ, aquí puedes consultarla. "
                "¡Que tengas un buen día!"
            )

    elif categoria == "recuperar_contrasena":
        if "correo" in texto and "institucional" in texto:
            respuesta = (
                "No te preocupes. Para recuperar el acceso "
                "a tu correo institucional:\n\n"
                "1. Escribe a info.tic@upq.edu.mx desde "
                "una cuenta a la que sí tengas acceso.\n"
                "2. Solicita actualizar la contraseña "
                "de tu correo institucional.\n"
                "3. Incluye tu nombre completo y matrícula.\n"
                "4. Espera las indicaciones del área TIC.\n\n"
                "No envíes contraseñas."
            )
            enlaces = [{
                "texto": "Escribir al área TIC",
                "url": "mailto:info.tic@upq.edu.mx"
            }]

        elif any(
            palabra in texto
            for palabra in [
                "temporal", "vencida", "expiro",
                "actualizar", "cambiar"
            ]
        ):
            respuesta = (
                "Si conoces tu contraseña actual y necesitas "
                "actualizarla:\n\n"
                "1. Abre el formulario de actualización.\n"
                "2. Escribe tu usuario y contraseña actual.\n"
                "3. Elige una contraseña nueva de al menos "
                "ocho caracteres alfanuméricos.\n"
                "4. Confírmala y envía el formulario.\n\n"
                "Si no recuerdas la contraseña actual, "
                "necesitas recuperar el acceso primero."
            )
            enlaces = [{
                "texto": "Actualizar contraseña",
                "url": (
                    "https://sistemaintegral.upq.edu.mx/"
                    "alumnos.php/password-renew"
                )
            }]

        else:
            enlaces = [
                enlace for enlace in enlaces
                if "temporal" not in enlace.get("texto", "")
            ]
            enlaces.append({
                "texto": "Contactar a Servicios Estudiantiles",
                "url": "mailto:servicios.estudiantiles@upq.edu.mx"
            })

    elif categoria == "carreras":
        carrera = seleccionar_carrera(
            texto,
            conocimiento["carreras"]
        )

        continuacion = bool(re.match(
            r"^[¿¡ ]*(y\b|la\b|el\b|esa\b|ese\b|si\b)",
            texto
        ))

        if (
            carrera is None
            and continuacion
            and contexto.get("intencion") == "carreras"
            and contexto.get("carrera")
        ):
            carrera = next(
                (
                    elemento
                    for elemento in conocimiento["carreras"]
                    if elemento["id"] == contexto["carrera"]
                ),
                None
            )

        if carrera:
            nuevo["carrera"] = carrera["id"]

            respuesta = (
                f"¡Claro! Te comparto estos datos de "
                f"{carrera['nombre']} para el ingreso "
                f"de septiembre de 2026:\n\n"
                f"• TSU asociado: {carrera['tsu']}.\n"
                f"• Modalidad: "
                f"{' y '.join(carrera['modalidades'])}.\n\n"
            )

            if "Mixta" in carrera["modalidades"]:
                respuesta += (
                    "La modalidad mixta contempla clases "
                    "presenciales los sábados y actividades "
                    "en plataforma durante la semana.\n\n"
                )

            respuesta += (
                "Para presencial, ese ingreso contemplaba "
                "el primer año de 07:00 a 13:40, con posibles "
                "actividades cocurriculares por la tarde, "
                "y turno vespertino desde el segundo año.\n\n"
                "Estos datos corresponden a ese periodo. "
                "¿Quieres conocer el proceso de admisión?"
            )

        elif any(
            palabra in texto
            for palabra in [
                "modalidad", "presencial", "mixta", "sabatina"
            ]
        ):
            respuesta = (
                "Para el ingreso de septiembre de 2026 "
                "se ofrecieron dos modalidades:\n\n"
                "• Presencial: primer año de 07:00 a 13:40, "
                "con posibles actividades por la tarde; "
                "desde el segundo año, turno vespertino.\n\n"
                "• Mixta: clases presenciales los sábados "
                "y actividades en plataforma durante la semana.\n\n"
                "Tecnología Automotriz e Ingeniería de Datos "
                "e Inteligencia Artificial aparecían únicamente "
                "en presencial. Las otras cinco carreras "
                "también aparecían en mixta.\n\n"
                "¿Qué carrera te interesa? La oferta "
                "de un periodo nuevo debe confirmarse."
            )

    elif categoria == "calendario_escolar":
        respuesta, enlaces_fechas = fechas_documentadas(
            texto,
            eventos,
            hoy or fecha_local()
        )
        enlaces = enlaces_fechas + enlaces

    elif categoria == "titulacion":
        nivel = None

        if any(
            palabra in texto
            for palabra in ["posgrado", "maestria", "doctorado"]
        ):
            nivel = "posgrado"

        elif any(
            palabra in texto
            for palabra in [
                "licenciatura", "ingenieria",
                "profesional asociado"
            ]
        ):
            nivel = "licenciatura"

        elif contexto.get("intencion") == "titulacion":
            nivel = contexto.get("nivel_titulacion")

        if nivel:
            nuevo["nivel_titulacion"] = nivel
            respuesta = conocimiento["titulacion"][nivel]

        else:
            respuesta = (
                "Te puedo explicar los requisitos, documentos, "
                "costos y pasos de titulación.\n\n"
                "¿Tu trámite es de licenciatura o de posgrado?\n\n"
                "La información disponible corresponde "
                "al proceso del 12 al 30 de octubre de 2026, "
                "que ya terminó."
            )

    elif categoria == "documentos_escolares":
        if "boleta" in texto and "historial" in texto:
            respuesta = (
                "No son exactamente lo mismo:\n\n"
                "• Boleta: muestra las calificaciones "
                "de los dos últimos cuatrimestres.\n"
                "• Historial académico: reúne las materias "
                "cursadas por cuatrimestre, sus calificaciones "
                "y el tipo de evaluación.\n\n"
                "Ambos se consultan en "
                "«Desempeño escolar» del Sistema Integral."
            )

        elif "boleta" in texto:
            respuesta = (
                "La boleta permite consultar las calificaciones "
                "de tus dos últimos cuatrimestres.\n\n"
                "1. Entra al Sistema Integral.\n"
                "2. Abre «Desempeño escolar».\n"
                "3. Selecciona «Boleta de calificaciones»."
            )

        elif "historial" in texto:
            respuesta = (
                "El historial académico muestra tus materias "
                "por cuatrimestre, calificaciones "
                "y tipo de evaluación.\n\n"
                "1. Entra al Sistema Integral.\n"
                "2. Abre «Desempeño escolar».\n"
                "3. Selecciona «Historial académico»."
            )

        elif any(
            palabra in texto
            for palabra in ["constancia", "certificado"]
        ):
            respuesta = (
                "Para solicitar una constancia o certificado:\n\n"
                "1. Consulta a Servicios Estudiantiles "
                "y especifica qué documento necesitas.\n"
                "2. Revisa los servicios disponibles en "
                "«Pagos → Pagos en proceso» del Sistema Integral.\n"
                "3. Confirma el concepto y los requisitos "
                "antes de realizar un pago.\n\n"
                "Todavía no tengo confirmados el costo "
                "y tiempo de entrega de cada documento."
            )

    if (
        categoria != "saludo"
        and re.match(
            r"^[¿¡ ]*(hola|buenas|buenos dias|buenas tardes)\b",
            texto
        )
    ):
        respuesta = "¡Hola! " + respuesta

    return {
        "content": respuesta,
        "enlaces": enlaces,
        "fuente": fuente,
        "fallback": False,
        "contexto": nuevo,
        **metadatos
    }


def html_enlaces(enlaces):
    salida = []

    for enlace in enlaces:
        url = enlace.get("url", "")

        if urlsplit(url).scheme not in {
            "https", "http", "mailto"
        }:
            continue

        salida.append(
            f'<a href="{escape(url, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">'
            f'{escape(enlace["texto"])}</a>'
        )

    return "<br>".join(salida)