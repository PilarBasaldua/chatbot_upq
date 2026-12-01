"""Ejecuta el mismo ciclo documentado en entrenamiento.ipynb."""
from pathlib import Path
import json, hashlib, platform
import pandas as pd
import numpy as np
import sklearn, joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay, f1_score, accuracy_score, precision_recall_fscore_support
from motor_chat import normalizar
BASE = Path.cwd()
assert (BASE / 'datos_upq.csv').exists(), 'Abre el notebook desde la carpeta del proyecto.'
datos = pd.read_csv(BASE / 'datos_upq.csv', keep_default_na=False)
columnas = ['texto','intencion','respuesta_oficial']
assert set(columnas).issubset(datos.columns)
for col in columnas:
    datos[col] = datos[col].astype(str).str.strip()
assert not datos[columnas].eq('').any().any(), 'Hay campos vacíos.'
assert not datos['texto'].map(normalizar).duplicated().any(), 'Hay preguntas repetidas tras normalizar.'
assert datos.groupby('intencion').size().min() >= 20
assert datos.groupby('intencion')['respuesta_oficial'].nunique().max() == 1
base_info = json.loads((BASE / 'conocimiento.json').read_text(encoding='utf-8'))
assert set(datos.intencion) == set(base_info['respuestas'])
assert all(r.respuesta_oficial == base_info['respuestas'][r.intencion] for r in datos.itertuples())
print('Preguntas:', len(datos), 'Categorías:', datos.intencion.nunique())
print(datos.groupby('intencion').size().to_string())

X = datos.texto.map(normalizar)
y = datos.intencion
X_desarrollo, X_test, y_desarrollo, y_test = train_test_split(X, y, test_size=.20, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(X_desarrollo, y_desarrollo, test_size=.20, random_state=42, stratify=y_desarrollo)
vectorizador = FeatureUnion([
    ('palabras', TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True)),
    ('caracteres', TfidfVectorizer(analyzer='char_wb', ngram_range=(3,5), sublinear_tf=True))
], transformer_weights={'palabras': 1.0, 'caracteres': .7})
X_train_tfidf = vectorizador.fit_transform(X_train)
X_val_tfidf = vectorizador.transform(X_val)
X_test_tfidf = vectorizador.transform(X_test)
print('Entrenamiento:',len(X_train), 'Validación:',len(X_val), 'Prueba:',len(X_test))
print('Características TF-IDF:',X_train_tfidf.shape[1])
particion = pd.concat([pd.DataFrame({'texto':X_train,'intencion':y_train,'conjunto':'entrenamiento'}),pd.DataFrame({'texto':X_val,'intencion':y_val,'conjunto':'validacion'}),pd.DataFrame({'texto':X_test,'intencion':y_test,'conjunto':'prueba'})])
particion.to_csv(BASE/'particion_evaluacion.csv', index=False, encoding='utf-8-sig')

modelos = {'Regresión Logística':LogisticRegression(C=4.0,max_iter=2000,random_state=42), 'Naive Bayes':MultinomialNB(alpha=.3)}
validacion=[]
for nombre,modelo in modelos.items():
    dentro_train=y_train.to_numpy()!='fuera_de_tema'
    modelo.fit(X_train_tfidf[dentro_train],y_train[dentro_train])
    validacion.append({'Modelo':nombre,'F1 validacion':f1_score(y_val[y_val!='fuera_de_tema'],modelo.predict(X_val_tfidf[y_val.to_numpy()!='fuera_de_tema']),average='macro',zero_division=0)})
seleccion=pd.DataFrame(validacion).sort_values('F1 validacion',ascending=False,kind='stable')
nombre_elegido=seleccion.iloc[0]['Modelo']
modelo_final=modelos[nombre_elegido]
print(seleccion.to_string(index=False))
print('Modelo seleccionado por validación:',nombre_elegido)
resultados=[]
labels=sorted(c for c in y.unique() if c!='fuera_de_tema')
dentro_test=y_test.to_numpy()!='fuera_de_tema'
X_evaluacion=X_test_tfidf[dentro_test]
y_evaluacion=y_test[dentro_test]
for nombre,modelo in modelos.items():
    pred=modelo.predict(X_evaluacion)
    precision,recall,f1,_=precision_recall_fscore_support(y_evaluacion,pred,average='macro',zero_division=0)
    resultados.append({'Modelo':nombre,'Accuracy':accuracy_score(y_evaluacion,pred),'Precision macro':precision,'Recall macro':recall,'F1 macro':f1})
    print('\n'+nombre+'\n'+classification_report(y_evaluacion,pred,zero_division=0))
    clave='logistica' if nombre=='Regresión Logística' else 'naive_bayes'
    matriz=confusion_matrix(y_evaluacion,pred,labels=labels)
    pd.DataFrame(matriz,index=labels,columns=labels).to_csv(BASE/f'matriz_{clave}.csv',encoding='utf-8-sig')
    fig,ax=plt.subplots(figsize=(12,10))
    ConfusionMatrixDisplay(matriz,display_labels=labels).plot(ax=ax,cmap='YlGn',xticks_rotation=90,colorbar=False)
    ax.set_title(nombre); ax.set_xlabel('Predicción'); ax.set_ylabel('Categoría real')
    fig.tight_layout(); fig.savefig(BASE/f'matriz_{clave}.png',dpi=140,bbox_inches='tight')
    plt.show()
comparacion=pd.DataFrame(resultados)
comparacion.to_csv(BASE/'comparacion_modelos.csv',index=False,encoding='utf-8-sig')
print(comparacion.to_string(index=False))
revision=pd.DataFrame({'pregunta':X_test[dentro_test].to_numpy(),'real':y_evaluacion.to_numpy(),'prediccion':modelo_final.predict(X_evaluacion)})
errores=revision[revision.real!=revision.prediccion]
print('\nErrores del modelo seleccionado:\n'+errores.to_string(index=False))
errores.to_csv(BASE/'errores_prueba.csv',index=False,encoding='utf-8-sig')

modelo_alcance=LogisticRegression(C=2.0,max_iter=2000,class_weight='balanced',random_state=42)
modelo_alcance.fit(X_train_tfidf,(y_train!='fuera_de_tema').astype(int))
alcance_val=modelo_alcance.predict_proba(X_val_tfidf)[:,list(modelo_alcance.classes_).index(1)]
externas_val=[
 '¿Cómo se prepara un pastel de fresa?', '¿Quién ganó la liga de fútbol?',
 '¿Cuánto cuesta una pizza cerca de la UPQ?', '¿Dónde consulto mis multas de tránsito?',
 'Necesito comprar un teléfono nuevo', '¿Cómo cambio la contraseña de Netflix?',
 '¿Cuánto cuesta la gasolina hoy?', '¿Qué tratamiento sirve para el dolor de cabeza?',
 '¿Dónde está el restaurante de sushi?', '¿Cómo invierto mi dinero?',
 '¿Qué becas ofrece la UNAM?', '¿Cuál es el calendario de la primaria de mi hijo?'
]
pv=modelo_final.predict_proba(X_val_tfidf)
alcance_ext=modelo_alcance.predict_proba(vectorizador.transform([normalizar(q) for q in externas_val]))[:,list(modelo_alcance.classes_).index(1)]
pe=modelo_final.predict_proba(vectorizador.transform([normalizar(q) for q in externas_val]))
def medidas(p):
    orden=np.sort(p,axis=1)
    return orden[:,-1],orden[:,-1]-orden[:,-2]
cv,mv=medidas(pv); ce,me=medidas(pe)
pred_val=modelo_final.classes_[pv.argmax(axis=1)]
pred_ext=modelo_final.classes_[pe.argmax(axis=1)]
correctas=pred_val==y_val.to_numpy()
conocidas=y_val.to_numpy()!='fuera_de_tema'
calibracion=[]
for umbral in [.12,.15,.18,.20,.22,.25,.28,.30,.35,.40,.45]:
    for margen in [.02,.03,.04,.06,.08,.10,.12]:
      for limite_alcance in [.40,.50,.60,.70,.80]:
          av=(cv>=umbral)&(mv>=margen)&(pred_val!='fuera_de_tema')&(alcance_val>=limite_alcance); ae=(ce>=umbral)&(me>=margen)&(pred_ext!='fuera_de_tema')&(alcance_ext>=limite_alcance)
          bien=float(np.mean((av&correctas)[conocidas])); mal=float(np.mean((av&~correctas)[conocidas])); rechazo=float(np.mean(~ae))
          calibracion.append({'umbral':umbral,'margen':margen,'limite_alcance':limite_alcance,'aceptacion_correcta':bien,'aceptacion_incorrecta':mal,'rechazo_externo':rechazo,'criterio':.5*bien+.5*rechazo-mal})
tabla=pd.DataFrame(calibracion).sort_values(['criterio','rechazo_externo','aceptacion_correcta'],ascending=False,kind='stable')
elegida=tabla.iloc[0]
config={'umbral':float(elegida.umbral),'margen':float(elegida.margen),'limite_alcance':float(elegida.limite_alcance),'modelo':nombre_elegido,'metodo':'Validación separada y ejemplos externos; no garantiza detección universal.'}
(BASE/'config_chat.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
tabla.to_csv(BASE/'validacion_umbrales.csv',index=False,encoding='utf-8-sig')
print(tabla.head(5).to_string(index=False))
print('Configuración elegida:',config)
# Evaluación de la política en prueba, después de fijar el umbral.
pt=modelo_final.predict_proba(X_test_tfidf); ct,mt=medidas(pt)
aceptadas=(ct>=config['umbral'])&(mt>=config['margen'])&(modelo_final.classes_[pt.argmax(axis=1)]!='fuera_de_tema')&(modelo_alcance.predict_proba(X_test_tfidf)[:,list(modelo_alcance.classes_).index(1)]>=config['limite_alcance'])
aciertos=modelo_final.classes_[pt.argmax(axis=1)]==y_test.to_numpy()
conocidas_test=y_test.to_numpy()!='fuera_de_tema'
print('Cobertura en consultas universitarias de prueba:',round(float(aceptadas[conocidas_test].mean()),4))
print('Rechazo de ejemplos externos de prueba:',round(float((~aceptadas[~conocidas_test]).mean()),4))
print('Exactitud entre respuestas universitarias aceptadas:',round(float(aciertos[aceptadas&conocidas_test].mean()),4) if (aceptadas&conocidas_test).any() else 'Sin respuestas aceptadas')
print('Preguntas válidas rechazadas:',int(((~aceptadas)&(y_test.to_numpy()!='fuera_de_tema')).sum()))

respuestas=base_info['respuestas']
joblib.dump(modelo_final,BASE/'modelo.pkl')
joblib.dump(vectorizador,BASE/'vectorizador.pkl')
joblib.dump(respuestas,BASE/'respuestas.pkl')
joblib.dump(modelo_alcance,BASE/'alcance.pkl')
archivos=['alcance.pkl','modelo.pkl','vectorizador.pkl','respuestas.pkl','datos_upq.csv','conocimiento.json','eventos.json','config_chat.json']
hashes={n:hashlib.sha256((BASE/n).read_bytes()).hexdigest() for n in archivos}
manifiesto={'python':platform.python_version(),'sklearn':sklearn.__version__,'joblib':joblib.__version__,'archivos':hashes,'modelo':nombre_elegido,'nota':'Los resultados dependen del corpus y partición; conservar la evaluación anterior.'}
(BASE/'entrenamiento_manifest.json').write_text(json.dumps(manifiesto,ensure_ascii=False,indent=2),encoding='utf-8')
print('Entrenamiento terminado. Reinicia Streamlit para cargar esta versión.')

from motor_chat import responder
pruebas=[('Hola, buen día','saludo'),('ubi porfa','ubicacion'),('Perdi mi cont5rasela del sistema','recuperar_contrasena'),('No puedo acceder a mi correo institucional','recuperar_contrasena'),('Quiero actualizar mi contraseña vencida','recuperar_contrasena'),('¿Qué programas puedo estudiar en la UPQ?','carreras'),('¿Dónde está el link oficial de la UPQ?','pagina_oficial'),('¿Qué día empieza la reinscripción de 2026?','calendario_escolar'),('¿Cuándo son las vacaciones de 2027?','calendario_escolar'),('¿Dónde compro una hamburguesa junto a la UPQ?','fuera_de_tema'),('¿Quién ganó el mundial?','fuera_de_tema'),('¿Cómo recupero mi contraseña de Instagram?','fuera_de_tema')]
registros=[]
for pregunta,esperada in pruebas:
    r=responder(pregunta,modelo_final,vectorizador,BASE,modelo_alcance=modelo_alcance)
    registros.append({'pregunta':pregunta,'esperada':esperada,'predicha':r['intencion'],'fallback':r['fallback'],'confianza':r['confianza'],'margen':r['margen'],'respuesta':r['content']})
funcionales=pd.DataFrame(registros)
funcionales.to_csv(BASE/'pruebas_funcionales.csv',index=False,encoding='utf-8-sig')
print(funcionales[['pregunta','esperada','predicha','fallback','confianza','margen']].to_string(index=False))
