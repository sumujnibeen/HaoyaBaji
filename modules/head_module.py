import cv2
import mediapipe as mp
from pathlib import Path
import math


PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "pose_landmarker.task"


class HeadModule:
    """
    Extract head-related landmarks from MediaPipe Pose Landmarker.

    Input:
        BGR camera frame
        Increasing timestamp in milliseconds

    Output:
        Head landmarks, normalized position and approximate orientation.
    """

    def __init__(self, model_path=None):
        self.model_path = Path(model_path or MODEL_PATH)

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Pose Landmarker model not found: {self.model_path}"
            )

        self._last_timestamp_ms = -1

        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(self.model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_poses=1,
            output_segmentation_masks=False
        )

        self.detector = (
            mp.tasks.vision.PoseLandmarker.create_from_options(options)
        )

        self.data = self._empty_data()

    @staticmethod
    def _empty_data():
        return {
            "detected": False,
            "nose": None,
            "left_eye": None,
            "right_eye": None,
            "left_ear": None,
            "right_ear": None,
            "left_shoulder": None,
            "right_shoulder": None,
            "center": None,
            "orientation": None
        }

    @staticmethod
    def _point(landmark):
        return {
            "x": float(landmark.x),
            "y": float(landmark.y),
            "z": float(landmark.z),
            "visibility": float(landmark.visibility)
        }

    def process_frame(self, frame, timestamp_ms):
        if timestamp_ms <= self._last_timestamp_ms:
            raise ValueError(
                "timestamp_ms must increase for every processed frame."
            )

        self._last_timestamp_ms = timestamp_ms

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        result = self.detector.detect_for_video(
            mp_image,
            timestamp_ms
        )

        data = self._empty_data()

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]

            # MediaPipe Pose landmark indices.
            data["nose"] = self._point(landmarks[0])
            data["left_eye"] = self._point(landmarks[2])
            data["right_eye"] = self._point(landmarks[5])
            data["left_ear"] = self._point(landmarks[7])
            data["right_ear"] = self._point(landmarks[8])
            data["left_shoulder"] = self._point(landmarks[11])
            data["right_shoulder"] = self._point(landmarks[12])

            nose = landmarks[0]
            left_ear = landmarks[7]
            right_ear = landmarks[8]

            # Approximate head center.
            data["center"] = {
                "x": float((nose.x + left_ear.x + right_ear.x) / 3),
                "y": float((nose.y + left_ear.y + right_ear.y) / 3),
                "z": float((nose.z + left_ear.z + right_ear.z) / 3)
            }

            # Approximate 2D head roll from the ear line.
            dx = right_ear.x - left_ear.x
            dy = right_ear.y - left_ear.y

            roll = math.degrees(math.atan2(dy, dx))

            data["orientation"] = {
                "roll": float(roll)
            }

            data["detected"] = True

        self.data = data
        return data

    def get_data(self):
        return self.data

    def close(self):
        if self.detector is not None:
            self.detector.close()
            self.detector = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()