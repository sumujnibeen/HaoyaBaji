from config.settings import EYE_ACTIVE_X, EYE_ACTIVE_Y


def _scale(value, active):
    lo, hi = active
    return max(0.0, min(1.0, (value - lo) / (hi - lo)))


class EyeProcessor:
    """Turns EyeModule output into a normalized (0..1) cursor position.

    Uses the midpoint of both iris centers and maps the active part of the
    camera frame (config EYE_ACTIVE_X / EYE_ACTIVE_Y) to the whole screen.
    """

    def __init__(self, active_x=EYE_ACTIVE_X, active_y=EYE_ACTIVE_Y):
        self.active_x = active_x
        self.active_y = active_y

    def process(self, eye_data):
        irises = [eye_data.get("left_iris"), eye_data.get("right_iris")]
        irises = [p for p in irises if p is not None]
        if not eye_data.get("detected") or not irises:
            return {"detected": False, "cursor": None}

        x = sum(p["x"] for p in irises) / len(irises)
        y = sum(p["y"] for p in irises) / len(irises)
        return {
            "detected": True,
            "cursor": (_scale(x, self.active_x), _scale(y, self.active_y)),
        }
