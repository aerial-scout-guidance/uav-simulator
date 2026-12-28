"""Tests for the drawing of vehicles."""

import math

import pytest

from uavsim.geometry.orientation import Orientation
from uavsim.geometry.position import Position
from uavsim.geometry.transform import Transform
from uavsim.viewer.vehicle_view import blend_transforms

CENTRE = Position(0.0, 0.0, 0.0)


@pytest.mark.parametrize("progress", [0.0, 0.25, 1.0])
def test_blend_moves_and_turns_evenly(progress: float) -> None:
    start = Transform(CENTRE, Orientation.from_heading(0.0))
    end = Transform(Position(4.0, -2.0, 8.0), Orientation.from_heading(0.4))
    transform = blend_transforms(start, end, progress)

    assert transform.position == Position(4 * progress, -2 * progress, 8 * progress)
    assert transform.orientation.heading == pytest.approx(0.4 * progress, abs=1e-3)


def test_blend_turns_the_short_way_past_the_half_turn() -> None:
    before = Transform(CENTRE, Orientation.from_heading(math.pi - 0.1))
    after = Transform(CENTRE, Orientation.from_heading(-math.pi + 0.1))
    heading = blend_transforms(before, after, 0.5).orientation.heading

    assert abs(heading) == pytest.approx(math.pi)
