from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox, QVBoxLayout, QWidget

from config.settings import APP_NAME, DEFAULT_CAMERA_INDEX, LOGO_PATH
from services.control_service import ControlService
from ui.control_widget import ControlWidget
from ui.preview_widget import PreviewWidget
from ui.themes.theme_loader import load_theme


class MainWindow(QMainWindow):
    """Logo, name, camera preview (points on/off) and Start Session. Closing the window ends everything."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(560, 600)
        self.resize(700, 740)
        self.setStyleSheet(load_theme("light"))

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 18, 28, 22)
        root.setSpacing(10)

        self.logo = QLabel()
        self.logo.setObjectName("logo")
        self.logo.setAlignment(Qt.AlignCenter)
        pixmap = QPixmap(LOGO_PATH) if Path(LOGO_PATH).exists() else QPixmap()
        if not pixmap.isNull():
            self.logo.setPixmap(pixmap.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.setWindowIcon(QIcon(pixmap))
        else:
            self.logo.setText("◉")
            self.logo.setStyleSheet("font-size: 30pt; color: #157BFB;")
        root.addWidget(self.logo)

        brand = QLabel(APP_NAME)
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignCenter)
        root.addWidget(brand)

        self.preview = PreviewWidget()
        root.addWidget(self.preview, 1)

        self.controls = ControlWidget()
        root.addWidget(self.controls)
        self.controls.start_requested.connect(self.start_session)
        self.controls.points_toggled.connect(self._set_points)

        self.service = ControlService(DEFAULT_CAMERA_INDEX)
        self.service.frame_ready.connect(self.on_frame)
        self.service.error_occurred.connect(self.show_error)
        self.service.control_stopped.connect(lambda: self.controls.set_running(False))
        self.service.start()

    def on_frame(self, frame, status):
        self.preview.set_frame(frame)

    def start_session(self):
        self.service.set_control_enabled(True)
        self.controls.set_running(True)

    def _set_points(self, visible):
        self.service.set_landmarks_enabled(visible)

    def show_error(self, message):
        QMessageBox.warning(self, APP_NAME, message)

    def closeEvent(self, event):
        # Window closed = session over: stop control, release camera, end the thread.
        self.service.stop()
        super().closeEvent(event)
