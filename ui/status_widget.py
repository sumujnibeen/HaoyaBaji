from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

class StatusWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dot = QLabel("●")
        self.dot.setObjectName("statusDot")
        self.text = QLabel("Waiting for camera…")
        self.text.setObjectName("statusText")
        self.text.setWordWrap(True)
        row = QHBoxLayout(self)
        row.setContentsMargins(2, 0, 2, 0)
        row.addWidget(self.dot)
        row.addWidget(self.text, 1)

    def set_status(self, found, control, message):
        self.dot.setText("●")
        self.text.setText(message + ("  •  Control active" if control else "  •  Preview only"))
        self.dot.setStyleSheet("color: #72E6C2;" if found else "color: #E7B75A;")
