# core/clasificador.py
# Primera Version y borrador
import os
import cv2
import numpy as np

# El orden debe coincidir con las carpetas de imagenes/mango en orden alfabético.
CLASES = [
    "Alternaria",
    "Antracnosis",
    "Moho negro",
    "Pudrición peduncular",
    "Sana",
]

RUTA_MODELO = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "models", "mango_cnn.keras"
)

_modelo = None


def _cargar_modelo():
    global _modelo
    if _modelo is None:
        if not os.path.exists(RUTA_MODELO):
            raise FileNotFoundError(
                f"No se encontró el modelo entrenado en {RUTA_MODELO}"
            )
        # Ejemplo con TensorFlow / Keras (ajustar si usas PyTorch/ONNX)
        import tensorflow as tf

        _modelo = tf.keras.models.load_model(RUTA_MODELO)
    return _modelo


def predecir_enfermedad(imagen_rgb: np.ndarray) -> dict[str, float]:
    """Recibe una imagen RGB uint8, la ajusta a 224x224 y devuelve probabilidades."""
    modelo = _cargar_modelo()

    # 1. Redimensionar a 224x224 como exige el pipeline del Reto 2
    img_224 = cv2.resize(imagen_rgb, (224, 224), interpolation=cv2.INTER_AREA)

    # 2. El modelo ya trae preprocess_input de MobileNetV2: espera 0-255.
    tensor = np.expand_dims(img_224.astype(np.float32), axis=0)

    # 3. Inferencia
    predicciones = modelo.predict(tensor, verbose=0)[0]

    # Retorna diccionario {"Sana": prob, "Moho negro": prob, ...}
    return {clase: float(prob) for clase, prob in zip(CLASES, predicciones)}
