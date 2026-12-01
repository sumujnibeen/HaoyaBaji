from core.mode_manager import ControlMode, ModeManager


def make():
    return ModeManager(hold_seconds=0.6, grace_seconds=0.2, rearm_seconds=0.5)


def feed(m, pose, start, end, step=0.05):
    """Feed `pose` every `step` seconds from start to end; return times it switched."""
    switched, t = [], start
    while t <= end + 1e-9:
        if m.update(pose, now=t):
            switched.append(round(t, 2))
        t += step
    return switched


def test_starts_in_hand_mode():
    assert make().mode == ControlMode.HAND


def test_short_pose_does_not_switch():
    m = make()
    assert feed(m, True, 0, 0.4) == []
    assert m.mode == ControlMode.HAND


def test_held_pose_switches_to_eye():
    m = make()
    assert len(feed(m, True, 0, 0.7)) == 1
    assert m.mode == ControlMode.EYE


def test_holding_does_not_flip_back():
    m = make()
    assert len(feed(m, True, 0, 3.0)) == 1   # one switch only, however long it is held
    assert m.mode == ControlMode.EYE


def test_second_hold_switches_back_to_hand():
    m = make()
    feed(m, True, 0, 0.7)                    # -> EYE
    feed(m, False, 0.75, 1.5)                # drop pose, re-arm
    assert len(feed(m, True, 1.55, 2.4)) == 1
    assert m.mode == ControlMode.HAND


def test_must_drop_pose_before_next_switch():
    m = make()
    feed(m, True, 0, 0.7)                    # -> EYE
    feed(m, False, 0.75, 0.9)                # dropped, but less than rearm time
    assert feed(m, True, 0.95, 2.0) == []
    assert m.mode == ControlMode.EYE


def test_brief_dropout_keeps_the_hold():
    m = make()
    feed(m, True, 0, 0.3)
    feed(m, False, 0.35, 0.45)               # 0.1s dropout, inside grace
    assert len(feed(m, True, 0.5, 0.9)) == 1
    assert m.mode == ControlMode.EYE


def test_long_dropout_restarts_the_hold():
    m = make()
    feed(m, True, 0, 0.4)
    feed(m, False, 0.45, 0.8)                # 0.35s dropout, beyond grace
    assert feed(m, True, 0.85, 1.2) == []    # hold restarted, not yet 0.6s
    assert m.mode == ControlMode.HAND


def test_reset_returns_to_hand():
    m = make()
    feed(m, True, 0, 0.7)
    m.reset()
    assert m.mode == ControlMode.HAND
