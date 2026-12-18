# Guion de sustentación — Detección de fitopatógenos poscosecha en mango
**Visión Artificial 2026-2 · Reto 2**
Integrantes: Santiago Ramos · Juan José Baena · Estiven Ospina · Diego Juajibioy · Santiago Giraldo

> Tiempo sugerido: 10–12 min + preguntas. Cada integrante domina su bloque, pero todos deben
> poder responder sobre cualquier parte. Los puntos siguen la rúbrica de sustentación del checklist.

---

## 1. Problema y objetivos  *(≈1.5 min)*
- En Colombia se pierde entre el **20 % y el 40 %** de la fruta en poscosecha; buena parte por
  **enfermedades fúngicas**.
- Hoy la detección es **manual, subjetiva y costosa** en centrales de acopio.
- Proponemos un sistema de **visión computacional no destructivo** para clasificar mango sano vs.
  cuatro enfermedades.
- **Objetivo general:** detección temprana por *transfer learning*. **Específicos:** construir el
  *dataset*, seleccionar/adaptar el modelo, evaluarlo con métricas.
- **Decisión clave:** nos enfocamos en **una sola fruta (mango)** para cerrar el *pipeline*
  completo antes de escalar.

## 2. Justificación de la construcción del dataset  *(≈1.5 min)*
- **5 clases:** sana + alternaria, antracnosis, moho negro (*Aspergillus*), pudrición peduncular
  (*Lasiodiplodia*).
- **Origen mixto (894 imágenes):** base pública de Kaggle (licencia MIT) **+ 156 fotos propias**
  tomadas por el grupo, con fondo removido por la app y **etiquetadas por nosotros** mango a mango.
- Cómo respondemos al **desbalance**: división **estratificada 70/15/15** para que todas las
  clases estén representadas en train, validación y prueba.
- Limitaciones que reconocemos: tamaño reducido, desbalance, fondos e iluminación variados, y que
  las etiquetas de nuestras fotos son nuestra mejor estimación visual, no diagnóstico de laboratorio.

## 3. Dominio de técnicas y modelos  *(≈2.5 min)*
- **Preprocesamiento:** quitado de fondo **GrabCut/OTSU**, recorte 512×512, *resize* a **224×224**,
  normalización `preprocess_input` y **aumentación** (volteo, rotación, zoom, traslación, contraste)
  solo en entrenamiento.
- **Modelo: *transfer learning* con MobileNetV2** (ImageNet) + cabeza `GAP → Dropout(0.3) →
  Dense(5, softmax)`.
- **Por qué MobileNetV2:** ligero y pensado para ***edge*/móvil**, rinde bien con pocos datos.
- **Entrenamiento en dos fases:** (1) base congelada, se entrena la cabeza (12 épocas);
  (2) *fine-tuning* de las últimas 30 capas con *learning rate* bajo (8 épocas). Adam,
  *cross-entropy*, **pesos por clase** (`class_weight`) y *EarlyStopping*.
- Saber explicar: qué es *transfer learning*, por qué se congela y luego se afina la base, qué hacen
  el *dropout* y los *class weights*.

## 4. Interpretación de métricas y resultados  *(≈2.5 min)*
- Evaluamos en el **conjunto de prueba (15 %)**, nunca visto en entrenamiento.
- Reportamos **accuracy, precision, recall, F1 por clase, matriz de confusión y AUC-ROC**.
- **Resultados globales (test, 135 imágenes):** accuracy = **83.0 %**, F1 macro = **0.79**,
  AUC-ROC macro = **0.96**.
- **Por clase:** *sana* casi perfecta (F1 0.95), *pudrición peduncular* F1 0.88, *antracnosis*
  F1 0.79, *moho negro* F1 0.71, y ***alternaria* la más débil** (F1 0.65, recall 0.72).
- **Efecto de sumar nuestras fotos:** con solo el dataset público el F1 macro era ~0.83; al añadir
  las 156 fotos propias bajó a **0.79**. No es un error: refleja el **cambio de dominio** (fondo
  blanco, otra cámara) y que nuestras etiquetas de enfermedad tienen algo de ruido. El test ahora es
  más realista. El AUC macro, en cambio, subió a 0.96.
- Leer la **matriz de confusión:** la mayoría de errores caen en *alternaria* y *antracnosis*, que
  se confunden entre sí por su apariencia similar (ambas son manchas oscuras) y tienen poco soporte.
- Relacionar el menor desempeño de *alternaria* con su **menor soporte** y el desbalance del
  *dataset*.

## 5. Limitaciones y posibles mejoras  *(≈1 min)*
- *Dataset* pequeño y desbalanceado: lo **mitigamos** con aumentación, pesos por clase y
  *fine-tuning*, pero eso no lo elimina (la aumentación no añade información nueva).
- **Cambio de dominio:** nuestras 156 fotos (fondo blanco, otra cámara) bajaron un poco el F1; es
  un hallazgo honesto, no un error. Muestra que un modelo entrenado con un dataset no generaliza
  automáticamente a imágenes tomadas en otras condiciones.
- **Ruido de etiqueta:** diferenciar alternaria y antracnosis a ojo es difícil; parte del error
  viene de ahí.
- Mejoras futuras: **etiquetado experto (o de laboratorio)** de las fotos de campo, más imágenes de
  clases minoritarias, validación en empaque y **despliegue en *edge*/móvil**.

## 6. Preguntas técnicas probables  *(preparación)*
- *¿Por qué transfer learning y no una CNN desde cero?* → pocos datos; ImageNet aporta
  características generales y evita sobreajuste.
- *¿Por qué hacen fine-tuning y cómo evitan sobreajuste?* → afinar las últimas capas sube el
  desempeño; se usa *learning rate* bajo (1e-5), *dropout* y *EarlyStopping*.
- *¿Cómo evitan fuga de datos?* → división estratificada por archivo, prueba aislada, aumentación
  solo en train.
- *¿Cómo manejan el desbalance?* → estratificación 70/15/15 + **pesos por clase**
  (`class_weight='balanced'`).
- *¿Por qué 224×224?* → entrada nativa de MobileNetV2.
- *¿Overfitting?* → *dropout*, aumentación y *EarlyStopping*; se ve en las curvas train/val.

## 7. Reparto sugerido (todos dominan el conjunto)
| Bloque | Responsable sugerido |
|---|---|
| Problema y objetivos | Estiven |
| Dataset y su construcción | Santiago |
| Preprocesamiento y segmentación | Diego |
| Modelo y entrenamiento | Juan José |
| Métricas, resultados y conclusiones | Santiago |

