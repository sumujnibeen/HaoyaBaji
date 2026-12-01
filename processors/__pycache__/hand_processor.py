import math


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class HandProcessor:
    """Converts MediaPipe hand landmarks into cursor and gesture signals."""

    def __init__(self):
        self.left_pinching = False
        self.right_pinching = False

        self.left_threshold = 0.34
        self.right_threshold = 0.32
        self.release_margin = 0.12

    def process(self, landmarks):
        points = [(p.x, p.y) for p in landmarks]

        # Normalize pinch distances using palm width.
        palm_width = max(
            distance(points[5], points[17]),
            0.035
        )

        # Thumb + Ring Finger = Left Click
        left_dist = distance(points[4], points[16]) / palm_width

        # Thumb + Middle Finger = Right Click
        right_dist = distance(points[4], points[12]) / palm_width

        left_limit = self.left_threshold
        right_limit = self.right_threshold

        # Hysteresis avoids rapid toggling near the threshold.
        if self.left_pinching:
            left_limit += self.release_margin

        if self.right_pinching:
            right_limit += self.release_margin

        left_now = left_dist < left_limit
        right_now = right_dist < right_limit

        left_started = left_now and not self.left_pinching
        left_ended = not left_now and self.left_pinching

        right_started = right_now and not self.right_pinching
        right_ended = not right_now and self.right_pinching

        self.left_pinching = left_now
        self.right_pinching = right_now

        return {
            "cursor": points[8],

            "left_active": left_now,
            "left_started": left_started,
            "left_ended": left_ended,

            "right_active": right_now,
            "right_started": right_started,
            "right_ended": right_ended,

            "points": points,
        }