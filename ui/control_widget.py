from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QWidget


class ControlWidget(QWidget):
    """Points show/hide toggle and Start Session button."""

    start_requested = Signal()
    points_toggled = Signal(bool)   # True = points visible

    def __init__(self, parent=None):
        super().__init__(parent)
        self.points_button = QPushButton("Hide Points")
        self.points_button.setCheckable(True)
        self.points_button.setChecked(True)   # checked = points visible

        self.start_button = QPushButton("Start Session")
        self.start_button.setObjectName("primary")
        self.points_button.setMinimumWidth(130)
        self.start_button.setMinimumWidth(170)

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)
        row.addStretch()
        row.addWidget(self.points_button)
        row.addWidget(self.start_button)
        row.addStretch()

        self.points_button.toggled.connect(self._on_points_toggled)
        self.start_button.clicked.connect(self.start_requested.emit)

    def _on_points_toggled(self, visible):
        self.points_button.setText("Hide Points" if visible else "Show Points")
        self.points_toggled.emit(visible)

    def set_running(self, running):
        self.start_button.setEnabled(not running)
        self.start_button.setText("Session Running" if running else "Start Session")
