import cv2
import mediapipe as mp
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "face_landmarker.task"


class EyeModule:
    def __init__(self, model_path=None):
        self.model_path = Path(model_path or MODEL_PATH)

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Face Landmarker model not found: {self.model_path}"
            )

        self._last_timestamp_ms = -1

        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(self.model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_faces=1,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False
        )

        self.detector = (
            mp.tasks.vision.FaceLandmarker.create_from_options(options)
        )

        self.data = self._empty_data()

    @staticmethod
    def _empty_data():
        return {
            "detected": False,
            "landmarks": None,
            "left_eye": None,
            "right_eye": None,
            "left_iris": None,
            "right_iris": None
        }

    @staticmethod
    def _point(landmark):
        return {
            "x": float(landmark.x),
            "y": float(landmark.y),
            "z": float(landmark.z)
        }

    @staticmethod
    def _iris_center(landmarks, indices):
        points = [landmarks[index] for index in indices]

        return {
            "x": sum(p.x for p in points) / len(points),
            "y": sum(p.y for p in points) / len(points),
            "z": sum(p.z for p in points) / len(points)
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

        if result.face_landmarks:
            landmarks = result.face_landmarks[0]

            data["detected"] = True

            data["landmarks"] = [
                self._point(point)
                for point in landmarks
            ]

            # Eye landmarks: corners, upper eyelid and lower eyelid.
            data["left_eye"] = {
                "outer_corner": self._point(landmarks[33]),
                "inner_corner": self._point(landmarks[133]),
                "upper_lid": self._point(landmarks[159]),
                "lower_lid": self._point(landmarks[145])
            }

            data["right_eye"] = {
                "outer_corner": self._point(landmarks[362]),
                "inner_corner": self._point(landmarks[263]),
                "upper_lid": self._point(landmarks[386]),
                "lower_lid": self._point(landmarks[374])
            }

            # MediaPipe Face Landmarker iris indices.
            if len(landmarks) >= 478:
                data["right_iris"] = self._iris_center(
                    landmarks, range(468, 473)
                )

                data["left_iris"] = self._iris_center(
                    landmarks, range(473, 478)
                )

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