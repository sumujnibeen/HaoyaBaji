from PySide6.QtWidgets import QComboBox

METHODS = ["Hand", "Eye", "Body", "Head", "Hand + Eye", "Eye + Head", "Body + Hand", "Hand + Eye + Head"]

class MethodSelector(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.addItems(METHODS)
