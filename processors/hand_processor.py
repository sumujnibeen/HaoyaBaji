import math

# Thumb tip + index tip touching (pinch), measured in palm widths. Held still for
# SWITCH_HOLD_SECONDS it switches HAND <-> EYE. Other fingers do not matter.
SWITCH_PINCH_THRESHOLD = 0.38
# Index tip must not be curled back into the palm (a fist is not a pinch): tip-to-wrist vs pip-to-wrist.
SWITCH_INDEX_OPEN_RATIO = 0.9


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class HandProcessor:
    """Converts MediaPipe normalized landmarks into cursor and gesture signals."""
    def __init__(self):
        self.left_pinching = False
        self.right_pinching = False
        self.left_threshold = 0.34
        self.right_threshold = 0.32
        self.release_margin = 0.12
        self.switch_pinching = False

    def process(self, landmarks):
        points = [(p.x, p.y) for p in landmarks]
        # Normalize pinch distances by palm width for different camera distances.
        palm_width = max(distance(points[5], points[17]), 0.035)
        left_dist = distance(points[4], points[20]) / palm_width  # thumb + little finger
        right_dist = distance(points[4], points[16]) / palm_width # thumb + ring finger

        # Hysteresis prevents rapid toggling around the threshold.
        left_now = left_dist < (self.left_threshold + (self.release_margin if self.left_pinching else 0))
        right_now = right_dist < (self.right_threshold + (self.release_margin if self.right_pinching else 0))
        left_started = left_now and not self.left_pinching
        left_ended = not left_now and self.left_pinching
        right_started = right_now and not self.right_pinching
        right_ended = not right_now and self.right_pinching
        # Thumb + index pinch = mode switch gesture (never while a click pinch is active).
        switch_dist = distance(points[4], points[8]) / palm_width
        switch_now = switch_dist < (SWITCH_PINCH_THRESHOLD + (self.release_margin if self.switch_pinching else 0))
        index_open = distance(points[8], points[0]) > distance(points[6], points[0]) * SWITCH_INDEX_OPEN_RATIO
        switch_now = switch_now and index_open and not left_now and not right_now
        self.switch_pinching = switch_now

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
            "switch_pose": switch_now,
            "points": points,
        }
