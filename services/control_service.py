import math
import os
import time

import cv2
import mediapipe as mp
import pyautogui
from PySide6.QtCore import QThread, Signal

from config.settings import (
    MODEL_PATH, FACE_MODEL_PATH, DEFAULT_CAMERA_INDEX,
    SWITCH_HOLD_SECONDS, SWITCH_GRACE_SECONDS, SWITCH_REARM_SECONDS, SWITCH_STILL_TOLERANCE,
    HAND_SMOOTHING, EYE_SMOOTHING, EYE_EDGE_MARGIN, SHOW_MODE_OVERLAY,
)
from controllers.mouse_controller import MouseController
from core.mode_manager import ModeManager
from modules.eye_module import EyeModule
from modules.hand_module import HandModule
from processors.eye_processor import EyeProcessor

# BGR colors (brand palette)
_CONNECTION = (251, 123, 21)   # #157BFB
_POINT = (255, 179, 102)       # #66B3FF
_ACTIVE = (190, 82, 10)        # #0A52BE

_HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
]


class ControlService(QThread):
    """Camera loop: hand tracking always, eye tracking only in EYE mode.

    HAND mode: index fingertip moves the cursor, pinches click/drag.
    EYE mode:  eyes move the cursor, pinches still click/drag, hand does not move it.
    Thumb + index held up (others folded), hand still, for 3 s switches between the two.
    """

    frame_ready = Signal(object, object)   # BGR frame, status dict
    error_occurred = Signal(str)
    control_stopped = Signal()             # session ended by the corner fail-safe

    def __init__(self, camera_index=DEFAULT_CAMERA_INDEX):
        super().__init__()
        self.camera_index = camera_index
        self.running = False
        self.control_enabled = False
        self.show_landmarks = True

        self.hand = HandModule()
        self.eye = None                      # created in run() (loads the face model)
        self.eye_processor = EyeProcessor()
        self.mouse = MouseController(smoothing=HAND_SMOOTHING)
        self.modes = ModeManager(SWITCH_HOLD_SECONDS, SWITCH_GRACE_SECONDS, SWITCH_REARM_SECONDS)

        self._pose_anchor = None            # index-tip position when the switch pose started
        self._start = time.monotonic()
        self._last_ts = -1

    # ---------------------------------------------------------------- control
    def set_control_enabled(self, enabled):
        self.control_enabled = bool(enabled)
        self.modes.reset()                   # every session starts in HAND mode
        self.mouse.set_enabled(enabled)

    def set_landmarks_enabled(self, enabled):
        self.show_landmarks = bool(enabled)

    def stop(self):
        """End everything: stop control, release the camera, finish the thread."""
        self.running = False
        self.control_enabled = False
        self.mouse.set_enabled(False)
        self.wait(5000)

    # ------------------------------------------------------------------- loop
    def _timestamp_ms(self):
        ts = int((time.monotonic() - self._start) * 1000)
        self._last_ts = max(ts, self._last_ts + 1)
        return self._last_ts

    def run(self):
        if not os.path.exists(MODEL_PATH):
            self.error_occurred.emit(
                f"Hand model not found: {MODEL_PATH}\nPlace hand_landmarker.task inside the models folder."
            )
            return

        try:
            self.eye = EyeModule(FACE_MODEL_PATH)
        except Exception as exc:             # hand control still works without it
            self.eye = None
            self.error_occurred.emit(f"Eye control unavailable: {exc}")

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.55,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.error_occurred.emit(f"Could not open camera index {self.camera_index}.")
            if self.eye:
                self.eye.close()
            return

        self.running = True
        try:
            with mp.tasks.vision.HandLandmarker.create_from_options(options) as landmarker:
                while self.running:
                    ok, frame = cap.read()
                    if not ok:
                        self.msleep(15)
                        continue

                    frame = cv2.flip(frame, 1)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                    result = landmarker.detect_for_video(mp_image, self._timestamp_ms())

                    hand = self.hand.process(result.hand_landmarks[0]) if result.hand_landmarks else None

                    eye_data = None
                    if self.control_enabled and self.modes.is_eye and self.eye:
                        # Smaller frame = faster face model = higher fps, which keeps the
                        # switch gesture reliable. Landmarks are normalized, so nothing else changes.
                        fh, fw = frame.shape[:2]
                        small = cv2.resize(frame, (320, max(1, int(320 * fh / fw)))) if fw > 320 else frame
                        eye_data = self.eye.process_frame(small, self._timestamp_ms())

                    try:
                        self._control_step(hand, eye_data)
                    except pyautogui.FailSafeException:
                        self.set_control_enabled(False)
                        self.control_stopped.emit()

                    self._draw(frame, hand, eye_data)
                    self.frame_ready.emit(frame, {"hand": hand is not None, "mode": self.modes.mode.value})
                    self.msleep(1)
        except Exception as exc:
            self.error_occurred.emit(str(exc))
        finally:
            cap.release()
            if self.eye:
                self.eye.close()
            self.mouse.release_all()
            self.running = False

    # ---------------------------------------------------------------- control
    def _control_step(self, hand, eye_data):
        if not self.control_enabled:
            return

        if self.modes.update(self._switch_pose_held(hand)):
            self.mouse.left_release()        # never carry a held button across a switch

        # ---- cursor movement: exactly one source per mode
        if self.modes.is_eye:
            if eye_data is not None:
                cursor = self.eye_processor.process(eye_data)["cursor"]
                if cursor is not None:
                    self.mouse.move(*cursor, smoothing=EYE_SMOOTHING, edge_margin=EYE_EDGE_MARGIN)
        elif hand:
            self.mouse.move(*hand["cursor"])

        # ---- clicks: always by hand, in both modes
        if hand:
            if hand["left_started"]:
                self.mouse.left_press()
            if hand["left_ended"]:
                self.mouse.left_release()
            if hand["right_started"]:
                self.mouse.right_click()
        elif self.modes.is_eye:
            self.mouse.left_release()        # hand lost: let go, keep eye smoothing state
        else:
            self.mouse.release_all()         # hand lost: let go and re-seed on return

    def _switch_pose_held(self, hand):
        """True while the switch pose is shown AND the hand stays still; moving restarts the hold."""
        if not (hand and hand["switch_pose"]):
            self._pose_anchor = None
            return False
        cursor = hand["cursor"]
        if self._pose_anchor is None:
            self._pose_anchor = cursor
            return True
        if math.hypot(cursor[0] - self._pose_anchor[0], cursor[1] - self._pose_anchor[1]) > SWITCH_STILL_TOLERANCE:
            self._pose_anchor = cursor
            self.modes.cancel_hold()
            return True                      # a fresh hold starts from the new position
        return True

    # ---------------------------------------------------------------- drawing
    def _draw(self, frame, hand, eye_data):
        if self.show_landmarks:
            if hand:
                self._draw_hand(frame, hand)
            if eye_data and eye_data.get("detected"):
                self._draw_eye(frame, eye_data)

        if SHOW_MODE_OVERLAY and self.control_enabled:
            label = "EYE" if self.modes.is_eye else "HAND"
            cv2.putText(frame, label, (16, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 5, cv2.LINE_AA)
            cv2.putText(frame, label, (16, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, _ACTIVE, 2, cv2.LINE_AA)
            progress = self.modes.hold_progress          # switch-gesture hold bar
            if progress > 0:
                cv2.rectangle(frame, (16, 46), (136, 54), (255, 255, 255), -1)
                cv2.rectangle(frame, (16, 46), (16 + int(120 * progress), 54), _CONNECTION, -1)

    def _draw_hand(self, frame, hand):
        h, w = frame.shape[:2]
        pts = [(int(x * w), int(y * h)) for x, y in hand["points"]]
        pinching = hand["left_active"] or hand["right_active"]
        for a, b in _HAND_CONNECTIONS:
            cv2.line(frame, pts[a], pts[b], _ACTIVE if pinching else _CONNECTION, 2, cv2.LINE_AA)
        for i, p in enumerate(pts):
            color = _ACTIVE if i in (4, 16, 20) and pinching else _POINT
            cv2.circle(frame, p, 4 if i in (4, 8, 16, 20) else 2, color, -1, cv2.LINE_AA)

    def _draw_eye(self, frame, eye_data):
        h, w = frame.shape[:2]

        def px(p):
            return int(p["x"] * w), int(p["y"] * h)

        for key in ("left_iris", "right_iris"):
            if eye_data.get(key):
                cv2.circle(frame, px(eye_data[key]), 4, _ACTIVE, -1, cv2.LINE_AA)
        for key in ("left_eye", "right_eye"):
            eye = eye_data.get(key)
            if eye:
                for lid in ("upper_lid", "lower_lid"):
                    cv2.circle(frame, px(eye[lid]), 2, _POINT, -1, cv2.LINE_AA)
