import time


class DrowsinessDetector:
    """Tracks continuous eye closure and yawning over time."""

    def __init__(
        self,
        ear_threshold,
        drowsiness_seconds,
        mar_threshold=0.5,
        yawn_seconds=1.0,
    ):
        self.ear_threshold = ear_threshold
        self.drowsiness_seconds = drowsiness_seconds
        self.mar_threshold = mar_threshold
        self.yawn_seconds = yawn_seconds

        self.closed_since = None
        self.is_sleeping = False

        self.yawn_since = None
        self.is_yawning = False

    def reset(self):
        """Clear active timer states."""
        self.closed_since = None
        self.is_sleeping = False
        self.yawn_since = None
        self.is_yawning = False

    def update(self, ear, mar=0.0):
        """Update eye closure and yawn timers with the latest EAR and MAR."""
        current_time = time.monotonic()

        if ear < self.ear_threshold:
            if self.closed_since is None:
                self.closed_since = current_time

            closed_duration = current_time - self.closed_since
            self.is_sleeping = closed_duration >= self.drowsiness_seconds
        else:
            self.closed_since = None
            self.is_sleeping = False
            closed_duration = 0.0

        if mar >= self.mar_threshold:
            if self.yawn_since is None:
                self.yawn_since = current_time

            yawn_duration = current_time - self.yawn_since
            self.is_yawning = yawn_duration >= self.yawn_seconds
        else:
            self.yawn_since = None
            self.is_yawning = False
            yawn_duration = 0.0

        is_drowsy = self.is_sleeping or self.is_yawning

        if self.is_sleeping:
            warning_type = "sleeping"
        elif self.is_yawning:
            warning_type = "drowsiness"
        else:
            warning_type = None

        return {
            "is_drowsy": is_drowsy,
            "is_sleeping": self.is_sleeping,
            "is_yawning": self.is_yawning,
            "warning_type": warning_type,
            "closed_duration": closed_duration,
            "yawn_duration": yawn_duration,
            "ear": ear,
            "mar": mar,
        }
