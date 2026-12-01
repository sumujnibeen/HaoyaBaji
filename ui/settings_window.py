from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QFrame, QTextBrowser, QFormLayout, QMessageBox)
from ui.components.method_selector import MethodSelector
from ui.components.camera_selector import CameraSelector
from ui.components.microphone_selector import MicrophoneSelector
from ui.components.theme_switch import ThemeSwitch

RULES = {
    "Hand": "Move the index fingertip to move the cursor. Hold thumb + little finger together to press and hold the left mouse button. Move while holding to drag, then release the gesture to release the button. Thumb + ring finger triggers right-click.",
    "Eye": "Eye tracking is planned but is not connected yet.",
    "Body": "Body tracking is planned but is not connected yet.",
    "Head": "Head tracking is planned but is not connected yet.",
    "Hand + Eye": "Combined hand and eye control is planned. Hand is currently the only implemented control backend.",
    "Eye + Head": "Combined eye and head control is planned but is not connected yet.",
    "Body + Hand": "Combined body and hand control is planned but is not connected yet.",
    "Hand + Eye + Head": "Combined hand, eye and head control is planned but is not connected yet."
}

class SettingsWindow(QDialog):
    settings_changed = Signal(dict)

    def __init__(self, current, parent=None):
        super().__init__(parent)
        self.setWindowTitle("HaoyaBaji Settings")
        self.setMinimumSize(580, 590)
        self.current = dict(current)
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 22)
        root.setSpacing(14)

        title = QLabel("Settings")
        title.setStyleSheet("font-size: 20pt; font-weight: 700;")
        subtitle = QLabel("Choose how HaoyaBaji should interact with your PC.")
        subtitle.setObjectName("subtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        form = QFormLayout()
        form.setVerticalSpacing(12)
        self.method = MethodSelector()
        self.camera = CameraSelector()
        self.microphone = MicrophoneSelector()
        self.method.setCurrentText(self.current.get("method", "Hand"))
        idx = self.camera.findData(self.current.get("camera_index", 0))
        if idx >= 0: self.camera.setCurrentIndex(idx)
        form.addRow("Method", self.method)
        form.addRow("Microphone", self.microphone)
        form.addRow("Camera", self.camera)
        root.addLayout(form)

        divider = QFrame()
        divider.setObjectName("divider")
        root.addWidget(divider)

        rules_title = QLabel("Rules for the method")
        rules_title.setStyleSheet("font-weight: 600; font-size: 12pt;")
        root.addWidget(rules_title)
        self.rules = QTextBrowser()
        self.rules.setMinimumHeight(150)
        self.rules.setPlainText(RULES[self.method.currentText()])
        root.addWidget(self.rules, 1)
        self.method.currentTextChanged.connect(lambda name: self.rules.setPlainText(RULES.get(name, "")))

        self.theme = ThemeSwitch()
        self.theme.setChecked(self.current.get("theme", "light") == "dark")
        root.addWidget(self.theme)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        apply = QPushButton("Apply")
        apply.setObjectName("primary")
        buttons.addWidget(cancel)
        buttons.addWidget(apply)
        root.addLayout(buttons)
        cancel.clicked.connect(self.reject)
        apply.clicked.connect(self._apply)

    def _apply(self):
        data = {
            "method": self.method.currentText(),
            "camera_index": self.camera.currentData() if isinstance(self.camera.currentData(), int) else 0,
            "microphone": self.microphone.currentData(),
            "theme": "dark" if self.theme.isChecked() else "light",
        }
        if data["method"] != "Hand":
            QMessageBox.information(self, "Method not implemented yet",
                "The UI supports this method selection, but its tracking backend is not implemented yet. Hand is currently functional.")
        self.settings_changed.emit(data)
        self.accept()
