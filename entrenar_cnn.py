import os
import tensorflow as tf
from tensorflow.keras import layers, models

RUTA_DATASET = os.path.join("imagenes", "mango")
CARPETA_MODELOS = "models"
os.makedirs(CARPETA_MODELOS, exist_ok=True)

# 1. Cargar las 5 carpetas (orden alfabético automático)
train_ds = tf.keras.utils.image_dataset_from_directory(
    RUTA_DATASET,
    validation_split=0.2,
    subset="training",
    seed=42,
    image_size=(224, 224),
    batch_size=32,
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    RUTA_DATASET,
    validation_split=0.2,
    subset="validation",
    seed=42,
    image_size=(224, 224),
    batch_size=32,
)

print("Orden exacto de clases:", train_ds.class_names)

# 2. Modelo ligero con Transfer Learning (MobileNetV2)
base = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3), include_top=False, weights="imagenet"
)
base.trainable = False

modelo = models.Sequential([
    layers.Rescaling(1.0 / 255, input_shape=(224, 224, 3)),
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.15),
    base,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.3),
    layers.Dense(5, activation="softmax"),
])

modelo.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

# 3. Entrenar y guardar el archivo que busca la interfaz
modelo.fit(train_ds, validation_data=val_ds, epochs=12)
ruta_salida = os.path.join(CARPETA_MODELOS, "mango_cnn.keras")
modelo.save(ruta_salida)
print(f"Modelo guardado exitosamente en: {ruta_salida}")