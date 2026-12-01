import cv2
import mediapipe as mp
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "pose_landmarker.task"


class BodyModule:
    """
    Extract all 33 MediaPipe Pose landmarks.

    Input:
        BGR camera frame
        Increasing timestamp in milliseconds

    Output:
        Pose landmarks and common body-part positions.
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
            "landmarks": None,
            "body_parts": {}
        }

    @staticmethod
    def _convert_point(point):
        return {
            "x": float(point.x),
            "y": float(point.y),
            "z": float(point.z),
            "visibility": float(point.visibility)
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

            converted = [
                self._convert_point(point)
                for point in landmarks
            ]

            data["landmarks"] = converted
            data["detected"] = True

            # MediaPipe Pose landmark indices.
            body_indices = {
                "nose": 0,
                "left_shoulder": 11,
                "right_shoulder": 12,
                "left_elbow": 13,
                "right_elbow": 14,
                "left_wrist": 15,
                "right_wrist": 16,
                "left_hip": 23,
                "right_hip": 24,
                "left_knee": 25,
                "right_knee": 26,
                "left_ankle": 27,
                "right_ankle": 28,
                "left_heel": 29,
                "right_heel": 30,
                "left_foot_index": 31,
                "right_foot_index": 32
            }

            data["body_parts"] = {
                name: converted[index]
                for name, index in body_indices.items()
            }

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