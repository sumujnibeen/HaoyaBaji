import cv2
import mediapipe as mp
import pyautogui
import time
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "face_landmarker.task"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Face Landmarker model not found: {MODEL_PATH}"
    )

# Camera
cam = cv2.VideoCapture(0)

if not cam.isOpened():
    raise RuntimeError("Could not open webcam.")

# MediaPipe Face Landmarker
BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = FaceLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(MODEL_PATH)
    ),
    running_mode=RunningMode.VIDEO,
    num_faces=1,
    output_face_blendshapes=False,
    output_facial_transformation_matrixes=False
)

screen_w, screen_h = pyautogui.size()

# Blink detection settings
BLINK_THRESHOLD = 0.004
CLICK_COOLDOWN = 1.0

last_click_time = 0
start_time = time.monotonic()
last_timestamp_ms = -1

try:
    with FaceLandmarker.create_from_options(options) as face_mesh:

        while True:
            success, frame = cam.read()

            if not success:
                print("Failed to read camera frame.")
                break

            # Mirror camera
            frame = cv2.flip(frame, 1)

            frame_h, frame_w, _ = frame.shape

            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            # Video timestamp in milliseconds
            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            timestamp_ms = max(
                timestamp_ms,
                last_timestamp_ms + 1
            )

            last_timestamp_ms = timestamp_ms

            # Detect face landmarks
            output = face_mesh.detect_for_video(
                mp_image,
                timestamp_ms
            )

            if output.face_landmarks:
                landmarks = output.face_landmarks[0]

                # Iris landmarks
                for idx in range(474, 478):
                    landmark = landmarks[idx]

                    x = int(landmark.x * frame_w)
                    y = int(landmark.y * frame_h)

                    cv2.circle(
                        frame,
                        (x, y),
                        3,
                        (0, 255, 0),
                        -1
                    )

                # Move cursor using iris landmark 475
                iris = landmarks[475]

                screen_x = int(iris.x * screen_w)
                screen_y = int(iris.y * screen_h)

                screen_x = max(
                    0, min(screen_x, screen_w - 1)
                )

                screen_y = max(
                    0, min(screen_y, screen_h - 1)
                )

                pyautogui.moveTo(
                    screen_x,
                    screen_y,
                    duration=0
                )

                # Eye landmarks
                upper_eye = landmarks[159]
                lower_eye = landmarks[145]

                for landmark in [upper_eye, lower_eye]:
                    x = int(landmark.x * frame_w)
                    y = int(landmark.y * frame_h)

                    cv2.circle(
                        frame,
                        (x, y),
                        3,
                        (0, 255, 255),
                        -1
                    )

                # Blink detection
                eye_difference = (
                    lower_eye.y - upper_eye.y
                )

                current_time = time.monotonic()

                if (
                    eye_difference < BLINK_THRESHOLD
                    and current_time - last_click_time
                    > CLICK_COOLDOWN
                ):
                    pyautogui.click()
                    last_click_time = current_time

                cv2.putText(
                    frame,
                    "Face Detected",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            else:
                cv2.putText(
                    frame,
                    "No Face Detected",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            cv2.imshow("Eye Controlled Mouse", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:
    cam.release()
    cv2.destroyAllWindows()