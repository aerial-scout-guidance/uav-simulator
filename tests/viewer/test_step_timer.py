"""Tests for the step timer."""

import pytest

from uavsim.viewer.step_timer import MAX_FRAME_TIME, StepTimer


@pytest.mark.parametrize("fps", [24, 60, 144])
def test_simulation_keeps_up_with_real_time(fps: int) -> None:
    timer = StepTimer(0.01)
    steps = sum(timer.count_steps(1 / fps) for _ in range(fps * 10))

    assert (steps + timer.progress) * 0.01 == pytest.approx(10.0)
    assert 0.0 <= timer.progress < 1.0


def test_long_pause_is_skipped() -> None:
    timer = StepTimer(0.01)

    assert timer.count_steps(60.0) <= MAX_FRAME_TIME / 0.01
