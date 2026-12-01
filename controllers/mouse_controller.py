import pyautogui


class MouseController:
    """Controls native mouse movement, clicks, holds, and dragging."""

    def __init__(self, smoothing=0.28):
        self.smoothing = smoothing
        self.enabled = False

        self.last_x = None
        self.last_y = None

        self.left_down = False

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.0

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)

        if not self.enabled:
            self.release_all()

    def move(self, x_norm, y_norm, smoothing=None, edge_margin=0):
        if not self.enabled:
            return

        smoothing = self.smoothing if smoothing is None else smoothing
        width, height = pyautogui.size()

        low_x, low_y = edge_margin, edge_margin
        high_x = max(low_x + 1, width - 1 - edge_margin)
        high_y = max(low_y + 1, height - 1 - edge_margin)

        # Direct mapping: hand right = cursor right.
        target_x = low_x + max(0.0, min(1.0, x_norm)) * (high_x - low_x)
        target_y = low_y + max(0.0, min(1.0, y_norm)) * (high_y - low_y)

        if self.last_x is None:
            self.last_x = target_x
            self.last_y = target_y
        else:
            self.last_x += (target_x - self.last_x) * smoothing
            self.last_y += (target_y - self.last_y) * smoothing

        pyautogui.moveTo(
            int(self.last_x),
            int(self.last_y),
            _pause=False
        )

    def left_press(self):
        if self.enabled and not self.left_down:
            pyautogui.mouseDown(
                button="left",
                _pause=False
            )
            self.left_down = True

    def left_release(self):
        if self.left_down:
            pyautogui.mouseUp(
                button="left",
                _pause=False
            )
            self.left_down = False

    def right_click(self):
        if self.enabled:
            pyautogui.click(
                button="right",
                _pause=False
            )

    def release_all(self):
        try:
            if self.left_down:
                pyautogui.mouseUp(
                    button="left",
                    _pause=False
                )
        finally:
            self.left_down = False
            self.last_x = None
            self.last_y = None