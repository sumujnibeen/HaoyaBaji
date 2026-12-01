import cv2
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout


class CameraWorker(QThread):
    frame_ready = Signal(QImage)
    camera_state = Signal(bool, str)

    def __init__(self, camera_index=0, parent=None):
        super().__init__(parent)
        self.camera_index = camera_index
        self._running = True

    def set_camera_index(self, index):
        self.camera_index = index

    def stop(self):
        self._running = False
        self.wait(1500)

    def run(self):
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.camera_state.emit(False, f"Could not open camera {self.camera_index}")
            cap.release()
            return

        self.camera_state.emit(True, f"Camera {self.camera_index} connected")
        while self._running:
            ok, frame = cap.read()
            if not ok:
                self.camera_state.emit(False, "Camera frame unavailable")
                self.msleep(100)
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            image = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
            self.frame_ready.emit(image)
            self.msleep(15)

        cap.release()
        self.camera_state.emit(False, "Camera stopped")


class CameraPreview(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("previewFrame")
        self.setMinimumSize(420, 280)
        self._last_image = None

        self.image_label = QLabel("Starting camera preview…")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(360, 240)
        self.image_label.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.image_label)

        self.worker = CameraWorker()
        self.worker.frame_ready.connect(self.show_frame)
        self.worker.start()

    def show_frame(self, image):
        self._last_image = image
        pixmap = QPixmap.fromImage(image)
        self.image_label.setPixmap(
            pixmap.scaled(
                self.image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._last_image is not None:
            self.show_frame(self._last_image)

    def change_camera(self, index):
        # Restart the worker safely with the selected camera index.
        self.worker.stop()
        self.worker = CameraWorker(index, self)
        self.worker.frame_ready.connect(self.show_frame)
        self.worker.camera_state.connect(self.camera_state_changed)
        self.worker.start()

    def camera_state_changed(self, available, message):
        if not available and self._last_image is None:
            self.image_label.setText(message)

    def close_camera(self):
        if self.worker.isRunning():
            self.worker.stop()
