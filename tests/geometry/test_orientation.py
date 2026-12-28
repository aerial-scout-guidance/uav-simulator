"""Tests for the orientation."""

import math

import pytest

from uavsim.geometry.orientation import Orientation

HALF = math.sqrt(0.5)


@pytest.mark.parametrize("heading", [0.0, 1.0, -2.0, 3.1])
def test_orientation_from_heading_keeps_it(heading: float) -> None:
    assert Orientation.from_heading(heading).heading == pytest.approx(heading)


def test_roll_does_not_change_heading() -> None:
    rolled = Orientation(x=HALF, y=0.0, z=0.0, w=HALF)

    assert rolled.heading == pytest.approx(0.0)


@pytest.mark.parametrize(("z", "w"), [(0.0, 0.0), (1.0, 1.0), (0.0, math.nan)])
def test_wrong_quaternion_is_rejected(z: float, w: float) -> None:
    with pytest.raises(ValueError, match="unit quaternion"):
        Orientation(x=0.0, y=0.0, z=z, w=w)
