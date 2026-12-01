from processors.eye_processor import EyeProcessor


def pt(x, y):
    return {"x": x, "y": y, "z": 0.0}


def test_no_face_gives_no_cursor():
    assert EyeProcessor().process({"detected": False})["cursor"] is None


def test_center_of_active_region_is_screen_center():
    data = {"detected": True, "left_iris": pt(0.5, 0.5), "right_iris": pt(0.5, 0.5)}
    x, y = EyeProcessor().process(data)["cursor"]
    assert abs(x - 0.5) < 1e-9 and abs(y - 0.5) < 1e-9


def test_edges_clamp_to_screen():
    lo = {"detected": True, "left_iris": pt(0.0, 0.0), "right_iris": pt(0.0, 0.0)}
    hi = {"detected": True, "left_iris": pt(1.0, 1.0), "right_iris": pt(1.0, 1.0)}
    assert EyeProcessor().process(lo)["cursor"] == (0.0, 0.0)
    assert EyeProcessor().process(hi)["cursor"] == (1.0, 1.0)


def test_uses_midpoint_of_both_irises():
    data = {"detected": True, "left_iris": pt(0.4, 0.5), "right_iris": pt(0.6, 0.5)}
    x, _ = EyeProcessor().process(data)["cursor"]
    assert abs(x - 0.5) < 1e-9
