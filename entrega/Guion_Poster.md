# Guion de sustentación — Póster Reto 2

**Proyecto:** Detección de fitopatógenos poscosecha en mango
**Curso:** Visión Artificial 2026-2 · Universidad Nacional de Colombia
**Equipo:** Santiago Ramos · Juan José Baena · Estiven Ospina · Diego Juajibioy · Santiago Giraldo
**Duración objetivo:** 7–8 minutos. Recorrido del póster de izquierda a derecha y de arriba hacia abajo.

> Cómo usarlo: cada bloque corresponde a una sección del póster. El texto no es para leerlo palabra por palabra, sino para hablarlo señalando la figura o el recuadro correspondiente. Entre corchetes va la indicación de qué señalar.

---

## 0. Apertura (cabecera) — ~30 s · *Santiago Ramos*

Buenos días. Somos el equipo del Reto 2 y nuestro trabajo es un **sistema de visión computacional para detectar enfermedades fúngicas en mango después de la cosecha**. [Señalar el título] La idea central es clasificar la foto de un mango en una de cinco categorías usando **transfer learning con MobileNetV2**, una red ligera que puede correr incluso en un celular.

---

## 1. Motivación y problemática — ~40 s · *Santiago Ramos*

[Señalar columna 1, primer recuadro] En Colombia **se pierde entre el 20 % y el 40 % de la fruta en poscosecha**. Una parte importante de esa pérdida la causan enfermedades fúngicas que dañan el fruto una vez recolectado. Hoy esa detección se hace **a ojo**: es manual, subjetiva, costosa y no escala cuando hay que revisar toneladas de fruta. Ahí es donde una herramienta automática aporta valor.

## 2. Objetivos — ~35 s · *Santiago Ramos*

[Señalar "Objetivos"] Nuestro **objetivo general** fue detectar tempranamente estas enfermedades con aprendizaje profundo por transferencia. Para lograrlo nos planteamos tres objetivos específicos: **construir un dataset propio** de mango sano y enfermo, **adaptar un modelo** de transfer learning, y **evaluarlo con métricas** de clasificación bajo distintas condiciones.

---

## 3. Trabajos previos — ~35 s · *Juan José*

[Señalar "Trabajos previos"] No partimos de cero. En la literatura, arquitecturas como **EfficientNet, ResNet, MobileNet y YOLO superan el 97 % de exactitud** detectando enfermedades en frutas. Lo interesante para nosotros es que varias de ellas están optimizadas para **dispositivos edge**, lo que las hace viables para una línea de empaque rural, sin necesidad de un servidor potente.

## 4. Problema específico — ~30 s · *Juan José*

[Señalar "Problema específico"] Concretamente, nuestro problema es **clasificar la imagen de un mango en cinco categorías**: sana y cuatro enfermedades —alternaria, antracnosis, moho negro y pudrición peduncular—, de forma **no destructiva** (sin dañar la fruta) y con la restricción de trabajar con **datos limitados**.

---

## 5. Descripción del dataset — ~50 s · *Estiven*

[Señalar columna 2, recuadro del dataset y la figura de distribución] Trabajamos con **894 imágenes**. Combinamos dos fuentes, como pedía el reto: una **base pública de Kaggle** y **156 fotos propias** que tomó el equipo, a las que les quitamos el fondo y **etiquetamos nosotros mismos**. [Señalar gráfico de distribución] Como ven, las clases están **desbalanceadas** —hay muchas más fotos de mango sano que de algunas enfermedades—, un punto que tuvimos que manejar en el entrenamiento. [Señalar muestras] Aquí hay un ejemplo de cada clase. Dividimos todo de forma **estratificada en 70 / 15 / 15** para entrenamiento, validación y prueba.

---

## 6. Metodología propuesta — ~70 s · *Diego*

[Señalar "Metodología propuesta"] El pipeline tiene cinco pasos.

1. **Adquisición:** tomamos las fotos y les quitamos el fondo con GrabCut/OTSU, recortando a 512×512 en una app que armamos en PySide6.
2. **Preprocesamiento:** redimensionamos a 224×224, normalizamos y aplicamos **aumentación** —volteo, rotación, zoom y contraste— para que el modelo generalice mejor con pocos datos.
3. **Modelo:** MobileNetV2 preentrenado en ImageNet, al que le añadimos un *global average pooling*, un **Dropout de 0.3** y una capa densa final de **5 salidas con softmax**.
4. **Entrenamiento en dos fases:** primero entrenamos solo la cabeza con la base congelada, y luego hacemos **fine-tuning** de las últimas capas. Usamos **pesos por clase** para compensar el desbalance y **EarlyStopping** para no sobreajustar.
5. **Evaluación** sobre un conjunto de prueba **aislado**, el 15 % que el modelo nunca vio.

[Señalar curvas de entrenamiento] En estas curvas se ve cómo la exactitud sube y la pérdida baja; la línea vertical marca el inicio del fine-tuning.

---

## 7. Resultados y métricas — ~70 s · *Estiven*

[Señalar las tres tarjetas de KPI] Estos son los resultados sobre las **135 imágenes de prueba**:

- **Accuracy 83.0 %**
- **F1 macro 79.6 %**
- **AUC-ROC 96.3 %**

El AUC tan alto, del 96 %, indica que el modelo **separa muy bien las clases**; es una métrica más robusta frente al desbalance que la exactitud sola.

[Señalar matriz de confusión y métricas por clase] Si miramos clase por clase: **sana** funciona casi perfecto, con F1 de 0.95, y **pudrición peduncular** también muy bien, 0.88. Donde más le cuesta es en **alternaria** (F1 0.65), porque visualmente **se confunde con antracnosis** —las lesiones son muy parecidas en una foto—. Eso se ve en la matriz de confusión, donde los errores se concentran entre esas dos clases.

---

## 8. Conclusiones y contribuciones — ~50 s · *Diego*

[Señalar "Conclusiones"] Las conclusiones principales:

- El **transfer learning con MobileNetV2 sí permite** clasificar enfermedades de mango de forma no destructiva y con datos limitados.
- Dejamos un **dataset propio y un pipeline reproducible** pensados para el contexto colombiano.
- El modelo es **ligero**, listo para desplegarse en edge o móvil.
- Un hallazgo honesto: al sumar nuestras 156 fotos, el **F1 bajó un poco**. No es un error, sino el **cambio de dominio**: nuestras fotos vienen de otra cámara y otro fondo que el dataset público, y además las etiquetamos por estimación visual, no en laboratorio.
- Como **trabajo futuro**: etiquetado por un experto de las fotos de campo y el despliegue real en edge/móvil.

---

## 9. Ejemplos de predicción — ~25 s · *Santiago*

[Señalar la banda ancha de predicciones] Aquí mostramos predicciones reales sobre el conjunto de prueba: en verde los aciertos y en rojo los errores. Sirve para ver de forma concreta dónde el modelo acierta con seguridad y en qué casos —generalmente alternaria contra antracnosis— todavía se equivoca.

## 10. Cierre y referencias — ~20 s · *Santiago*

[Señalar la banda de referencias al fondo] En resumen, logramos un clasificador de cinco clases, ligero y reproducible, con un desempeño sólido y limitaciones claramente identificadas. Nuestro trabajo se apoya en estas referencias [señalar banda]. Muchas gracias, quedamos atentos a sus preguntas.

---

## Anexo — Preguntas probables y respuestas

- **¿Por qué el F1 no es más alto si la literatura reporta 97 %?**
  Esos números se obtienen con datasets grandes, homogéneos y etiquetados por expertos. Nosotros trabajamos con datos limitados, dos fuentes con **cambio de dominio** y etiquetas estimadas visualmente. El **AUC de 96 %** muestra que la capacidad de separación del modelo sí es alta.

- **¿Por qué agregar sus propias fotos bajó las métricas?**
  Porque introducen variabilidad nueva (cámara, iluminación, fondo removido) y algo de ruido de etiqueta. Decidimos **conservarlas** porque hacen el modelo más realista y porque el reto exigía usar datos propios; lo reportamos de forma transparente.

- **¿Por qué MobileNetV2 y no una red más grande?**
  Por el objetivo de **despliegue en edge/móvil**: buscábamos buen desempeño con bajo costo computacional, no el máximo absoluto de exactitud.

- **¿Cómo manejaron el desbalance de clases?**
  Con **pesos por clase** en la función de pérdida y con **aumentación** de datos; además evaluamos con **F1 macro y AUC**, que no se dejan engañar por la clase mayoritaria.

- **¿Cuál es la clase más débil y por qué?**
  **Alternaria**, porque sus lesiones se parecen mucho a las de **antracnosis** en una foto; la confusión entre ambas es el error dominante en la matriz.
