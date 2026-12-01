import time
from enum import Enum


class ControlMode(str, Enum):
    HAND = "hand"   # hand moves the cursor and clicks
    EYE = "eye"     # eyes move the cursor, hand only clicks


class ModeManager:
    """Toggles HAND <-> EYE when the switch pose is held long enough.

    After a switch the pose has to be dropped for `rearm_seconds` before it
    can trigger again, so holding the pose does not flip modes back and forth.
    """

    def __init__(self, hold_seconds=0.6, grace_seconds=0.2, rearm_seconds=0.5,
                 clock=time.monotonic):
        self.hold_seconds = hold_seconds
        self.grace_seconds = grace_seconds
        self.rearm_seconds = rearm_seconds
        self._clock = clock
        self.reset()

    def reset(self):
        """Back to HAND mode with a clean gesture state."""
        self.mode = ControlMode.HAND
        self._pose_since = None
        self._lost_since = None
        self._absent_since = None
        self._armed = True

    @property
    def hold_progress(self):
        """0..1 progress of the hold in progress (0 when no hold is running)."""
        if self._pose_since is None or not self._armed:
            return 0.0
        return max(0.0, min(1.0, (self._clock() - self._pose_since) / self.hold_seconds))

    def cancel_hold(self):
        """Throw away a hold in progress (e.g. the hand moved)."""
        self._pose_since = None
        self._lost_since = None

    @property
    def is_eye(self):
        return self.mode == ControlMode.EYE

    def update(self, pose_active, now=None):
        """Feed one frame. Returns True on the frame the mode switches."""
        now = self._clock() if now is None else now

        if not pose_active:
            self._on_pose_absent(now)
            return False

        self._lost_since = None
        self._absent_since = None

        if not self._armed:
            return False

        if self._pose_since is None:
            self._pose_since = now
            return False

        if now - self._pose_since >= self.hold_seconds:
            self.mode = ControlMode.EYE if self.mode == ControlMode.HAND else ControlMode.HAND
            self._pose_since = None
            self._armed = False
            return True
        return False

    def _on_pose_absent(self, now):
        # Short dropouts do not cancel a hold in progress.
        if self._pose_since is not None:
            if self._lost_since is None:
                self._lost_since = now
            elif now - self._lost_since > self.grace_seconds:
                self._pose_since = None
                self._lost_since = None

        if not self._armed:
            if self._absent_since is None:
                self._absent_since = now
            elif now - self._absent_since >= self.rearm_seconds:
                self._armed = True
                self._absent_since = None
