from PySide6.QtWidgets import QCheckBox

class ThemeSwitch(QCheckBox):
    def __init__(self, parent=None):
        super().__init__("Dark theme", parent)
