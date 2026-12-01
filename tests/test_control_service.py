"""Control-flow tests for ControlService (no camera, no real mouse)."""
import os
import sys
import types

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Fake pyautogui so the tests never touch the real mouse (and run without a display).
fake = types.ModuleType("pyautogui")
fake.calls = []
fake.FAILSAFE = True
fake.PAUSE = 0.0
fake.size = lambda: (1920, 1080)
fake.moveTo = lambda x, y, **kw: fake.calls.append(("move", x, y))
fake.mouseDown = lambda **kw: fake.calls.append(("down", kw.get("button")))
fake.mouseUp = lambda **kw: fake.calls.append(("up", kw.get("button")))
fake.click = lambda **kw: fake.calls.append(("click", kw.get("button")))


class FailSafeException(Exception):
    pass


fake.FailSafeException = FailSafeException
sys.modules["pyautogui"] = fake

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from core.mode_manager import ControlMode  # noqa: E402
from services.control_service import ControlService  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def hand(cursor=(0.5, 0.5), pose=False, left_started=False, left_ended=False, right_started=False):
    return {
        "cursor": cursor, "switch_pose": pose,
        "left_active": left_started, "left_started": left_started, "left_ended": left_ended,
        "right_active": right_started, "right_started": right_started, "right_ended": False,
        "points": [(0.5, 0.5)] * 21,
    }


def eye(x=0.5, y=0.5):
    p = {"x": x, "y": y, "z": 0}
    return {"detected": True, "left_iris": p, "right_iris": p}


@pytest.fixture
def svc(app):
    s = ControlService()
    clock = Clock()
    s.modes._clock = clock
    s.clock = clock
    s.set_control_enabled(True)
    fake.calls.clear()
    return s


def kinds(*names):
    return [c for c in fake.calls if c[0] in names]


def switch(s, pose_frames=16):
    for _ in range(pose_frames):
        s.clock.t += 0.05
        s._control_step(hand(pose=True), None)


def release_pose(s):
    for _ in range(14):
        s.clock.t += 0.05
        s._control_step(hand(pose=False), None)


def test_hand_mode_moves_and_clicks(svc):
    svc._control_step(hand(cursor=(0.25, 0.75)), None)
    assert kinds("move")
    svc._control_step(hand(left_started=True), None)
    svc._control_step(hand(left_ended=True), None)
    svc._control_step(hand(right_started=True), None)
    assert [c[0] for c in kinds("down", "up", "click")] == ["down", "up", "click"]


def test_cursor_frozen_while_switch_pose_is_held(svc):
    svc._control_step(hand(pose=True, cursor=(0.9, 0.9)), None)
    assert not kinds("move")


def test_pose_switches_to_eye_mode(svc):
    switch(svc)
    assert svc.modes.mode == ControlMode.EYE


def test_eye_mode_hand_cannot_move_cursor(svc):
    switch(svc)
    fake.calls.clear()
    svc._control_step(hand(cursor=(0.1, 0.1)), None)       # no eye data -> nothing moves
    assert not kinds("move")


def test_eye_mode_eye_moves_cursor(svc):
    switch(svc)
    fake.calls.clear()
    svc._control_step(hand(cursor=(0.1, 0.1)), eye(0.7, 0.7))
    moves = kinds("move")
    assert len(moves) == 1
    assert moves[0][1] > 1000 and moves[0][2] > 600          # follows the eye, not the hand at 0.1


def test_eye_mode_hand_still_clicks_and_drags(svc):
    switch(svc)
    fake.calls.clear()
    svc._control_step(hand(left_started=True), eye())
    svc._control_step(hand(left_ended=True), eye())
    svc._control_step(hand(right_started=True), eye())
    assert [c[0] for c in kinds("down", "up", "click")] == ["down", "up", "click"]


def test_eye_mode_has_no_blink_or_eye_clicks(svc):
    switch(svc)
    fake.calls.clear()
    for _ in range(30):
        svc._control_step(None, eye())                        # eyes only, no hand
    assert kinds("move") and not kinds("down", "up", "click")


def test_same_pose_returns_to_full_hand_control(svc):
    switch(svc)
    release_pose(svc)
    switch(svc)
    assert svc.modes.mode == ControlMode.HAND
    fake.calls.clear()
    svc._control_step(hand(cursor=(0.3, 0.3)), eye(0.9, 0.9))
    moves = kinds("move")
    assert len(moves) == 1 and moves[0][1] < 1000            # follows the hand again; eye ignored


def test_held_button_is_released_on_switch(svc):
    svc._control_step(hand(left_started=True), None)         # drag in progress
    fake.calls.clear()
    switch(svc)
    assert ("up", "left") in fake.calls


def test_eye_cursor_never_touches_the_failsafe_corner(svc):
    switch(svc)
    fake.calls.clear()
    for _ in range(80):
        svc._control_step(None, eye(0.0, 0.0))
    xs = [c[1] for c in kinds("move")]
    ys = [c[2] for c in kinds("move")]
    assert min(xs) >= 2 and min(ys) >= 2


def test_new_session_starts_in_hand_mode(svc):
    switch(svc)
    svc.set_control_enabled(False)
    svc.set_control_enabled(True)
    assert svc.modes.mode == ControlMode.HAND
