import cv2
from PySide6.QtWidgets import QComboBox

class CameraSelector(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.refresh_devices()

    def refresh_devices(self):
        self.clear()
        found = []
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                found.append(i)
            cap.release()
        if not found:
            self.addItem("No camera detected", 0)
        else:
            for i in found:
                self.addItem(f"Camera {i}", i)
