# Asistente universitario UPQ

Proyecto académico de recuperación y clasificación de preguntas con aprendizaje supervisado local, TF-IDF y Streamlit. No utiliza APIs comerciales de IA ni servicios externos para clasificar. Los enlaces sólo se abren si el usuario los selecciona.

Integrantes: Pilar Basaldua Hernández. Completar aquí los nombres de las otras integrantes antes de entregar.

## Versión ordenada

El diseño, las respuestas existentes y los documentos del proyecto recibido se conservan. Se agregaron los talleres solicitados y las correcciones de resultados de becas, materia reprobada, cuenta de correo y fechas de titulación. No se modificaron los programas ni los horarios de carrera.

La carpeta principal tiene sólo lo necesario:

| Archivo | Contenido |
| --- | --- |
| app.py | Interfaz del chat con el diseño original y enlaces seguros |
| motor_chat.py | Limpieza, clasificación, contexto y preparación de respuestas |
| entrenamiento.ipynb | Único proceso de entrenamiento, evaluación, tablas y gráficas |
| datos_upq.csv | Corpus de preguntas, intención y respuesta oficial |
| conocimiento.json | Respuestas, fuentes, carreras, becas, titulación, talleres, eventos y configuración |
| modelo.pkl | Clasificador, vectorizador, detector de alcance y trazabilidad juntos |
| requirements.txt | Versiones utilizadas para comprobar esta entrega |
| documentos/ | PDFs de respaldo, incluido UPQ_TCC_SD2026.pdf |

Los antiguos config_chat.json y eventos.json se integraron en conocimiento.json. Los cuatro .pkl y entrenamiento_manifest.json se sustituyeron por un único modelo.pkl. Las matrices PNG/CSV y tablas auxiliares se muestran dentro del notebook. No se necesitan entrenar.py, actualizar_contenido.py ni sincronizar_respuestas.py: sus tareas están integradas en el flujo del notebook.

Los resultados anteriores, salidas del notebook recibido y textos de auxiliares retirados se conservaron en el historial de metadatos del notebook. No se ejecutan ni afectan al entrenamiento. El ZIP original sigue siendo su respaldo; no se incluyeron su .venv ni el historial .git en esta copia de entrega.

## Instalación en Windows

Se recomienda Python 3.11 o 3.12. Abrir esta carpeta en VS Code. Para una instalación nueva:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

El ZIP incluye un modelo entrenado con las versiones de requirements.txt. Si usan el entorno anterior y su scikit-learn es diferente, no mezclen los .pkl anteriores: ejecuten este notebook en ese entorno y reinicien Streamlit. La aplicación comprobará la compatibilidad e indicará si hace falta entrenar.

Para conservar el repositorio y entorno actuales, hagan un commit de respaldo, detengan Streamlit y conserven .git y .venv. Sustituyan los archivos del proyecto por los de esta carpeta, retirando los auxiliares de la estructura anterior. No copien los auxiliares antiguos encima de esta versión. Cada amiga debe actualizar su rama después de integrar este cambio y usar su propio entorno virtual.

## Entrenar y reproducir las métricas

1. Abrir entrenamiento.ipynb desde esta carpeta.
2. Seleccionar el kernel de su entorno .venv.
3. Reiniciar el kernel y ejecutar todas las celdas en orden.
4. Revisar validación, comparación, matrices, errores y pruebas; guardar el notebook con sus salidas.
5. Reiniciar Streamlit con el comando anterior.

El notebook carga el CSV directamente. No contiene celdas de actualización al final que alteren los datos después del guardado. No vuelve a exportar un Excel anterior ni crea resultados sueltos. Actualiza conocimiento.json con los umbrales calibrados y guarda el archivo único modelo.pkl.

Para cambiar respuestas, editen conocimiento.json y la respuesta de esa intención en el CSV de manera consistente. Añadan variantes al CSV si es necesario. Los eventos se editan dentro de conocimiento.json en la sección eventos, con fechas ISO AAAA-MM-DD. Ejecuten de nuevo el notebook completo después de cambiar los datos. Las fechas de talleres están en la sección talleres.

## Funcionamiento

- Dos clasificadores supervisados se comparan con las mismas particiones y TF-IDF: Regresión Logística y Naive Bayes Multinomial.
- La selección utiliza F1 macro de validación. El conjunto de prueba se reserva para la evaluación final.
- Un clasificador binario supervisado adicional aprende el alcance con ejemplos de consultas ajenas. Se calibran confianza, margen y alcance en validación.
- El motor selecciona la intención mediante el modelo y luego prepara la respuesta con los datos estructurados. Las reglas de becas, fecha y taller dan detalle dentro de la intención; no sustituyen el clasificador principal.
- El contexto conserva el tema y la selección de carrera, beca, nivel de titulación o taller dentro de la sesión. No es memoria conversacional general.
- Se guarda la huella del CSV, conocimiento y normalización para evitar mezclar versiones. No hay que eliminar esta comprobación: si indica diferencias, ejecutar el notebook completo.
- Las fuentes permanecen en conocimiento.json, pero no se imprimen debajo de cada burbuja. Se conservan los enlaces y descargas pertinentes.

## Talleres y correcciones incorporadas

Se incluyeron 16 talleres y sus 50 sesiones de septiembre-diciembre de 2026. Primero se muestran opciones; al elegir uno se responde sólo con sus días, horarios y lugar. Si se pregunta por un día específico se filtran sus sesiones. El PDF no confirma cupos, inscripción o costos: no se inventan.

Preguntas comprobadas en ejecución real de Streamlit con AppTest:

- Hola, ¿dónde puedo ver si ya me asignaron la beca?
- Asigaron beca.
- Ya solicité una beca por proyecto. ¿Dónde veo qué área me asignaron?
- Tengo promedio de 9.7, pero reprobé una materia. ¿Ya cumplo para excelencia?
- Tengo buenas calificaciones y problemas económicos. ¿Qué opciones puedo revisar?
- Mi contraseña del correo no funciona, pero sí entro al Sistema Integral.
- ¿La boleta y el historial académico muestran lo mismo?
- ¿Puedo usar las fechas de octubre de 2026 para titularme en 2027?
- Perdí mi contraseña de Instagram y soy estudiante de TIID. (Se rechaza.)
- ¿Dónde está la pizzería cerca de la UPQ? (Se rechaza.)
- ¿Qué talleres deportivos tienen? → Me interesa voleibol → ¿Y los jueves?
- Me interesa TIID → ¿Y qué modalidad tiene?

Estas son regresiones de errores conocidos; algunas frases forman parte del entrenamiento. No deben interpretarse como una evaluación independiente de generalización.

## Resultados de esta versión

El CSV contiene 712 filas y 712 preguntas distintas tras la normalización. No se borraron filas del CSV original; los duplicados equivalentes se agrupan sólo para dividir los conjuntos sin fuga entre ellos.

| Modelo | Accuracy en prueba | F1 macro en prueba |
| --- | ---: | ---: |
| Regresión Logística | 0.8855 | 0.8513 |
| Naive Bayes | 0.8244 | 0.7603 |

Con la política de rechazo elegida en validación, la cobertura de consultas universitarias de prueba fue 0.8168, la exactitud entre las aceptadas 0.9626 y el rechazo de ejemplos ajenos 0.9167. Esto implica que todavía se rechazan consultas válidas y pueden existir respuestas equivocadas o temas externos aceptados. Los conjuntos son pequeños; el rechazo no es universal.

El corpus, clases y particiones cambiaron respecto a versiones previas: estas cifras no deben compararse como si fuera el mismo experimento. Los errores y matrices quedan visibles en el notebook.

## Límites de la información

- Becas EA2026: enero-abril de 2026, con solicitudes de 2025. No son solicitudes abiertas actuales.
- Asignación de área de beca por proyecto: indicación del documento de resultados SD2026.
- Titulación: convocatorias del 12 al 30 de octubre de 2026, ya cerradas.
- Carreras y modalidades: convocatoria de ingreso de septiembre de 2026, no confirmación de nueva oferta.
- Talleres: septiembre-diciembre de 2026. Los horarios no garantizan disponibilidad actual.
- No se conocen resultados individuales, calificaciones personales o pagos del usuario. No se solicitan contraseñas.
- No se inventan fechas de exámenes o vacaciones ni se envían recordatorios.
- Las siglas configuradas son alias del chat, no una afirmación de que sean denominaciones oficiales. «LA» no se expande como Administración porque también es un artículo.

## Comprobaciones realizadas

Se ejecutaron todas las celdas en orden con Python y se capturaron las tablas y matrices en el notebook. Se comprobó la aplicación con Streamlit AppTest, incluidos los mensajes, el contexto, los documentos descargables, las huellas y la ausencia de fuentes visibles. Se verificó que el CSS y la cabecera del archivo recibido no cambiaran. No se comprobó una captura visual en un navegador de Windows: prueben la presentación en su computadora antes de integrar el commit.

## Antes de entregar

Completar las integrantes en este README, guardar el notebook con resultados, comprobar la ejecución en las tres computadoras y dar permiso de lectura al profesor si el repositorio sigue privado. La entrega es la liga del repositorio, no únicamente el enlace de localhost. El proyecto debe seguir incluyendo requirements.txt, notebook, CSV, modelo entrenado y app.py.
