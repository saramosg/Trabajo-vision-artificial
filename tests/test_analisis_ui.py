"""Pantalla de análisis: botón, navegación, imagen y resultados (offscreen)."""

import os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from PySide6.QtCore import QThreadPool, Signal
from PySide6.QtWidgets import QApplication, QWidget

from core.imagen import EstadoImagen
from ui.ventana_principal import PantallaPreprocesado
from ui import ventana_analisis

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


def esperar():
    """La inferencia corre en QThreadPool: esperarla y entregar las señales."""
    QThreadPool.globalInstance().waitForDone(5000)
    app.processEvents()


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
probs = {
    "Alternaria": 0.05,
    "Antracnosis": 0.75,
    "Moho negro": 0.02,
    "Pudrición peduncular": 0.10,
    "Sana": 0.08,
}
ventana_analisis.predecir_enfermedad = lambda imagen: probs

falsa.estado.original = np.full((80, 80, 3), (200, 0, 0), np.uint8)
falsa.estado.preprocesada = np.full((80, 80, 3), (0, 200, 0), np.uint8)
pa = ventana_analisis.VentanaAnalisis(falsa)
pa.show()
pa.al_entrar()
check(
    "estado intermedio 'Analizando…'",
    pa.lbl_resultado.text() == "Analizando…",
    pa.lbl_resultado.text(),
)
esperar()

check(
    "muestra la preprocesada (verde)",
    pa.zona._original.toImage().pixelColor(10, 10).green() > 150,
    str(pa.zona._original.toImage().pixelColor(10, 10).name()),
)
check(
    "clase ganadora visible",
    "Antracnosis" in pa.lbl_resultado.text(),
    pa.lbl_resultado.text(),
)
check("confianza 75.0%", "75.0%" in pa.lbl_resultado.text(), pa.lbl_resultado.text())
check("una fila por clase", len(pa.filas) == 5, str(len(pa.filas)))
check("fila Sana con 8.0%", "8.0%" in pa.filas["Sana"].text(), pa.filas["Sana"].text())

# modelo ausente -> aviso, sin crash y sin resultados viejos
avisos = []
ventana_analisis.QMessageBox.warning = lambda *a, **k: avisos.append(a)


def _falla(imagen):
    raise FileNotFoundError("modelo no encontrado")


ventana_analisis.predecir_enfermedad = _falla
pa.al_entrar()
esperar()
check("modelo ausente avisa", len(avisos) == 1, str(avisos))
check(
    "error no deja resultados viejos",
    pa.lbl_resultado.text() == "" and all(f.text() == "" for f in pa.filas.values()),
    pa.lbl_resultado.text(),
)

# sin imagen -> limpia imagen y resultados
falsa.estado.original = None
falsa.estado.preprocesada = None
pa.al_entrar()
esperar()
check(
    "sin imagen limpia resultados",
    pa.lbl_resultado.text() == "" and all(f.text() == "" for f in pa.filas.values()),
    pa.lbl_resultado.text(),
)
check("sin imagen limpia pixmap", pa.zona._ajustada.isNull())

print("\n" + "=" * 60)
print(
    f"RESULTADO: {len(fallos)} fallo(s)"
    + (": " + ", ".join(fallos) if fallos else " — todo correcto")
)
print("=" * 60)
sys.exit(1 if fallos else 0)
