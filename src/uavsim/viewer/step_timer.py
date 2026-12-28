"""Matching of simulation steps to real time."""

MAX_FRAME_TIME = 0.25


class StepTimer:
    """Tells how many simulation steps to run in each frame.

    The simulation runs at the same speed whatever the frame rate is.
    """

    def __init__(self, time_step: float) -> None:
        """Start with no time waiting.

        Args:
            time_step: Time that passes in one simulation step, in seconds.
        """
        self._time_step = time_step
        self._remainder = 0.0

    @property
    def progress(self) -> float:
        """Part of the next step that has already passed, from 0 to 1."""
        return self._remainder / self._time_step

    def count_steps(self, frame_time: float) -> int:
        """Add the time of a frame and take out the full steps.

        After a long pause, such as dragging the window, the lost time is skipped.

        Args:
            frame_time: Time since the previous frame in seconds.

        Returns:
            Number of steps to run now.
        """
        available = self._remainder + min(frame_time, MAX_FRAME_TIME)
        steps, self._remainder = divmod(available, self._time_step)
        return int(steps)
