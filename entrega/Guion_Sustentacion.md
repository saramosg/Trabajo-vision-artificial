# Guion de sustentación — Detección de fitopatógenos poscosecha en mango
**Visión Artificial 2026-2 · Reto 2**
Integrantes: Sara Ramos · Juan José Baena · Estiven Ospina · Diego Juajibioy · Santiago Giraldo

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
- **Origen mixto:** base pública de Kaggle (licencia MIT) **+ fotos propias** tomadas y
  preprocesadas por el grupo (fondo removido con la app).
- Cómo respondemos al **desbalance**: división **estratificada 70/15/15** para que todas las
  clases estén representadas en train, validación y prueba.
- Limitaciones que reconocemos: tamaño reducido, desbalance, fondos e iluminación variados.

## 3. Dominio de técnicas y modelos  *(≈2.5 min)*
- **Preprocesamiento:** quitado de fondo **GrabCut/OTSU**, recorte 512×512, *resize* a **224×224**,
  normalización `preprocess_input` y **aumentación** (volteo, rotación) solo en entrenamiento.
- **Modelo: *transfer learning* con MobileNetV2** (ImageNet), base **congelada** como extractor de
  características + cabeza `GAP → Dropout(0.3) → Dense(5, softmax)`.
- **Por qué MobileNetV2:** ligero y pensado para ***edge*/móvil**, rinde bien con pocos datos.
- **Entrenamiento:** Adam, *sparse categorical cross-entropy*, 12 épocas con *EarlyStopping*.
- Saber explicar: qué es *transfer learning*, por qué se congela la base, qué hace el *dropout*.

## 4. Interpretación de métricas y resultados  *(≈2.5 min)*
- Evaluamos en el **conjunto de prueba (15 %)**, nunca visto en entrenamiento.
- Reportamos **accuracy, precision, recall, F1 por clase, matriz de confusión y AUC-ROC**.
- **Resultados globales (test, 111 imágenes):** accuracy = **83.8 %**, F1 macro = **0.83**,
  AUC-ROC macro = **0.95**.
- **Por clase:** *sana* casi perfecta (F1 0.98), *antracnosis* con precisión 1.0 (F1 0.91),
  *pudrición peduncular* F1 0.86, *moho negro* F1 0.79, y ***alternaria* la más débil** (F1 0.60,
  recall 0.65).
- Leer la **matriz de confusión:** la mayoría de errores caen en *alternaria*, que se confunde con
  enfermedades de apariencia similar y tiene pocas imágenes (soporte 17).
- Relacionar el menor desempeño de *alternaria* con su **menor soporte** y el desbalance del
  *dataset*.

## 5. Limitaciones y posibles mejoras  *(≈1 min)*
- *Dataset* pequeño y desbalanceado; base congelada.
- Mejoras: más imágenes de clases minoritarias, **pesos por clase**, ***fine-tuning*** de las
  últimas capas, validación en condiciones reales de empaque, y **despliegue en *edge*/móvil**.

## 6. Preguntas técnicas probables  *(preparación)*
- *¿Por qué transfer learning y no una CNN desde cero?* → pocos datos; ImageNet aporta
  características generales y evita sobreajuste.
- *¿Qué cambia si descongelan la base?* → *fine-tuning*: más capacidad pero riesgo de sobreajuste;
  requiere *learning rate* bajo.
- *¿Cómo evitan fuga de datos?* → división estratificada por archivo, prueba aislada, aumentación
  solo en train.
- *¿Cómo manejan el desbalance?* → estratificación; a futuro *class weights*.
- *¿Por qué 224×224?* → entrada nativa de MobileNetV2.
- *¿Overfitting?* → *dropout*, aumentación y *EarlyStopping*; se ve en las curvas train/val.

## 7. Reparto sugerido (todos dominan el conjunto)
| Bloque | Responsable sugerido |
|---|---|
| Problema y objetivos | Estiven |
| Dataset y su construcción | Sara |
| Preprocesamiento y segmentación | Diego |
| Modelo y entrenamiento | Juan José |
| Métricas, resultados y conclusiones | Santiago |

> Ajusten el reparto según prefieran; lo importante es que **todos** puedan responder cualquier
> pregunta técnica.
