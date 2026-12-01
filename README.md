# Asistente universitario UPQ

Chat de información de la Universidad Politécnica de Querétaro desarrollado con Python, aprendizaje supervisado, TF-IDF y Streamlit. Clasifica preguntas y recupera respuestas de información institucional almacenada localmente.

## Integrantes

- Ana Sofía López Vázquez.
- Selene Guadalupe Lira Pérez.
- Pilar Basaldua Hernández.

## Objetivo y alcance

Orientar sobre carreras, modalidades, ubicación, acceso al Sistema Integral, recuperación de contraseña, calendario escolar, cuotas, kardex, documentos escolares, becas, titulación, talleres y otros servicios documentados de la UPQ.

El entrenamiento y la clasificación se ejecutan localmente. No se utilizan APIs comerciales de IA ni plataformas externas de chatbot. Los enlaces a páginas institucionales se abren únicamente cuando el usuario los selecciona.

## Archivos del proyecto

| Archivo o carpeta | Función |
| --- | --- |
| `app.py` | Interfaz Streamlit, mensajes, historial de conversaciones y descargas de documentos. |
| `motor_chat.py` | Preprocesamiento, clasificación, contexto, controles de alcance y preparación de respuestas. |
| `entrenamiento.ipynb` | Carga de datos, limpieza, TF-IDF, entrenamiento, evaluación y selección del modelo. |
| `datos_upq.csv` | Corpus con las columnas `texto`, `intencion` y `respuesta_oficial`. |
| `conocimiento.json` | Respuestas, fuentes, enlaces, carreras, becas, titulación, talleres, eventos y configuración. |
| `modelo.pkl` | Paquete con clasificador seleccionado, vectorizador, detector de alcance y metadatos. |
| `requirements.txt` | Dependencias y versiones del entorno. |
| `documentos/` | Documentos institucionales utilizados como respaldo de la información. |

Al usar el chat se genera `historial_chat.sqlite3`, que conserva los mensajes y su contexto en la computadora donde se ejecuta. Es un archivo de uso local, no un entregable del modelo ni un historial compartido entre equipos.

## Instalación en Windows

Requisitos: Python 3.11 o 3.12, acceso al repositorio y las dependencias de `requirements.txt`.

1. Clonar o descargar el repositorio y abrir la carpeta del proyecto en VS Code.
2. Abrir una terminal en esa carpeta y crear el entorno virtual:

   ```powershell
   py -3.11 -m venv .venv
   ```

3. Instalar las dependencias:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Si VS Code solicita un kernel para el notebook, seleccionar el intérprete de `.venv`. Si ya existe un entorno virtual del proyecto, utilizarlo y comprobar que sus versiones coincidan con las del modelo.

## Entrenamiento y evaluación

1. Abrir `entrenamiento.ipynb` desde la carpeta del proyecto.
2. Seleccionar el kernel de `.venv`.
3. Reiniciar el kernel y ejecutar todas las celdas en orden.
4. Revisar las métricas, las matrices de confusión y los errores de clasificación.
5. Guardar el notebook con sus resultados visibles.

El notebook lee `datos_upq.csv` y `conocimiento.json`. Actualiza la configuración de umbrales en el JSON y genera `modelo.pkl`. El vectorizador está integrado en ese paquete; no es necesario un archivo `vectorizador.pkl` independiente.

Si el modelo incluido es compatible con el entorno y los datos, puede utilizarse directamente. Si la aplicación indica que cambió la versión de scikit-learn, el corpus, el conocimiento o la normalización, ejecutar nuevamente el entrenamiento completo y reiniciar el chat.

## Ejecutar la interfaz

Desde la carpeta del proyecto:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abrir la dirección local que muestre la terminal, normalmente `http://localhost:8501`. Para detener la aplicación, presionar `Ctrl + C` en la terminal.

La interfaz permite iniciar y retomar conversaciones, borrar la conversación abierta, consultar preguntas sugeridas y descargar los documentos disponibles. Enter envía la pregunta y Shift + Enter permite escribir otra línea.

## Procedimiento de aprendizaje supervisado

1. **Corpus:** preguntas etiquetadas por intención y asociadas con respuestas oficiales. La versión documentada contiene 712 registros y 19 categorías, incluida una categoría auxiliar de consultas ajenas; cada categoría tiene al menos 20 variantes.
2. **Limpieza:** conversión a minúsculas, tratamiento de acentos y normalización de espacios. Las variantes adicionales de escritura del motor se procesan durante la consulta.
3. **Separación:** 20 % de los datos se reserva para prueba. Del 80 % restante, 20 % se utiliza para validación. Se agrupan duplicados equivalentes antes de dividir para evitar que aparezcan en conjuntos distintos.
4. **TF-IDF:** combinación de características de palabras y secuencias de caracteres. El vectorizador se ajusta únicamente con entrenamiento.
5. **Comparación:** Regresión Logística y Naive Bayes Multinomial reciben las mismas características y particiones. La comparación principal se realiza sobre consultas universitarias.
6. **Selección:** se utiliza F1 macro de validación para elegir el clasificador. Después se informa su desempeño en prueba.
7. **Fallback:** un detector binario supervisado de alcance complementa los umbrales de confianza y margen entre las dos primeras categorías. Estos valores se calibran con validación.

El motor también aplica controles explícitos de servicio y reglas para interpretar seguimientos y preparar respuestas. Por ejemplo, distingue algunos trámites bancarios o vehiculares de los universitarios. Estas reglas complementan la clasificación; sus resultados no deben presentarse como nuevas métricas del modelo entrenado.

## Resultados e interpretación

Resultados de referencia de la ejecución documentada del notebook:

| Modelo | Accuracy en prueba | F1 macro en prueba |
| --- | ---: | ---: |
| Regresión Logística | 0.8855 | 0.8513 |
| Naive Bayes Multinomial | 0.8244 | 0.7603 |

Regresión Logística obtuvo mejores resultados en esta evaluación: su F1 macro supera al de Naive Bayes en 0.0910. F1 macro asigna el mismo peso a cada categoría, lo que ayuda a comparar el desempeño cuando unas intenciones tienen más preguntas que otras. La elección del modelo se realiza con validación, no con el conjunto reservado de prueba.

Las matrices de confusión permiten identificar qué categorías se confunden entre sí. Los errores observados en consultas manuales incluyen pérdida del contexto de una carrera, seguimientos de fotografías de titulación y preguntas ajenas que comparten palabras con trámites universitarios. Estas limitaciones se deben revisar además del accuracy global.

Con la política de rechazo de la ejecución de referencia:

- Cobertura de consultas universitarias de prueba: 0.8168.
- Exactitud entre consultas universitarias aceptadas: 0.9626.
- Rechazo de ejemplos ajenos de prueba: 0.9167.

La exactitud de las respuestas aceptadas no equivale al accuracy sobre todas las preguntas: la política rechaza una parte de las consultas. Las muestras son pequeñas y no garantizan que se detecte cualquier tema ajeno.

**Si se modifican los datos o se vuelve a entrenar y cambian los resultados, actualizar esta tabla con la salida del notebook final.** Las correcciones posteriores del motor no modifican por sí solas las métricas del clasificador.

## Pruebas funcionales

Comprobar tanto preguntas independientes como secuencias completas:

| Prueba | Comportamiento esperado |
| --- | --- |
| «¿Dónde está la UPQ?» | Mostrar la ubicación y el enlace disponible. |
| «¿Dónde veo si aprobaron mi beca?» | Indicar cómo consultar el estado de la solicitud. |
| «Tengo 9.8, pero reprobé una materia» | Considerar el requisito de no tener reprobadas del periodo documentado. |
| «Me interesa TIID» → «¿Qué modalidad tiene?» | Conservar la carrera seleccionada. |
| «Quiero información de titulación» → «Licenciatura» → «¿Qué fotografías necesito?» | Conservar el trámite y el nivel elegidos. |
| «voley el juebes en q cancha» | Reconocer las variantes y consultar el lugar documentado. |
| «¿Qué becas hay para montar caballos?» | Evitar responder como si fuera una beca universitaria documentada. |
| «Nueva conversación» | Iniciar sin el contexto del chat anterior. |
| Abrir y borrar conversaciones | Recuperar los mensajes y eliminar la conversación seleccionada del historial. |

Estas pruebas son verificaciones funcionales, no una evaluación independiente del modelo. Algunas preguntas pueden estar representadas en el entrenamiento. No todos los seguimientos están resueltos de forma general.

## Límites de la información

- Las becas EA2026 corresponden a enero–abril de 2026 y sus solicitudes se realizaron en 2025.
- La indicación sobre asignación de área de beca por proyecto corresponde a resultados SD2026.
- Las convocatorias de titulación disponibles corresponden al 12–30 de octubre de 2026.
- Las carreras y modalidades se documentaron para el ingreso de septiembre de 2026.
- Los 16 talleres y sus 50 sesiones corresponden a septiembre–diciembre de 2026; no confirman cupos, costos o inscripciones actuales.
- El asistente no consulta resultados personales, calificaciones, pagos ni contraseñas. No debe solicitar contraseñas al usuario.
- Las fechas y requisitos históricos no confirman nuevas convocatorias. No se inventan fechas de exámenes, vacaciones ni recordatorios.
- El contexto conserva selecciones de una conversación; no equivale a memoria general ni a comprensión ilimitada del lenguaje.

## Trabajo colaborativo y entrega

Cada integrante utiliza su propio entorno virtual. Antes de trabajar, actualizar la rama principal desde GitHub y llevar esos cambios a la rama de trabajo. Integrar los cambios mediante pull requests y comprobar la ejecución después de combinarlos.

Excluir del repositorio el entorno virtual, cachés y conversaciones personales. Incluir en `.gitignore`:

```gitignore
.venv/
__pycache__/
.ipynb_checkpoints/
historial_chat.sqlite3
historial_chat.sqlite3-*
```

Antes de entregar, guardar el notebook con las métricas y matrices visibles, subir los archivos finales a la rama principal y verificar que el profesor tenga permiso de lectura si el repositorio es privado. Una integrante entrega en Classroom la liga del repositorio, con los nombres del equipo. La dirección de localhost solo funciona en el equipo donde se ejecuta la aplicación y no sustituye la liga del repositorio.
