"""Sincroniza las respuestas desde conocimiento.json sin borrar preguntas."""
from pathlib import Path
import csv,json
BASE=Path(__file__).resolve().parent
respuestas=json.loads((BASE/'conocimiento.json').read_text(encoding='utf-8'))['respuestas']
with (BASE/'datos_upq.csv').open(encoding='utf-8-sig',newline='') as f:filas=list(csv.DictReader(f))
for fila in filas:
    if fila['intencion'] not in respuestas:raise ValueError('Falta respuesta para '+fila['intencion'])
    fila['respuesta_oficial']=respuestas[fila['intencion']]
with (BASE/'datos_upq.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['texto','intencion','respuesta_oficial']);w.writeheader();w.writerows(filas)
print('Respuestas sincronizadas. Ejecuta el entrenamiento y reinicia Streamlit.')
