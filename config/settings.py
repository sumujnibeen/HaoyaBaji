from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

APP_NAME = "HaoyaBaji"
DEFAULT_CAMERA_INDEX = 0

# Absolute paths, so the app works no matter where `python main.py` is started from.
MODEL_PATH = str(BASE_DIR / "models" / "hand_landmarker.task")
FACE_MODEL_PATH = str(BASE_DIR / "models" / "face_landmarker.task")
LOGO_PATH = str(BASE_DIR / "images" / "logo.png")

# ---------------------------------------------------------------- mode switch
# Thumb + index up (middle, ring and little finger folded) switches HAND <-> EYE.
# The pose must be held still for SWITCH_HOLD_SECONDS.
SWITCH_HOLD_SECONDS = 3.0     # how long the pose must be held
SWITCH_GRACE_SECONDS = 0.5    # tolerated tracking dropout while holding (eye mode runs at lower fps)
SWITCH_STILL_TOLERANCE = 0.03 # max index-tip movement (fraction of frame) during the hold; moving restarts it
SWITCH_REARM_SECONDS = 0.5    # pose must be dropped this long before the next switch

# ------------------------------------------------------------------- hand
HAND_SMOOTHING = 0.28

# ------------------------------------------------------------------- eye
# Part of the camera frame that maps to the full screen (0..1 of frame).
EYE_ACTIVE_X = (0.30, 0.70)
EYE_ACTIVE_Y = (0.30, 0.70)
EYE_SMOOTHING = 0.18
EYE_EDGE_MARGIN = 2           # px kept from the screen edge (avoids pyautogui corner fail-safe)

# ------------------------------------------------------------------- preview
SHOW_MODE_OVERLAY = True      # small "HAND" / "EYE" tag drawn on the preview while a session runs

# HaoyaBaji brand palette
BRAND_DARK = "#0A52BE"
BRAND_BLUE = "#157BFB"
BRAND_SKY = "#66B3FF"
BRAND_LIGHT_BLUE = "#99CCFF"
BRAND_PALE_BLUE = "#CBE1FD"
BRAND_NEAR_WHITE = "#EBF3FF"

ACCENT = BRAND_BLUE
ACCENT_HOVER = BRAND_DARK
ACCENT_SOFT = BRAND_PALE_BLUE
LANDMARK = BRAND_SKY
LANDMARK_ACTIVE = BRAND_DARK
LANDMARK_CONNECTION = BRAND_BLUE
