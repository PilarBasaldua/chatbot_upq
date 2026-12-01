# Actualización del asistente UPQ

Esta actualización conserva el encabezado y las burbujas del app.py recibido. Cambia el contenido de las respuestas y la clasificación, no rediseña la cabecera.

## Aplicar en tu computadora

1. En GitHub Desktop guarda cualquier trabajo pendiente en su rama. Actualiza main y lleva esos cambios a tu rama antes de editar. Coordina con tus amigas para que ninguna reentrene o edite estos archivos al mismo tiempo.
2. Descomprime el paquete en una carpeta temporal. Copia el contenido de `actualizacion_upq` dentro de la carpeta donde ya están `app.py` y tu entorno `.venv`. Reemplaza los archivos del mismo nombre. No crees otra carpeta del proyecto dentro de la anterior. Conserva `.git`, `.venv`, tu README y requirements.txt.
3. Detén Streamlit con Ctrl+C. Abre la terminal en la carpeta del proyecto.
4. Ejecuta el entrenamiento desde tu entorno:

```powershell
.\.venv\Scripts\python.exe entrenar.py
```

También puedes abrir `entrenamiento.ipynb`, seleccionar el kernel `.venv` y usar Ejecutar todo. Ambos contienen el mismo ciclo. No hace falta ejecutar los dos. Para conservar las gráficas y salidas dentro del notebook de entrega, ejecútalo y guárdalo.

5. Inicia la aplicación:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

6. Abre una nueva conversación para empezar sin mensajes anteriores. Prueba los ejemplos de abajo.

Las bibliotecas usadas son las mismas del proyecto: pandas, numpy, scikit-learn, matplotlib, joblib y Streamlit. En Windows se utiliza tzdata para las fechas locales (normalmente ya instalada con pandas). No sustituyas requirements.txt por las versiones de otra computadora. Si falta una biblioteca, instala el requirements.txt del equipo en tu propio entorno.

## Qué cambió

- Se conservaron las preguntas originales. El CSV tiene 402 preguntas: 15 intenciones de conversación y consultas universitarias, y una etiqueta auxiliar `fuera_de_tema` para 40 ejemplos negativos. Cada intención tiene al menos 20 preguntas. El clasificador principal usa las 15 intenciones; el detector binario de alcance usa los ejemplos negativos para aprender a rechazar consultas ajenas.
- Respuestas amables, procedimientos numerados y fuentes. Se muestra la información disponible antes del enlace. No se consultan cuentas personales.
- Saludos y agradecimientos, abreviación `ubi` y algunas erratas de contraseña. Las variantes se normalizan; las intenciones las predice un modelo supervisado.
- Enlaces web pulsables separados del texto escapado de las burbujas; documentos oficiales descargables como respaldo. El mapa es una búsqueda de ubicación, no una ruta calculada por el chat.
- Se distingue contraseña del correo, recuperación del SII y cambio de contraseña temporal/vencida. Los correos provienen del PDF de preguntas frecuentes; no se solicitan contraseñas en el chat.
- Oferta de siete carreras, modalidades y TSU de una misma convocatoria de admisión. Se conserva el contexto breve para continuar con «la de datos» y «¿y la modalidad?».
- Fechas de convocatorias en eventos.json, con inicio, fin, fuente y periodo. Se calcula si un evento ya pasó según la fecha de Ciudad de México. No se inventan vacaciones o exámenes ni se programan recordatorios.
- El notebook lee datos_upq.csv directamente. No lo reemplaza a partir de un Excel anterior. Se corrigió el bloque de análisis que estaba escrito en una celda de código.
- Comparación con particiones iguales de ambos algoritmos. La elección y calibración usan validación separada, no el conjunto de prueba. Se guardan matrices, errores y trazabilidad de entrenamiento.
- Se comprueban hashes y versiones para evitar mezclar modelos, vectorizador, configuración y contenidos de entrenamientos diferentes.

## Archivos que deben mantenerse juntos

- app.py: interfaz, carga y visualización, sin entrenamiento.
- motor_chat.py: normalización, clasificación, contexto breve, fechas y enlaces seguros.
- datos_upq.csv: preguntas, etiquetas y respuestas del corpus.
- conocimiento.json: respuestas, fuentes, enlaces y fichas básicas de carreras.
- eventos.json: fechas de las convocatorias.
- entrenamiento.ipynb y entrenar.py: mismo ciclo de entrenamiento y evaluación.
- documentos/: PDFs que respaldan las respuestas.

El entrenamiento en tu computadora genera o reemplaza juntos:
modelo.pkl, vectorizador.pkl, respuestas.pkl, alcance.pkl, config_chat.json y entrenamiento_manifest.json, además de métricas, matrices y pruebas. Súbelos juntos en el mismo commit después de probarlos. No se distribuyen modelos binarios de esta computadora, para evitar incompatibilidades con la versión de scikit-learn de su entorno.

La carpeta resultados_referencia contiene los resultados de comprobación aquí obtenidos con Python y scikit-learn 1.8.0. No copies esos archivos sobre los resultados de tu propio entrenamiento. Ejecutar localmente genera la evidencia que deben entregar.

## Cómo actualizar la información después

1. Revisa una fuente oficial y su periodo.
2. Edita la respuesta y la fuente en conocimiento.json.
3. Ejecuta `sincronizar_respuestas.py` para actualizar esa respuesta en todas las filas del CSV, conservando las preguntas.
4. Añade preguntas nuevas al CSV cuando haga falta. No cambies las preguntas de prueba para inflar una métrica.
5. Para fechas, edita eventos.json con fechas ISO (AAAA-MM-DD) y documento de respaldo.
6. Ejecuta el entrenamiento completo y reinicia Streamlit.

El Excel anterior no incluye las categorías nuevas. No lo exportes encima de este CSV ampliado. Si siguen usando Excel, importen primero este CSV actualizado y conserven las tres columnas.

## Preguntas para probar

- Hola, buen día.
- Ubi porfa.
- Perdí mi cont5rasela del sistema.
- No puedo acceder a mi correo institucional.
- Quiero actualizar mi contraseña vencida.
- ¿Cuál es la página oficial de la UPQ?
- ¿Qué carreras hay? → La de datos → ¿Y la modalidad?
- ¿Qué fechas documentadas hay en el calendario escolar?
- ¿Cuándo son las vacaciones de 2027?
- ¿Cuánto cuesta una pizza cerca de la UPQ?
- ¿Cómo recupero mi contraseña de Instagram?

No basta con estos ejemplos: revisen también pruebas_funcionales.csv, errores_prueba.csv y los rechazos de consultas válidas. El detector de alcance y los umbrales no aseguran rechazo de todos los temas externos.

## Resultados y límites de la comprobación

En la ejecución de referencia, Regresión Logística fue seleccionada por validación. En 73 consultas universitarias de prueba obtuvo accuracy 0.8219 y F1 macro 0.8032. Naive Bayes obtuvo accuracy 0.8082 y F1 macro 0.7826. Cambiaron el corpus, las clases, la representación y las particiones respecto al proyecto anterior: no comparar estas cifras como si fuera la misma evaluación.

Con la política de rechazo seleccionada, la cobertura de consultas universitarias de prueba fue 0.8904 y la exactitud entre las aceptadas 0.8462; se rechazó 50 % de los ocho ejemplos negativos reservados en prueba. Ese conjunto es pequeño y aún hay falsos positivos. Se conservaron los errores en la evidencia: no se afirma que el bot esté terminado o que las probabilidades sean garantías.

Las pruebas nuevas de saludo, ubi, errata de contraseña, enlaces, contraseña de correo, cambio temporal y seguimiento de carreras funcionaron. Los ejemplos ajenos de pizza junto a UPQ, hamburguesa e Instagram fueron rechazados por la política completa. Algunas formulaciones nuevas de fechas aún se clasifican mal o se rechazan. La pregunta sobre vacaciones puede activar fallback en vez de explicar que faltan datos; se necesita más validación y corpus.

No se comprobó visualmente Streamlit en un navegador aquí: se revisaron sintaxis, ejecución inicial con un doble de la interfaz y funciones locales. Comprueben el chat real después de instalar la actualización.

## Alcance de las fuentes

Las fechas son de septiembre-diciembre 2026 y titulación de octubre de 2026. El PDF de admisión ya cerró. Las modalidades se extraen de esa convocatoria, sin mezclarlas con la de reinscripción, que presenta otro listado. No se inventan planes de estudio, perfiles de egreso, fechas generales de vacaciones o convocatorias futuras.

Se leyeron también documentos de credencial y convocatorias docentes. No se agregaron como nuevas intenciones en esta versión. Tampoco se incluyeron listados personales de resultados de becas: se resume sólo la instrucción general para consultar el resultado individual.

## Commit sugerido

Actualiza respuestas documentadas y entrenamiento del asistente UPQ

Antes del pull request revisen todos los archivos del cambio. Mantengan .venv fuera de Git y pidan a las demás actualizar main y sus ramas después de integrar este avance.
