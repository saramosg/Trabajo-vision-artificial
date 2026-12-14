# Botón Analizar + pestaña de resultados (CNN) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Añadir en la pantalla principal un botón "Analizar" que abre una nueva página con la imagen seleccionada y las probabilidades del modelo `models/mango_cnn.keras`.

**Architecture:** Se añade una página más al `QStackedWidget` de `VentanaPrincipal` (`ui/ventana_analisis.py`). La inferencia reutiliza `core.clasificador.predecir_enfermedad`, que ya cachea el modelo cargado en el global `_modelo` (una sola carga por proceso). Se corrige de paso la normalización de entrada de ese clasificador, hoy incompatible con el modelo entrenado.

**Tech Stack:** Python 3.11, PySide6, TensorFlow 2.22 (CPU) ya instalado en `.venv`, NumPy/OpenCV.

**Spec:** esta conversación (requisito del usuario) + `requisitos.md` §6.1 (pantalla principal).

## Global Constraints

- `core/` nunca importa de `ui/`; `ui/` sí puede importar `core/`.
- El modelo vive en `models/mango_cnn.keras` y se carga una sola vez por proceso (`core.clasificador._modelo`). No cargarlo en cada visita a la página.
- El modelo del notebook ya incluye `preprocess_input` (MobileNetV2): espera RGB `uint8`/`float32` en **0–255**, no 0–1.
- Reutilizar patrones existentes: `ui/helpers.boton`, `envolver_en_scroll`, `ui/widgets.ProporcionImagen`/`a_pixmap`, `ui/tokens`, objectNames `tituloPantalla`, `valorCampo`, `navegacion`, `primario`.
- Los tests son scripts independientes que imprimen `RESULTADO: N fallo(s)` y salen con código 1 si hay fallos. Todo `tests/test_*.py` debe registrarse en `tests/suite.py` (`TODAS`), o la suite falla por huérfano.
- En los commits, añadir solo los archivos que nombra cada tarea. Hay cambios ajenos sin commitear (`parcial/`, un PNG en `frutas/`): no tocarlos.

## Review Focus

1. Imagen cargada + "Analizar" → la página nueva muestra **esa** imagen (la preprocesada si se quitó el fondo; si no, la original). Test en Tarea 2.
2. Píxel blanco 255 debe llegar al modelo como 255, no como 1.0. Test en Tarea 1.
3. Modelo ausente o inferencia que falla → `QMessageBox` claro y sin crash. Test en Tarea 2.
4. Entrar a la página sin imagen (llamada directa a `al_entrar`) → no crashea y no inventa resultados. Test en Tarea 2.
5. Botón "Analizar" deshabilitado hasta que haya imagen (misma regla que los demás botones). Test en Tarea 2.

---

### Task 1: Corregir la normalización de entrada del clasificador

**Files:**
- Modify: `core/clasificador.py:39-46`
- Test: `tests/test_clasificador.py`
- Modify: `tests/suite.py` (registrar el test)

**Interfaces:**
- Consumes: `core.clasificador.predecir_enfermedad(imagen_rgb: np.ndarray) -> dict[str, float]` (firma sin cambios).
- Produces: el mismo dict `{clase: probabilidad}` en el orden de `CLASES`; el tensor que recibe el modelo es `(1, 224, 224, 3)` `float32` en 0–255.

- [ ] **Step 1: Escribir el test que falla**

`tests/test_clasificador.py` (sin TensorFlow: se inyecta un modelo falso en `_modelo`):

```python
"""Comprueba que el clasificador entrega al modelo píxeles 0-255 (NumPy puro)."""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from core import clasificador

fallos = []


def check(nombre, cond, detalle=""):
    print(("  OK   " if cond else "  FALLA") + " " + nombre +
          (f"   -> {detalle}" if detalle and not cond else ""))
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

check("forma (1, 224, 224, 3)", falso.entrada.shape == (1, 224, 224, 3),
      str(falso.entrada.shape))
check("dtype float32", falso.entrada.dtype == np.float32, str(falso.entrada.dtype))
check("blanco llega como 255.0", float(falso.entrada.max()) == 255.0,
      str(float(falso.entrada.max())))
check("dict en orden de CLASES", list(probs) == clasificador.CLASES, str(list(probs)))
check("probabilidades intactas", abs(probs["Antracnosis"] - 0.75) < 1e-6,
      str(probs["Antracnosis"]))

print("\n" + "=" * 60)
print(f"RESULTADO: {len(fallos)} fallo(s)" +
      (": " + ", ".join(fallos) if fallos else " — todo correcto"))
print("=" * 60)
sys.exit(1 if fallos else 0)
```

- [ ] **Step 2: Ejecutarlo y ver que falla**

Run: `.venv\Scripts\python.exe tests/test_clasificador.py`
Expected: FAIL en "blanco llega como 255.0" (hoy el máximo es 1.0).

- [ ] **Step 3: Quitar la división por 255**

En `core/clasificador.py`, sustituir el bloque de normalización:

```python
    # 2. El modelo ya trae preprocess_input de MobileNetV2: espera 0-255.
    tensor = np.expand_dims(img_224.astype(np.float32), axis=0)
```

(se elimina ` / 255.0` y el comentario viejo "Normalizar (ajustar según...)").

- [ ] **Step 4: Ver que pasa**

Run: `.venv\Scripts\python.exe tests/test_clasificador.py`
Expected: `RESULTADO: 0 fallo(s)`.

- [ ] **Step 5: Registrar el test en la suite**

En `tests/suite.py`, añadir a `TODAS`:

```python
    ("9) Clasificador: entrada 0-255 (NumPy)", "test_clasificador.py"),
```

Run: `.venv\Scripts\python.exe tests/suite.py --rapido`
Expected: resumen con `9) ... PASA` y `TODO VERIFICADO, 0 fallos`.

- [ ] **Step 6: Commit**

```bash
git add core/clasificador.py tests/test_clasificador.py tests/suite.py
git commit -m "fix: el clasificador entrega al modelo pixeles 0-255"
```

---

### Task 2: Página "Análisis" y botón "Analizar"

**Files:**
- Create: `ui/ventana_analisis.py`
- Modify: `ui/ventana_principal.py` (imports, `PantallaPreprocesado`, `VentanaPrincipal.paginas`)
- Test: `tests/test_analisis_ui.py`
- Modify: `tests/suite.py` (registrar el test)

**Interfaces:**
- Consumes: `core.clasificador.predecir_enfermedad`; `core.imagen.EstadoImagen` (`original`, `preprocesada`, `ruta`); `ui.widgets.ProporcionImagen`, `a_pixmap`; `ui.helpers.boton`, `envolver_en_scroll`.
- Produces:
  - `ui.ventana_analisis.VentanaAnalisis(QWidget)` con `__init__(self, ventana)`, atributos `zona: ProporcionImagen`, `lbl_resultado: QLabel`, `filas: dict[str, QLabel]`, `boton_regresar`, y método `al_entrar()`.
  - `PantallaPreprocesado.boton_analizar: QPushButton` que llama `ventana.mostrar("analisis")`.
  - Clave `"analisis"` en `VentanaPrincipal.paginas`.

- [ ] **Step 1: Escribir el test que falla**

`tests/test_analisis_ui.py` (Qt offscreen, sin TensorFlow: se parchea `predecir_enfermedad`):

```python
"""Pantalla de análisis: botón, navegación, imagen y resultados (offscreen)."""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QApplication, QWidget

from core.imagen import EstadoImagen
from ui.ventana_principal import PantallaPreprocesado
from ui import ventana_analisis

fallos = []


def check(nombre, cond, detalle=""):
    print(("  OK   " if cond else "  FALLA") + " " + nombre +
          (f"   -> {detalle}" if detalle and not cond else ""))
    if not cond:
        fallos.append(nombre)


class _VentanaFalsa(QWidget):
    imagenSeleccionada = Signal()
    modeloCambiado = Signal(str)

    def __init__(self):
        super().__init__()
        self.estado = EstadoImagen()
        self.llamadas = []

    def mostrar(self, nombre):
        self.llamadas.append(nombre)

    def actualizar_info(self):
        pass


app = QApplication.instance() or QApplication([])
falsa = _VentanaFalsa()
falsa.show()

# --- botón Analizar en la pantalla principal ---
pp = PantallaPreprocesado(falsa)
pp.show()
app.processEvents()
check("existe boton_analizar", hasattr(pp, "boton_analizar"))
check("deshabilitado sin imagen", not pp.boton_analizar.isEnabled())
pp._habilitar(True)
pp.boton_analizar.click()
check("clic navega a 'analisis'", falsa.llamadas == ["analisis"], str(falsa.llamadas))

# --- página de análisis ---
probs = {"Alternaria": 0.05, "Antracnosis": 0.75, "Moho negro": 0.02,
         "Pudrición peduncular": 0.10, "Sana": 0.08}
ventana_analisis.predecir_enfermedad = lambda imagen: probs

falsa.estado.original = np.full((80, 80, 3), (200, 0, 0), np.uint8)
falsa.estado.preprocesada = np.full((80, 80, 3), (0, 200, 0), np.uint8)
pa = ventana_analisis.VentanaAnalisis(falsa)
pa.show()
pa.al_entrar()
app.processEvents()

check("muestra la preprocesada (verde)",
      pa.zona._original.toImage().pixelColor(10, 10).green() > 150,
      str(pa.zona._original.toImage().pixelColor(10, 10).name()))
check("clase ganadora visible", "Antracnosis" in pa.lbl_resultado.text(),
      pa.lbl_resultado.text())
check("confianza 75.0%", "75.0%" in pa.lbl_resultado.text(), pa.lbl_resultado.text())
check("una fila por clase", len(pa.filas) == 5, str(len(pa.filas)))
check("fila Sana con 8.0%", "8.0%" in pa.filas["Sana"].text(), pa.filas["Sana"].text())

# modelo ausente -> aviso, sin crash
avisos = []
ventana_analisis.QMessageBox.warning = lambda *a, **k: avisos.append(a)


def _falla(imagen):
    raise FileNotFoundError("modelo no encontrado")


ventana_analisis.predecir_enfermedad = _falla
pa.al_entrar()
check("modelo ausente avisa sin crash", len(avisos) == 1, str(avisos))

# sin imagen -> no crashea
falsa.estado.original = None
falsa.estado.preprocesada = None
pa.al_entrar()
check("sin imagen no crashea", True)

print("\n" + "=" * 60)
print(f"RESULTADO: {len(fallos)} fallo(s)" +
      (": " + ", ".join(fallos) if fallos else " — todo correcto"))
print("=" * 60)
sys.exit(1 if fallos else 0)
```

- [ ] **Step 2: Ejecutarlo y ver que falla**

Run: `.venv\Scripts\python.exe tests/test_analisis_ui.py`
Expected: FAIL con `ModuleNotFoundError: No module named 'ui.ventana_analisis'` (o `AttributeError: boton_analizar`).

- [ ] **Step 3: Crear `ui/ventana_analisis.py`**

Estructura: título "Análisis" + botón REGRESAR (`objectName="navegacion"`, `tokens.BTN_NAV_*`) a `"principal"`; cuerpo en dos columnas: `ProporcionImagen(tokens.RAZON_ZONA, (tokens.CANAL_LADO, tokens.CANAL_LADO))` a la izquierda, y a la derecha `self.lbl_resultado` (`objectName="tituloPantalla"`) + `self.filas[clase] = QLabel` (`objectName="valorCampo"`) por cada `CLASES` de `core.clasificador`, todo dentro de `envolver_en_scroll`.

`al_entrar()`: toma `estado.preprocesada if estado.preprocesada is not None else estado.original`; si es `None`, retorna; pinta `self.zona.set_imagen(a_pixmap(imagen))`; llama `predecir_enfermedad(imagen)` dentro de `try/except FileNotFoundError -> QMessageBox.warning` y `except Exception -> QMessageBox.critical`, retornando en ambos; en éxito escribe `f"{clase_top} ({prob*100:.1f}%)"` en `lbl_resultado` y `f"{clase}: {prob*100:.1f}%"` en cada fila.

- [ ] **Step 4: Conectar el botón en `ui/ventana_principal.py`**

- Importar `from ui.ventana_analisis import VentanaAnalisis`.
- En `PantallaPreprocesado.__init__`, crear `self.boton_analizar = boton("Analizar", "primario", tokens.BTN_ANCHO, tokens.BTN_ALTO)` con `clicked.connect(lambda: self.ventana.mostrar("analisis"))`, y añadirlo a la columna derecha (antes de `boton_fondo`).
- Añadir `self.boton_analizar` a la tupla de `_habilitar`.
- En `VentanaPrincipal.__init__`, añadir `"analisis": VentanaAnalisis(self)` al dict `paginas`.

- [ ] **Step 5: Ver que pasa**

Run: `.venv\Scripts\python.exe tests/test_analisis_ui.py`
Expected: `RESULTADO: 0 fallo(s)`.

- [ ] **Step 6: Registrar el test y correr la suite completa**

Añadir a `TODAS` en `tests/suite.py`:

```python
    ("10) Análisis: botón, navegación y resultados (offscreen)", "test_analisis_ui.py"),
```

Run: `.venv\Scripts\python.exe tests/suite.py`
Expected: `10) ... PASA` y `TODO VERIFICADO, 0 fallos`.

- [ ] **Step 7: Smoke test manual**

Run: `.venv\Scripts\python.exe main.py`
Expected: cargar una imagen, "Analizar" habilitado, clic → página con la imagen y las 5 probabilidades; REGRESAR vuelve a la principal. Repetir "Analizar" no recarga el modelo (segunda vez es inmediata).

- [ ] **Step 8: Commit**

```bash
git add ui/ventana_analisis.py ui/ventana_principal.py tests/test_analisis_ui.py tests/suite.py
git commit -m "feat: boton Analizar y pagina de resultados CNN"
```
