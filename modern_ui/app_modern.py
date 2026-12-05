"""
app_modern.py
Punto de entrada moderno. Conecta la lógica existente de procesamiento en `core/`
con la nueva interfaz sin modificar los archivos del equipo.

Ejecución desde la raíz del proyecto:
    python -m modern_ui.app_modern
"""

import os
import sys
# Importar TensorFlow ANTES que PySide6 evita el bloqueo de DLL (0x45A) en Windows
#import tensorflow as tf  # noqa: F401
from core.clasificador import predecir_enfermedad

# --- AUTO-RESOLUCIÓN DE RUTAS ---
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
for path in (ROOT_DIR, CURRENT_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import cv2
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget
)

from core import imagen as core_imagen
from core import segmentacion
from modern_ui.styles import DISEASE_COLORS, MODERN_QSS
from modern_ui.widgets import DiseaseProbBar, MetricBadge, ModernHoldButton


def _numpy_a_pixmap(arr: np.ndarray, lado: int = 380) -> QPixmap:
    """Convierte un arreglo RGB uint8 (alto, ancho, 3) a QPixmap escalado."""
    rgb = np.ascontiguousarray(arr[:, :, :3], dtype=np.uint8)
    alto, ancho, _ = rgb.shape
    qimg = QImage(rgb.data, ancho, alto, 3 * ancho, QImage.Format_RGB888)
    return QPixmap.fromImage(qimg.copy()).scaled(
        lado, lado, Qt.KeepAspectRatio, Qt.SmoothTransformation
    )


class ModernMangoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MangoGuard AI - Detección Poscosecha de Fitopatógenos")
        self.resize(1260, 780)
        self.setStyleSheet(MODERN_QSS)

        # Estado compartido del proyecto (`core/imagen.py`)
        self.estado = core_imagen.EstadoImagen()
        self.vista_color_idx = 0  # 0: preprocesada/original, 1: HSV, 2: YCrCb
        self.setup_ui()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(18)

        # Encabezado
        header_layout = QHBoxLayout()
        title_box = QVBoxLayout()
        lbl_title = QLabel("MANGO PATHO-VISION AI")
        lbl_title.setObjectName("HeaderTitle")
        lbl_sub = QLabel(
            "Sistema de inspección no destructiva de fitopatógenos poscosecha (GrabCut + CNN)"
        )
        lbl_sub.setObjectName("HeaderSubtitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        btn_load = QPushButton("Cargar Muestra de Mango")
        btn_load.setProperty("class", "PrimaryButton")
        btn_load.clicked.connect(self.cargar_imagen)
        header_layout.addWidget(btn_load)

        main_layout.addLayout(header_layout)

        # Contenido Central
        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        # Panel Izquierdo: Visores
        viewers_frame = QFrame()
        viewers_frame.setProperty("class", "ModernCard")
        v_box = QVBoxLayout(viewers_frame)

        lbl_viewers_title = QLabel("INSPECCIÓN VISUAL PDI")
        lbl_viewers_title.setStyleSheet("font-weight: 700; color: #94a3b8; font-size: 11px;")
        v_box.addWidget(lbl_viewers_title)

        canvas_row = QHBoxLayout()

        c1_box = QVBoxLayout()
        self.lbl_orig_title = QLabel("Muestra Original")
        c1_box.addWidget(self.lbl_orig_title)
        self.canvas_orig = QLabel("Selecciona una muestra...")
        self.canvas_orig.setObjectName("ImageCanvas")
        self.canvas_orig.setAlignment(Qt.AlignCenter)
        self.canvas_orig.setFixedSize(380, 380)
        c1_box.addWidget(self.canvas_orig)
        canvas_row.addLayout(c1_box)

        c2_box = QVBoxLayout()
        self.lbl_proc_title = QLabel("Segmentación / Preprocesado")
        c2_box.addWidget(self.lbl_proc_title)
        self.canvas_proc = QLabel("Procesamiento PDI")
        self.canvas_proc.setObjectName("ImageCanvas")
        self.canvas_proc.setAlignment(Qt.AlignCenter)
        self.canvas_proc.setFixedSize(380, 380)
        c2_box.addWidget(self.canvas_proc)
        canvas_row.addLayout(c2_box)

        v_box.addLayout(canvas_row)

        tools_row = QHBoxLayout()

        self.btn_modelo = QPushButton("Modelo: GRABCUT")
        self.btn_modelo.setProperty("class", "SecondaryButton")
        self.btn_modelo.setEnabled(False)
        self.btn_modelo.clicked.connect(self.alternar_modelo)
        tools_row.addWidget(self.btn_modelo)

        self.btn_grabcut = QPushButton("Quitar Fondo")
        self.btn_grabcut.setProperty("class", "SecondaryButton")
        self.btn_grabcut.setEnabled(False)
        self.btn_grabcut.clicked.connect(self.ejecutar_segmentacion)
        tools_row.addWidget(self.btn_grabcut)

        self.btn_color = QPushButton("Espacio: RGB / HSV / YCrCb")
        self.btn_color.setProperty("class", "SecondaryButton")
        self.btn_color.setEnabled(False)
        self.btn_color.clicked.connect(self.ejecutar_analisis_color)
        tools_row.addWidget(self.btn_color)

        v_box.addLayout(tools_row)
        content_layout.addWidget(viewers_frame, stretch=3)

        # Panel Derecho: Diagnóstico CNN
        diag_frame = QFrame()
        diag_frame.setProperty("class", "ModernCard")
        diag_box = QVBoxLayout(diag_frame)

        lbl_diag_title = QLabel("DIAGNÓSTICO FITOPATOLÓGICO")
        lbl_diag_title.setStyleSheet("font-weight: 700; color: #94a3b8; font-size: 11px;")
        diag_box.addWidget(lbl_diag_title)

        metrics_row = QHBoxLayout()
        self.badge_status = MetricBadge("Diagnóstico Predominante", "En espera...")
        self.badge_confidence = MetricBadge("Confianza General", "0.0%")
        metrics_row.addWidget(self.badge_status)
        metrics_row.addWidget(self.badge_confidence)
        diag_box.addLayout(metrics_row)

        diag_box.addWidget(QLabel("Distribución de Probabilidad:"))
        self.prob_bars = {}
        clases = ["Sana", "Moho negro", "Pudrición peduncular", "Alternaria", "Antracnosis"]
        for c in clases:
            bar = DiseaseProbBar(c)
            self.prob_bars[c] = bar
            diag_box.addWidget(bar)

        diag_box.addStretch()

        self.btn_hold = ModernHoldButton(
            idle_text="Mantener presionado para clasificar (CNN)",
            done_text="¡Inferencia Completada!",
            hold_time_ms=1200,
            release_time_ms=160,
        )
        self.btn_hold.hold_completed.connect(self.ejecutar_clasificacion)
        diag_box.addWidget(self.btn_hold)

        content_layout.addWidget(diag_frame, stretch=2)
        main_layout.addLayout(content_layout)

    # --- ACCIONES CONECTADAS A `core/` ---

    def cargar_imagen(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Mango", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)"
        )
        if not file_path:
            return
        try:
            # Usa `core.imagen.cargar_imagen` (soporta tildes en rutas de Windows)
            self.estado.original = core_imagen.cargar_imagen(file_path)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo abrir la imagen:\n{e}")
            return

        self.estado.ruta = file_path
        self.estado.preprocesada = None
        self.estado.mascara = None
        self.vista_color_idx = 0

        nombre = os.path.basename(file_path)
        self.lbl_orig_title.setText(f"Muestra Original ({nombre})")
        self.lbl_proc_title.setText("Segmentación / Preprocesado")

        pix = _numpy_a_pixmap(self.estado.original)
        self.canvas_orig.setPixmap(pix)
        self.canvas_proc.setPixmap(pix)

        self.btn_modelo.setEnabled(True)
        self.btn_grabcut.setEnabled(True)
        self.btn_grabcut.setText("Quitar Fondo")
        self.btn_color.setEnabled(True)

    def alternar_modelo(self):
        self.estado.modelo = "otsu" if self.estado.modelo == "grabcut" else "grabcut"
        self.btn_modelo.setText(f"Modelo: {self.estado.modelo.upper()}")
        if self.estado.preprocesada is not None:
            self.ejecutar_segmentacion(forzar=True)

    def ejecutar_segmentacion(self, forzar: bool = False):
        if self.estado.original is None:
            return

        if self.estado.preprocesada is None or forzar:
            # Llama directamente a `core.segmentacion.segmentar` del equipo
            self.estado.mascara = segmentacion.segmentar(
                self.estado.original, self.estado.modelo
            )
            pre = self.estado.original.copy()
            pre[self.estado.mascara == 0] = 0
            self.estado.preprocesada = pre

            self.canvas_proc.setPixmap(_numpy_a_pixmap(self.estado.preprocesada))
            self.lbl_proc_title.setText(f"Fondo removido ({self.estado.modelo.upper()})")
            self.btn_grabcut.setText("Restaurar Original")
        else:
            self.estado.preprocesada = None
            self.estado.mascara = None
            self.canvas_proc.setPixmap(_numpy_a_pixmap(self.estado.original))
            self.lbl_proc_title.setText("Segmentación / Preprocesado")
            self.btn_grabcut.setText("Quitar Fondo")

    def ejecutar_analisis_color(self):
        if self.estado.original is None:
            return

        base = (
            self.estado.preprocesada
            if self.estado.preprocesada is not None
            else self.estado.original
        )
        self.vista_color_idx = (self.vista_color_idx + 1) % 3

        if self.vista_color_idx == 0:
            vista = base
            etiqueta = "Espacio: RGB"
        elif self.vista_color_idx == 1:
            vista = cv2.cvtColor(base, cv2.COLOR_RGB2HSV)
            etiqueta = "Espacio: HSV"
        else:
            vista = cv2.cvtColor(base, cv2.COLOR_RGB2YCrCb)
            etiqueta = "Espacio: YCrCb"

        self.lbl_proc_title.setText(etiqueta)
        self.canvas_proc.setPixmap(_numpy_a_pixmap(vista))
    """
    def ejecutar_clasificacion(self):
        if self.estado.original is None:
            QMessageBox.information(self, "Aviso", "Primero carga una muestra de mango.")
            return

        # Simulación visual hasta que entrenen el modelo CNN del Reto 2
        demo_probs = {
            "Sana": 0.04,
            "Moho negro": 0.02,
            "Pudrición peduncular": 0.11,
            "Alternaria": 0.08,
            "Antracnosis": 0.75,
        }
        for c, p in demo_probs.items():
            self.prob_bars[c].set_probability(p)

        self.badge_status.update_value("Antracnosis", DISEASE_COLORS["Antracnosis"])
        self.badge_confidence.update_value("75.0%", DISEASE_COLORS["Antracnosis"])
    """
    def ejecutar_clasificacion(self):
        if self.estado.original is None:
            QMessageBox.information(self, "Aviso", "Primero carga una muestra de mango.")
            return

        # Prioriza la imagen segmentada (sin fondo) si ya se ejecutó GrabCut/OTSU
        imagen_entrada = (
            self.estado.preprocesada
            if self.estado.preprocesada is not None
            else self.estado.original
        )

        try:
            probs = predecir_enfermedad(imagen_entrada)
        except FileNotFoundError as e:
            QMessageBox.warning(self, "Modelo no encontrado", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Error de inferencia", f"Fallo al clasificar:\n{e}")
            return

        # Actualizar las barras dinámicamente
        for clase, prob in probs.items():
            if clase in self.prob_bars:
                self.prob_bars[clase].set_probability(prob)

        # Obtener la clase ganadora y su confianza
        clase_top = max(probs, key=probs.get)
        confianza_top = probs[clase_top] * 100

        color_diag = DISEASE_COLORS.get(clase_top, "#38bdf8")
        self.badge_status.update_value(clase_top, color_diag)
        self.badge_confidence.update_value(f"{confianza_top:.1f}%", color_diag)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ModernMangoApp()
    window.show()
    sys.exit(app.exec())