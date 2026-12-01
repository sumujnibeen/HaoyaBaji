import cv2
import mediapipe as mp
import pyautogui
import time
import math
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "hand_landmarker.task"

# Check model file
if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Hand Landmarker model not found: {MODEL_PATH}"
    )

# Camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam.")

# MediaPipe Tasks API
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(MODEL_PATH)
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)

# Screen dimensions
screen_width, screen_height = pyautogui.size()

# Timing
start_time = time.monotonic()
last_timestamp_ms = -1
last_click_time = 0

# Mouse settings
CLICK_COOLDOWN = 0.8
CLICK_DISTANCE = 0.035

# Hand landmark connections
connections = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

try:
    with HandLandmarker.create_from_options(options) as detector:

        while True:
            success, frame = cap.read()

            if not success:
                print("Failed to read camera frame.")
                break

            # Mirror camera
            frame = cv2.flip(frame, 1)

            frame_height, frame_width, _ = frame.shape

            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            # Create MediaPipe image
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            # Generate video timestamp
            timestamp_ms = int(
                (time.monotonic() - start_time) * 1000
            )

            timestamp_ms = max(
                timestamp_ms,
                last_timestamp_ms + 1
            )

            last_timestamp_ms = timestamp_ms

            # Detect hand landmarks
            result = detector.detect_for_video(
                mp_image,
                timestamp_ms
            )

            if result.hand_landmarks:

                landmarks = result.hand_landmarks[0]

                # Draw hand connections
                for start, end in connections:

                    p1 = landmarks[start]
                    p2 = landmarks[end]

                    x1 = int(p1.x * frame_width)
                    y1 = int(p1.y * frame_height)

                    x2 = int(p2.x * frame_width)
                    y2 = int(p2.y * frame_height)

                    cv2.line(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                # Index finger tip: landmark 8
                index_tip = landmarks[8]

                index_x = int(index_tip.x * frame_width)
                index_y = int(index_tip.y * frame_height)

                cv2.circle(
                    frame,
                    (index_x, index_y),
                    10,
                    (0, 255, 255),
                    -1
                )

                # Thumb tip: landmark 4
                thumb_tip = landmarks[4]

                thumb_x = int(thumb_tip.x * frame_width)
                thumb_y = int(thumb_tip.y * frame_height)

                cv2.circle(
                    frame,
                    (thumb_x, thumb_y),
                    10,
                    (255, 0, 255),
                    -1
                )

                # Move cursor using index finger
                screen_x = int(
                    (1 - index_tip.x) * screen_width
                )

                screen_y = int(
                    index_tip.y * screen_height
                )

                screen_x = max(
                    0,
                    min(screen_x, screen_width - 1)
                )

                screen_y = max(
                    0,
                    min(screen_y, screen_height - 1)
                )

                pyautogui.moveTo(
                    screen_x,
                    screen_y,
                    duration=0
                )

                # Calculate thumb-index distance
                distance = math.sqrt(
                    (index_tip.x - thumb_tip.x) ** 2
                    + (index_tip.y - thumb_tip.y) ** 2
                )

                current_time = time.monotonic()

                # Click when thumb and index finger touch
                if (
                    distance < CLICK_DISTANCE
                    and current_time - last_click_time
                    > CLICK_COOLDOWN
                ):
                    pyautogui.click()
                    last_click_time = current_time

                # Display pinch distance
                cv2.putText(
                    frame,
                    f"Pinch distance: {distance:.3f}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Hand Detected",
                    (20, 75),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            else:
                cv2.putText(
                    frame,
                    "No Hand Detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            # Show camera window
            cv2.imshow("Virtual Mouse", frame)

            # Press Q to exit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:
    cap.release()
    cv2.destroyAllWindows()