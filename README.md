<p align="center">
  <img src="images/logo.png" alt="HaoyaBaji logo" width="96">
</p>

# HaoyaBaji

**Hands-free computer control.** HaoyaBaji uses a normal camera to move the mouse cursor and click with hand gestures or eye movement, so you can control a PC without touching the mouse.

The name comes from the Bangla word "হাওয়াবাজি" (*haoyabaji*).

Does a computer have to be controlled only with a mouse and keyboard? This project is an experiment that says no. It was built for **CSE 3204: Software Engineering Lab** by Team Three Musketeers.

- **Live demo (simulated, runs in the browser):** *add link*
- **Sister project, Watson (voice-controlled PC assistant):** *add link*

## Modes

| Mode | Cursor | Left click | Right click |
|---|---|---|---|
| **Hand** | Index finger | Thumb + ring finger pinch | Thumb + pinky pinch |
| **Hand + Eye** | Eye movement | Thumb + ring finger pinch | Thumb + pinky pinch |

- **Switch modes** by holding a thumb + index pinch for **3 seconds**. Release early to cancel.
- **Click feedback:** when a click is detected, the camera card and the tracking points turn a darker tone for a moment.
- **Hide Points** hides the tracking points on the preview without stopping tracking.
- The cursor stays still while the switch gesture is held.

Gesture distances and hold times are configured in `config/gesture_config.py`, not hard-coded in the gesture logic.

## Who it is for

- People who find a mouse uncomfortable or impossible to use.
- Teachers and presenters who want to move away from the PC.
- Anyone who wants to control a computer from a bed or a sofa.

It needs no extra hardware. A laptop webcam or a phone camera is enough.

## Requirements

- Python 3.10 or newer
- A camera (laptop/USB webcam, or a phone streaming MJPEG over the same Wi-Fi)
- Windows is the primary target. The laptop camera uses the DirectShow backend on Windows and the default backend elsewhere.

Python packages (see `requirements.txt`): `opencv-python`, `mediapipe`, `PySide6`, `pyautogui`.


## Run

```bash
python main.py
```

1. The default camera opens as a live preview with the tracking points drawn on it.
2. Press **Start Session** to turn on mouse control.
3. Use the gestures above. Hold thumb + index for 3 seconds to switch between Hand and Hand + Eye.

To use a phone camera, choose it as the camera source and enter the phone's IP address. The stream URL is `http://<phone-ip>:8080/stream`. The IP is typed into the app and is never stored in the code.

## How it works

```
Camera → hand / face landmarks → gesture detection → standard event
       → event bus → action manager → mouse / keyboard action
```

Inputs never click or move the mouse themselves. They publish standard events (`cursor_move`, `left_click`, `right_click`, ...). The event dispatcher routes each event to an action, using the table in `config/action_config.py`. Hand and eye input therefore share the same click and cursor actions, and a new input method gets them for free.

## Project structure

| Folder | Responsibility |
|---|---|
| `config/` | Thresholds, camera sources, event-to-action map, input modes |
| `core/` | App controller, event bus and dispatcher, input and mode managers, logging, error handling |
| `devices/` | Cameras (webcam, phone), plus planned microphone and phone sensors |
| `inputs/` | Hand and eye input and their gesture logic, plus planned head, body, voice, phone motion and combined inputs |
| `actions/` | Shared actions: mouse today, keyboard, system and safety planned |
| `models/` | Model registry and loader, one folder per model with its `download/download.sh` |
| `ui/` | PySide6 interface (pages, components, layouts, themes, controllers). No gesture or mouse logic |
| `services/`, `utils/` | Shared helpers |
| `tests/` | Unit tests |
| `docs/` | Architecture, event specification, input method guide, action mapping, model setup |
| `scripts/` | Model download, device check, test runner |

Many files in the planned structure are intentionally empty. They mark where future features go and are listed under Roadmap.

## Where to change things

| To change | Edit |
|---|---|
| Pinch distance, hold times | `config/gesture_config.py` |
| What a gesture does | `inputs/hand/gestures/gesture_engine.py` |
| Which action handles an event | `config/action_config.py` |
| Cursor margin, mouse behaviour | `actions/mouse/mouse_config.py` |
| Phone stream port and path | `devices/camera/phone/phone_config.py` |
| Colours and styles | `ui/themes/` |
| Add a new input method | `docs/input_method_guide.md` |

## Test

```bash
python scripts/run_tests.py
```

The tests use fake landmarks and a fake mouse, so they need no camera or screen. Camera capture, real tracking and real mouse movement can only be checked on a computer with a camera.

## Roadmap

Planned, with their folders already in place and not yet implemented:

- Head, body, voice and phone-motion inputs
- Keyboard, system (volume, brightness, windows) and safety actions (emergency stop)
- Combined inputs (hand + head, hand + body, head + eye)
- Calibration, smoothing, settings pages

## Limitations

- Tracking depends on lighting and camera quality.
- Eye tracking from a normal webcam is less precise than from a dedicated eye tracker.
- Windows is the main tested platform.

## Team: Three Musketeers

CSE 3204: Software Engineering Lab, Department of CSE, Kishoreganj University

| Name | Roll |
|---|---|
| Pronomita Ghosh | 010 |
| Sadia Islam Eva | 029 |
| Shafiul Mujnibeen | 030 |
