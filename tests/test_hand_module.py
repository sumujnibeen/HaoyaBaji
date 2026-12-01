from types import SimpleNamespace

from modules.hand_module import HandModule

# Synthetic upright hand (normalized coords). Palm width (landmark 5 to 17) = 0.15.
WRIST = (0.50, 0.90)
KNUCKLES = {"index": (0.43, 0.70), "middle": (0.48, 0.68), "ring": (0.53, 0.69), "pinky": (0.58, 0.72)}
TIPS = {"index": 8, "middle": 12, "ring": 16, "pinky": 20}
FIRST = {"index": 5, "middle": 9, "ring": 13, "pinky": 17}


def make_hand(thumb_up, index, middle, ring, pinky, thumb_tip=None):
    pts = {0: WRIST, 1: (0.47, 0.82), 2: (0.42, 0.78), 3: (0.37, 0.74)}
    pts[4] = thumb_tip or ((0.25, 0.68) if thumb_up else (0.47, 0.70))
    state = {"index": index, "middle": middle, "ring": ring, "pinky": pinky}
    for name, up in state.items():
        kx, ky = KNUCKLES[name]
        first = FIRST[name]
        pts[first] = (kx, ky)
        if up:   # straight finger pointing up
            pts[first + 1] = (kx, ky - 0.10)
            pts[first + 2] = (kx, ky - 0.17)
            pts[first + 3] = (kx, ky - 0.23)
        else:    # curled into the palm
            pts[first + 1] = (kx, ky - 0.07)
            pts[first + 2] = (kx, ky - 0.03)
            pts[first + 3] = (kx, ky + 0.01)
    return [SimpleNamespace(x=pts[i][0], y=pts[i][1]) for i in range(21)]


def run(hand):
    return HandModule().process(hand)


def test_switch_pose_thumb_index_pinky():
    assert run(make_hand(True, True, False, False, True))["switch_pose"]


def test_open_palm_is_not_switch_pose():
    assert not run(make_hand(True, True, True, True, True))["switch_pose"]


def test_fist_is_not_switch_pose():
    assert not run(make_hand(False, False, False, False, False))["switch_pose"]


def test_pointing_finger_is_not_switch_pose():
    assert not run(make_hand(False, True, False, False, False))["switch_pose"]


def test_pinky_missing_is_not_switch_pose():
    assert not run(make_hand(True, True, False, False, False))["switch_pose"]


def test_thumb_pinky_pinch_is_left_click_not_switch():
    hand = make_hand(True, True, False, False, True, thumb_tip=(0.58, 0.49))  # thumb on pinky tip
    data = run(hand)
    assert data["left_active"] and data["left_started"]
    assert not data["switch_pose"]


def test_thumb_ring_pinch_is_right_click_not_switch():
    hand = make_hand(True, True, False, True, True, thumb_tip=(0.53, 0.47))   # thumb on ring tip
    data = run(hand)
    assert data["right_active"] and data["right_started"]
    assert not data["switch_pose"]


def test_cursor_is_still_the_index_tip():
    data = run(make_hand(True, True, False, False, True))
    assert data["cursor"] == (0.43, 0.70 - 0.23)


def test_switch_pose_does_not_trigger_clicks():
    data = run(make_hand(True, True, False, False, True))
    assert not (data["left_active"] or data["right_active"])
