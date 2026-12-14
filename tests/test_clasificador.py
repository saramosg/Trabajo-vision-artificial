"""Comprueba que el clasificador entrega al modelo píxeles 0-255 (NumPy puro)."""

import os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from core import clasificador

fallos = []


def check(nombre, cond, detalle=""):
    print(
        ("  OK   " if cond else "  FALLA")
        + " "
        + nombre
        + (f"   -> {detalle}" if detalle and not cond else "")
    )
    if not cond:
        fallos.append(nombre)


class _ModeloFalso:
    def __init__(self):
        self.entrada = None

    def predict(self, x, verbose=0):
        self.entrada = x
        return np.array([[0.05, 0.75, 0.02, 0.10, 0.08]], dtype=np.float32)


falso = _ModeloFalso()
clasificador._modelo = falso
img = np.full((50, 60, 3), 255, np.uint8)

probs = clasificador.predecir_enfermedad(img)

check(
    "forma (1, 224, 224, 3)",
    falso.entrada.shape == (1, 224, 224, 3),
    str(falso.entrada.shape),
)
check("dtype float32", falso.entrada.dtype == np.float32, str(falso.entrada.dtype))
check(
    "blanco llega como 255.0",
    float(falso.entrada.max()) == 255.0,
    str(float(falso.entrada.max())),
)
check("dict en orden de CLASES", list(probs) == clasificador.CLASES, str(list(probs)))
check(
    "probabilidades intactas",
    abs(probs["Antracnosis"] - 0.75) < 1e-6,
    str(probs["Antracnosis"]),
)

print("\n" + "=" * 60)
print(
    f"RESULTADO: {len(fallos)} fallo(s)"
    + (": " + ", ".join(fallos) if fallos else " — todo correcto")
)
print("=" * 60)
sys.exit(1 if fallos else 0)
