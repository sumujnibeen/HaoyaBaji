# HaoyaBaji

Camera-based hands-free PC control with a minimal PySide6 window:
logo, name, camera preview (points on/off) and **Start Session**.
Closing the window ends the session and releases the camera and mouse.

## Setup
1. Python 3.12 virtual environment (see `setup.txt`).
2. `python -m pip install -r requirements.txt`
3. Models in `models/`: `hand_landmarker.task`, `face_landmarker.task`
4. Run: `python main.py`

## How it works
The camera preview runs from launch. Mouse control starts only after **Start Session**.

### HAND mode (default at every session start)
- Index fingertip moves the cursor.
- Thumb + little finger pinch: hold left button (drag while pinching, release to let go).
- Thumb + ring finger pinch: right click.

### Switching modes
Hold **thumb + index + little finger up** (middle and ring folded) for about 0.6 s.
- HAND → EYE
- EYE → HAND (same gesture again)

Drop the pose before the next switch. The cursor is frozen while the pose is held.

### EYE mode
- Eyes move the cursor. There is no blink click and no click by eye.
- Hand does **not** move the cursor, but pinch gestures still click and drag as above.

A small "HAND" / "EYE" tag is drawn on the preview while a session runs
(`SHOW_MODE_OVERLAY` in `config/settings.py`).

## Tuning (`config/settings.py`)
- `SWITCH_HOLD_SECONDS` – how long the switch pose must be held.
- `EYE_ACTIVE_X` / `EYE_ACTIVE_Y` – part of the camera frame mapped to the whole screen (smaller range = more sensitive).
- `EYE_SMOOTHING` – lower = smoother but slower cursor.
- Finger thresholds for the switch pose are at the top of `processors/hand_processor.py`.

## Safety
Mouse actions are disabled until Start Session is pressed. Moving the hand cursor into the top-left screen
corner triggers the pyautogui fail-safe and ends the session (Start Session becomes available again).
The eye cursor stays 2 px away from the edges so it never trips it. Keep a physical mouse available.

## Tests
`python -m pytest tests` (no camera needed).
