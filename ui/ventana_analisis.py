"""Pantalla de resultados del clasificador CNN (imagen + 5 categorías)."""

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMessageBox, QVBoxLayout, QWidget

from core.clasificador import CLASES, predecir_enfermedad
from ui import tokens
from ui.helpers import boton, envolver_en_scroll
from ui.widgets import ProporcionImagen, a_pixmap


class _SenalesInferencia(QObject):
    """Señales del worker: la inferencia no bloquea el hilo de UI."""

    listo = Signal(dict)
    error = Signal(str, str)


class _Inferencia(QRunnable):
    def __init__(self, imagen, senales):
        super().__init__()
        self._imagen = imagen
        self._senales = senales

    def run(self):
        try:
            self._senales.listo.emit(predecir_enfermedad(self._imagen))
        except FileNotFoundError as e:
            self._senales.error.emit("Modelo no encontrado", str(e))
        except Exception as e:  # noqa: BLE001
            self._senales.error.emit(
                "Error de inferencia", f"Fallo al clasificar:\n{e}"
            )


class VentanaAnalisis(QWidget):
    """Muestra la imagen analizada y la fiabilidad de cada categoría."""

    def __init__(self, ventana):
        super().__init__(ventana)
        self.ventana = ventana
        self.estado = ventana.estado

        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(
            tokens.MARGEN, tokens.ESPACIO_ITEM, tokens.MARGEN, tokens.ESPACIO_ITEM
        )

        cabecera = QHBoxLayout()
        self.titulo = QLabel("Análisis")
        self.titulo.setObjectName("tituloPantalla")
        self.titulo.setAlignment(Qt.AlignCenter)
        cabecera.addWidget(self.titulo, 1)
        self.boton_regresar = boton(
            "REGRESAR", "navegacion", tokens.BTN_NAV_ANCHO, tokens.BTN_NAV_ALTO
        )
        self.boton_regresar.clicked.connect(lambda: self.ventana.mostrar("principal"))
        cabecera.addWidget(self.boton_regresar, 0, Qt.AlignRight)
        raiz.addLayout(cabecera)
        raiz.addSpacing(tokens.ESPACIO_GRUPO)

        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(tokens.ESPACIO_GRUPO)

        self.zona = ProporcionImagen(
            tokens.RAZON_ZONA, (tokens.CANAL_LADO, tokens.CANAL_LADO), self
        )
        self.zona.setObjectName("lienzoImagen")
        cuerpo.addWidget(self.zona, 1)

        resultados = QVBoxLayout()
        resultados.setSpacing(tokens.ESPACIO_ITEM)
        self.lbl_resultado = QLabel("")
        self.lbl_resultado.setObjectName("tituloPantalla")
        self.lbl_resultado.setWordWrap(True)
        resultados.addWidget(self.lbl_resultado)
        etiqueta = QLabel("Fiabilidad por categoría")
        etiqueta.setObjectName("valorCampo")
        resultados.addWidget(etiqueta)
        self.filas = {}
        for clase in CLASES:
            fila = QLabel("")
            fila.setObjectName("valorCampo")
            resultados.addWidget(fila)
            self.filas[clase] = fila
        resultados.addStretch(1)
        cuerpo.addLayout(resultados, 1)

        raiz.addLayout(cuerpo, 1)
        envolver_en_scroll(self, raiz)

        self._senales = _SenalesInferencia(self)
        self._senales.listo.connect(self._mostrar_resultados)
        self._senales.error.connect(self._avisar_error)

    def al_entrar(self):
        self.lbl_resultado.setText("")
        for fila in self.filas.values():
            fila.setText("")
        imagen = (
            self.estado.preprocesada
            if self.estado.preprocesada is not None
            else self.estado.original
        )
        if imagen is None:
            self.zona.set_imagen(a_pixmap(None))
            return
        self.zona.set_imagen(a_pixmap(imagen))
        self.lbl_resultado.setText("Analizando…")
        QThreadPool.globalInstance().start(_Inferencia(imagen, self._senales))

    def _mostrar_resultados(self, probs):
        clase_top = max(probs, key=probs.get)
        self.lbl_resultado.setText(f"{clase_top} ({probs[clase_top] * 100:.1f}%)")
        for clase, prob in probs.items():
            if clase in self.filas:
                self.filas[clase].setText(f"{clase}: {prob * 100:.1f}%")

    def _avisar_error(self, titulo, detalle):
        self.lbl_resultado.setText("")
        QMessageBox.warning(self, titulo, detalle)
