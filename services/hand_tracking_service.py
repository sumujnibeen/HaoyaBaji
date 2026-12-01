import os
import cv2
import mediapipe as mp
from PySide6.QtCore import QThread, Signal
from config.settings import MODEL_PATH, LANDMARK, LANDMARK_ACTIVE, LANDMARK_CONNECTION
from modules.hand_module import HandModule
from controllers.mouse_controller import MouseController

class HandTrackingService(QThread):
    frame_ready = Signal(object, object)  # BGR frame, status dictionary
    status_changed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, camera_index=0):
        super().__init__()
        self.camera_index = camera_index
        self.running = False
        self.control_enabled = False
        self.show_landmarks = True
        self.module = HandModule()
        self.mouse = MouseController()
        self.model_path = MODEL_PATH
        self._last_left_active = False
        self._last_right_active = False

    def set_camera_index(self, index):
        self.camera_index = int(index)

    def set_control_enabled(self, enabled):
        self.control_enabled = bool(enabled)
        self.mouse.set_enabled(enabled)
        if not enabled:
            self._last_left_active = False
            self._last_right_active = False

    def set_landmarks_enabled(self, enabled):
        self.show_landmarks = bool(enabled)

    def stop(self):
        self.running = False
        self.set_control_enabled(False)
        self.wait(1500)

    def run(self):
        if not os.path.exists(self.model_path):
            self.error_occurred.emit(
                f"Hand model not found: {self.model_path}\\nPlace hand_landmarker.task inside the models folder."
            )
            return
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.55,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.error_occurred.emit(f"Could not open camera index {self.camera_index}.")
            return
        self.running = True
        try:
            with HandLandmarker.create_from_options(options) as landmarker:
                while self.running:
                    ok, frame = cap.read()
                    if not ok:
                        self.msleep(15)
                        continue
                    frame = cv2.flip(frame, 1)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                    result = landmarker.detect_for_video(mp_image, int(self.elapsedTimer() if hasattr(self, "elapsedTimer") else cv2.getTickCount() / cv2.getTickFrequency() * 1000))
                    found = bool(result.hand_landmarks)
                    status = {"found": found, "control": self.control_enabled, "message": "Hand detected" if found else "Show your hand to the camera"}
                    if found:
                        landmarks = result.hand_landmarks[0]
                        data = self.module.process(landmarks)
                        if self.show_landmarks:
                            self._draw_landmarks(frame, data["points"], data["left_active"], data["right_active"])
                        if self.control_enabled:
                            self.mouse.move(*data["cursor"])
                            if data["left_started"]:
                                self.mouse.left_press()
                            if data["left_ended"]:
                                self.mouse.left_release()
                                # A completed hold is a drag/release, not a click.
                                # A short hold becomes a click on release only if no drag movement was made.
                            if data["right_started"]:
                                self.mouse.right_click()
                    else:
                        if self.control_enabled:
                            # Fail safe: if tracking is lost, release any held mouse button.
                            self.mouse.release_all()
                    self.frame_ready.emit(frame, status)
                    self.msleep(1)
        except Exception as exc:
            self.error_occurred.emit(str(exc))
        finally:
            cap.release()
            self.mouse.release_all()
            self.running = False

    def _draw_landmarks(self, frame, points, left_active, right_active):
        h, w = frame.shape[:2]
        pts = [(int(x*w), int(y*h)) for x, y in points]
        connections = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
                       (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
                       (13,17),(17,18),(18,19),(19,20),(0,17)]
        connection = (251, 123, 21)  # #157BFB
        point_color = (255, 179, 102)  # #66B3FF
        active = (190, 82, 10)         # #0A52BE
        for a,b in connections:
            cv2.line(frame, pts[a], pts[b], active if (left_active or right_active) else connection, 2, cv2.LINE_AA)
        for i, p in enumerate(pts):
            color = active if i in (4,16,20) and (left_active or right_active) else point_color
            cv2.circle(frame, p, 4 if i in (4,8,16,20) else 2, color, -1, cv2.LINE_AA)
