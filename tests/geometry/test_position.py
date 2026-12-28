"""Tests for the position."""

import math

import pytest

from uavsim.geometry.position import Position


@pytest.mark.parametrize("value", [math.nan, math.inf])
def test_non_finite_position_is_rejected(value: float) -> None:
    with pytest.raises(ValueError, match="y must be finite"):
        Position(0.0, value, 0.0)
