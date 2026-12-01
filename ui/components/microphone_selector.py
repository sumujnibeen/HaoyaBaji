from PySide6.QtWidgets import QComboBox

class MicrophoneSelector(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Microphone selection is a UI preference until voice features are implemented.
        self.addItem("Default microphone", "default")
        self.addItem("Microphone support coming later", "placeholder")
