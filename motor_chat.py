from pathlib import Path
from datetime import datetime, date
from zoneinfo import ZoneInfo
from html import escape
from urllib.parse import urlsplit
import json
import re
import unicodedata


def normalizar(texto):
    texto=unicodedata.normalize('NFKD',str(texto).lower())
    texto=''.join(c for c in texto if not unicodedata.combining(c))
    equivalencias={'cont5rasela':'contrasena','contrasela':'contrasena','contrasea':'contrasena','ubi':'ubicacion','asigaron':'asignaron'}
    # Mantener siglas como tokens: expandir TIID a muchos términos podía
    # ocultar la intención real de una pregunta sobre una cuenta externa.
    for anterior,nuevo in equivalencias.items():
        texto=re.sub(r'\b'+re.escape(anterior)+r'\b',nuevo,texto)
    return re.sub(r'\s+',' ',texto).strip()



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


def corregir_consulta(texto):
    """Variantes de escritura solo para inferencia; no cambia el vectorizador entrenado."""
    equivalencias = {
        "contrasña": "contrasena", "contrasna": "contrasena",
        "contrasnia": "contrasena", "sii": "sistema integral",
        "voley": "voleibol", "volei": "voleibol", "volley": "voleibol",
        "juebes": "jueves", "dond": "donde", "beo": "veo",
        "q": "que",
    }
    for anterior, nuevo in equivalencias.items():
        texto = re.sub(r"\b" + re.escape(anterior) + r"\b", nuevo, texto)
    return texto


def consulta_fuera_de_servicio(texto):
    """Reconoce el objeto solicitado antes de usar el tema previo."""
    if re.search(r"\b(caballos?|equitacion|hipica|hipismo)\b", texto):
        return "No tengo información sobre equitación o carreras de caballos. Puedo ayudarte con carreras, becas y servicios de la UPQ."
    if (re.search(r"\b(titular|titulo|titulacion|emplacar)\b", texto)
            and re.search(r"\b(mi|tu|un|el) (automovil|auto|carro|vehiculo|moto)\b", texto)):
        return "Ese es un trámite vehicular. Aquí puedo orientarte sobre titulación académica de la UPQ."
    if (re.search(r"\b(actualiz\w*|cambi\w*|modific\w*)\b", texto)
            and re.search(r"\b(datos|informacion|domicilio)\b", texto)
            and re.search(r"\b(tarjeta bancaria|tarjeta de credito|tarjeta de debito|cuenta bancaria|mi banco)\b", texto)):
        return "Para modificar datos de tu tarjeta o cuenta bancaria, utiliza los canales oficiales de tu banco. La opción de datos personales del SII corresponde a tu registro universitario."
    if (re.search(r"\b(instagram|facebook|netflix|tiktok|spotify|whatsapp)\b", texto)
            and re.search(r"contrasena|recuper|cuenta|acceso|sesion", texto)):
        return "La recuperación de esa cuenta se realiza con el servicio correspondiente. Aquí puedo ayudarte con accesos y trámites de la UPQ."
    if re.search(r"\b(partidos?|torneos?|liga)\b", texto) and re.search(r"\b(calendario|fechas?|cuando|horarios?)\b", texto):
        return "¿Te refieres a partidos de la UPQ o a otra liga? Tengo horarios de talleres deportivos, pero no un calendario de partidos."
    return None


def preparar_consulta(texto, contexto):
    tema = contexto.get("intencion")
    corto = re.sub(r"[^\w\s]", "", texto).strip()

    if any(p in texto for p in [
        "cambiando de tema", "otra cosa", "ahora quiero"
    ]):
        return texto

    if any(p in texto for p in [
        "contrasena", "correo", "instagram",
        "facebook", "netflix", "tiktok", "spotify"
    ]):
        return texto

    if tema == "titulacion":
        continuacion = (
            corto in ["licenciatura", "posgrado", "maestria"]
            or re.match(
                r"^(y |el tramite|los documentos|las fotos|cuanto)",
                corto
            )
        )

        if continuacion and not any(
            p in texto for p in ["beca", "taller", "carrera"]
        ):
            return "tramite de titulacion para obtener titulo " + texto

    if tema == "seguimiento_beca":
        continuacion = any(p in texto for p in [
            "aprobaron", "resultado", "porcentaje",
            "solicitarla", "requisitos", "me la dieron",
            "beneficiaron", "cuanto dan", "cuanto pagan",
            "otorgaron", "asignaron", "asignada",
            "asignacion", "area", "departamento", "presentarme"
        ])

        otro_tema = any(p in texto for p in [
            "carrera", "modalidad", "ubicacion",
            "kardex", "boleta", "titulacion", "taller"
        ])

        if continuacion and not otro_tema:
            return "seguimiento de beca " + texto

    if tema == "carreras":
        continuacion = bool(re.match(
            r"^(y |la modalidad|el horario|presencial|mixta)",
            corto
        ))

        if (
            continuacion
            and any(p in texto for p in [
                "modalidad", "presencial", "mixta",
                "sabatina", "horario", "tsu"
            ])
            and not any(p in texto for p in [
                "beca", "taller", "futbol", "voleibol",
                "piano", "yoga", "fotografia"
            ])
        ):
            return "informacion de carreras " + texto

    if tema == "talleres":
        continuacion = bool(re.match(
            r"^(y |el horario|los horarios|donde|cuando"
            r"|lunes|martes|miercoles|jueves|viernes)",
            corto
        ))

        otro_tema = (
            any(p in texto for p in [
                "beca", "carrera", "titulacion", "kardex"
            ])
            or re.search(
                r"\b(lcia|ladm|im|ita|ima|tiid|tiidi|idia)\b",
                texto
            )
        )

        if continuacion and not otro_tema:
            return "talleres " + texto

    if tema == "calendario_escolar":
        if re.match(r"^(y |la fecha|el plazo|cuando)", corto):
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


def responder_becas(texto,contexto):
    nuevo={'intencion':'seguimiento_beca'}
    anterior=contexto.get('beca') if contexto.get('intencion')=='seguimiento_beca' else None
    proyecto='proyecto' in texto or anterior=='proyecto'
    area=bool(re.search(r'\b(area|asignacion|asignaron|asignada|asignado|departamento|presentarme|departamento|presentarme)\b',texto))
    if proyecto and area:
        nuevo['beca']='proyecto'
        return ('Para revisar el área de tu beca por proyecto:\n\n1. Entra al Sistema Integral.\n2. Consulta la información de tu beca y el área asignada.\n3. Revisa las indicaciones recibidas por correo.\n\nSi no aparece, consulta a Servicios Estudiantiles. Esta indicación corresponde a septiembre-diciembre de 2026.',nuevo)
    if any(p in texto for p in ['aprobaron','asignaron','resultado','porcentaje','me la dieron','beneficiaron','otorgaron']):
        if anterior:nuevo['beca']=anterior
        return ('Para revisar si te aprobaron la beca:\n\n1. Entra al Sistema Integral.\n2. Abre «Becas» y consulta tu solicitud.\n3. Revisa el estado y, para exenciones, el porcentaje asignado.\n\nTambién revisa tu correo. No tengo acceso a tu resultado personal.',nuevo)
    excelencia=any(p in texto for p in ['excelencia','buen promedio','alto promedio','buenas calificaciones'])
    economia=any(p in texto for p in ['vulnerabilidad','problemas economicos','dificultades economicas','bajos recursos','no tengo dinero'])
    afirma=bool(re.search(r'\b(reprobe|he reprobado|tengo una materia reprobada|tengo materias reprobadas|una asignatura reprobada|asignaturas reprobadas|una asignatura reprobada|asignaturas reprobadas)\b',texto))
    niega=bool(re.search(r'\b(no reprobe|no he reprobado|no tengo (?:ninguna |una )?materia reprobada|no tengo materias reprobadas|no tengo ninguna asignatura reprobada|no tengo asignaturas reprobadas)\b',texto))
    if (excelencia or anterior=='excelencia') and afirma and not niega:
        nuevo['beca']='excelencia'
        return ('Para enero–abril de 2026 no cumplirías el requisito de excelencia de no tener materias reprobadas, aunque tu promedio sea suficiente.\n\nPuedes revisar otras opciones según tu situación. Confirma los requisitos de una convocatoria nueva.',nuevo)
    if excelencia and economia:
        return ('Puedes revisar dos opciones:\n\n• Excelencia: en enero–abril de 2026 pedía promedio mínimo de 9.5 y ninguna materia reprobada.\n• Vulnerabilidad: evaluaba la situación económica y podía requerir entrevista.\n\nEse proceso ya cerró. No garantiza una beca nueva y se establece una beca por cuatrimestre. ¿Cuál quieres conocer?',nuevo)
    seleccionadas=[]
    if excelencia:seleccionadas.append('excelencia')
    if economia:seleccionadas.append('vulnerabilidad')
    if 'proyecto' in texto:seleccionadas.append('proyecto')
    promedio=re.search(r'promedio\s*(?:general\s*)?(?:de\s*|es\s*)?(10(?:[.,]0+)?|[0-9](?:[.,][0-9]+)?)\b',texto)
    introduccion=''
    if promedio and not seleccionadas:
        valor=float(promedio.group(1).replace(',','.'))
        if valor>=9.5:seleccionadas=['excelencia']
        elif valor>=8:
            seleccionadas=['proyecto'];introduccion='Puedes revisar la beca por proyecto si puedes cumplir su dedicación y los demás requisitos. Para ese periodo, excelencia pedía 9.5.\n\n'
        else:introduccion='Para ese periodo, excelencia pedía 9.5 y proyecto 8.0. Si tienes dificultades económicas, puedes revisar vulnerabilidad.\n\n'
    if not seleccionadas and anterior and any(p in texto for p in ['requisito','cuanto','consiste','caracteristica','solicitar']):seleccionadas=[anterior]
    if seleccionadas:
        nuevo['beca']=seleccionadas[0]
        return (introduccion+'\n\n'.join(BECAS[b] for b in dict.fromkeys(seleccionadas))+'\n\nCumplir requisitos no garantiza la asignación. '+PERIODO_BECAS,nuevo)
    return (introduccion+'Puedes consultar excelencia académica, vulnerabilidad o beca por proyecto. ¿Cuál te interesa?',nuevo)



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
    config = conocimiento['configuracion']
    eventos = conocimiento['eventos']

    texto = corregir_consulta(normalizar(pregunta))
    fuera = consulta_fuera_de_servicio(texto)
    if fuera:
        return {
            "content": fuera, "enlaces": [], "fuente": None,
            "fallback": True, "contexto": {}, "intencion": "fuera_de_tema",
            "confianza": None, "margen": None, "alcance": None,
        }

    # Dar prioridad a un servicio explícito evita que el contexto lo sustituya.
    ruta_prioritaria = None
    problema_acceso = bool(re.search(
        r"no (?:me )?(?:abre|funciona|puedo entrar|deja entrar)|"
        r"olvide|perdi|recuper|contrasena|bloquead", texto))
    problema_correo = bool(re.search(
        r"(?:mi |el |al )correo(?: institucional| de la upq)? (?:no|esta bloquead)|"
        r"(?:no puedo entrar|no abre|no funciona|recuperar|recupero) (?:a |al |mi |el )*correo|"
        r"(?:clave|contrasena|acceso|cuenta) (?:de |del |para )+(?:mi |el )?correo|"
        r"correo institucional.*(?:contrasena|acceso|no abre|no funciona)", texto))
    if problema_correo and problema_acceso:
        if re.search(r"gmail|hotmail|yahoo|outlook personal", texto):
            return {
                "content": "¿El problema es con tu correo institucional de la UPQ o con una cuenta personal?",
                "enlaces": [], "fuente": None, "fallback": True,
                "contexto": {}, "intencion": "aclaracion",
                "confianza": None, "margen": None, "alcance": None,
            }
        ruta_prioritaria = "recuperar_contrasena"
    elif ("contrasena" in texto and problema_acceso
          and any(p in texto for p in ["sistema integral", "portal", "sistema", "upq"])):
        ruta_prioritaria = "recuperar_contrasena"

    talleres = conocimiento.get("talleres", {})
    taller_explicito = any(
        re.search(r"\b" + re.escape(normalizar(alias)) + r"\b", texto)
        for taller in talleres.values() for alias in taller.get("alias", [])
    )
    if (taller_explicito
            and re.search(r"cancha|horario|jueves|martes|lunes|miercoles|viernes|donde|cuando", texto)
            and not any(p in texto for p in ["beca", "contrasena", "titulacion", "carrera"])):
        ruta_prioritaria = "talleres"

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

    pago_ambiguo = bool(re.search(r"\bpague\b", texto)) and "aparece" in texto and not any(p in texto for p in ["reinscripcion", "transporte", "titulacion", "constancia", "certificado", "recursamiento"])

    metadatos = {
        "intencion": categoria,
        "confianza": confianza,
        "margen": margen,
        "alcance": alcance
    }

    if ruta_prioritaria:
        categoria = ruta_prioritaria
        metadatos["intencion"] = categoria
        metadatos["ruta"] = "servicio_explicito"

    if not ruta_prioritaria and (
        not texto
        or pago_ambiguo
        or vector.nnz == 0
        or categoria == "fuera_de_tema"
        or confianza < config["umbral"]
        or margen < config["margen"]
        or alcance < config.get("limite_alcance", 0)
    ):
        return {
            "content": (
                ("¿Qué pagaste: reinscripción, transporte u otro trámite?" if "pague" in texto and "aparece" in texto else "No estoy segura de qué información necesitas. ¿Puedes decirme el trámite o tema de la UPQ que quieres consultar?")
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
        if problema_correo:
            respuesta = (
                "Si te refieres a tu correo de la UPQ, para recuperar el acceso "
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
        if any(int(a) > 2026 for a in re.findall(r"\b20\d{2}\b", texto)):
            return {"content": "No, las fechas de octubre de 2026 no sirven para iniciar un trámite en otro año. Necesitas la convocatoria del periodo en que deseas titularte; todavía no tengo esa convocatoria.", "enlaces": enlaces, "fuente": fuente, "fallback": False, "contexto": {"intencion": "titulacion"}, **metadatos}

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

    elif categoria == "talleres":
        respuesta, nuevo = responder_talleres(texto, contexto, conocimiento)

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

    nuevo['consulta_ancla'] = contexto.get('consulta_ancla', texto) if contexto.get('intencion') == categoria else texto


    # RESPUESTAS_ESPECIFICAS_V2
    if categoria == "carreras" and nuevo.get("carrera"):
        ficha = next(
            carrera
            for carrera in conocimiento["carreras"]
            if carrera["id"] == nuevo["carrera"]
        )

        if "modalidad" in texto:
            respuesta = (
                ficha["nombre"]
                + " ofrece "
                + " y ".join(ficha["modalidades"])
                + " para el ingreso de septiembre de 2026."
            )

            if "Mixta" in ficha["modalidades"]:
                respuesta += (
                    "\n\nLa mixta contempla clases "
                    "presenciales los sábados y actividades "
                    "en plataforma durante la semana."
                )

    if (
        categoria == "titulacion"
        and nuevo.get("nivel_titulacion")
        and any(p in texto for p in ["foto", "fotografia"])
    ):
        nivel = nuevo["nivel_titulacion"]

        if nivel == "licenciatura":
            respuesta = (
                "Para licenciatura, en octubre de 2026 "
                "se solicitaron:\n\n"
                "• Seis fotografías tamaño infantil.\n"
                "• Cuatro tamaño título ovalada de 6 × 9 cm.\n"
                "• Blanco y negro y papel mate autoadherible.\n\n"
                "Revisa también las especificaciones "
                "de presentación antes de tomarlas."
            )
        else:
            respuesta = (
                "Para posgrado, en octubre de 2026 "
                "se solicitaron:\n\n"
                "• Dos fotografías tamaño infantil.\n"
                "• Cuatro tamaño título ovalada de 6 × 9 cm.\n"
                "• Blanco y negro y papel mate autoadherible.\n\n"
                "Revisa también las especificaciones "
                "de presentación antes de tomarlas."
            )

    if (
        categoria == "talleres"
        and nuevo.get("taller")
        and any(p in texto for p in ["donde", "cancha", "lugar"])
        and not any(p in texto for p in ["horario", "cuando"])
    ):
        nombre = nuevo["taller"]
        sesiones = conocimiento["talleres"][nombre]["sesiones"]

        dias = [
            dia for dia in [
                "lunes", "martes", "miercoles", "jueves", "viernes"
            ]
            if re.search(r"\b" + dia + r"\b", texto)
        ]

        lugares = list(dict.fromkeys(
            sesion["lugar"]
            for sesion in sesiones
            if not dias or normalizar(sesion["dia"]) in dias
        ))

        if lugares:
            respuesta = (
                nombre + " se imparte en:\n\n"
                + "\n".join("• " + lugar for lugar in lugares)
                + "\n\nPeriodo: septiembre-diciembre de 2026."
            )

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

def responder_talleres(texto,contexto,conocimiento):
    catalogo=conocimiento['talleres'];nuevo={'intencion':'talleres'}
    elegidos=[n for n,d in catalogo.items() if any(re.search(r'\b'+re.escape(normalizar(a))+r'\b',texto) for a in d['alias'])]
    if not elegidos and contexto.get('intencion')=='talleres' and contexto.get('taller') in catalogo and any(p in texto for p in ['horario','cuando','donde','lugar','lunes','martes','miercoles','jueves','viernes','inscrib']):elegidos=[contexto['taller']]
    if len(elegidos)>1:return ('Puedo mostrarte '+', '.join(elegidos)+'. ¿Cuál quieres consultar primero?',nuevo)
    if elegidos:
        nombre=elegidos[0];nuevo['taller']=nombre
        if any(p in texto for p in ['inscrib','costo','precio','cupo']):return (f'Tengo los horarios de {nombre}, pero el PDF no incluye inscripción, costos ni cupos. Confirma esos datos con el área de talleres. ¿Quieres consultar sus horarios?',nuevo)
        dias=[d for d in ['lunes','martes','miercoles','jueves','viernes'] if re.search(r'\b'+d+r'\b',texto)]
        sesiones=[s for s in catalogo[nombre]['sesiones'] if not dias or normalizar(s['dia']) in dias]
        if not sesiones:return (f'No aparece horario de {nombre} para ese día en septiembre-diciembre de 2026. ¿Quieres consultar otro día?',nuevo)
        grupos={}
        for s in sesiones:grupos.setdefault((s['dia'],s['lugar']),[]).append(s['inicio']+'–'+s['fin'])
        lineas=[f'{nombre} · Septiembre-diciembre de 2026']+[f'• {dia}: '+', '.join(horas)+f'. {lugar}.' for (dia,lugar),horas in grupos.items()]
        return ('\n\n'.join(lineas),nuevo)
    if 'deport' in texto:nombres=[n for n,d in catalogo.items() if d['tipo']=='Deportivo']
    elif 'cultural' in texto:nombres=[n for n,d in catalogo.items() if d['tipo']=='Cultural']
    else:return ('Talleres de septiembre-diciembre de 2026:\n\n• Deportivos: ajedrez, basquetbol, futbol, voleibol, tochito y taekwondo.\n• Culturales: fotografía, dibujo, coro, piano, producción musical, batería, folclore, baile de salón, yoga y jazz.\n\n¿Cuál te interesa? Te digo horarios y lugar.',nuevo)
    return ('Opciones de septiembre-diciembre de 2026: '+', '.join(nombres)+'.\n\n¿Cuál quieres consultar?',nuevo)
