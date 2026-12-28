"""Tests for the command of the kinematic point."""

import math

import pytest

from uavsim.vehicles.kinematic_point.command import KinematicPointCommand


@pytest.mark.parametrize("value", [math.nan, math.inf])
def test_non_finite_command_is_rejected(value: float) -> None:
    with pytest.raises(ValueError, match="forward must be finite"):
        KinematicPointCommand(forward=value)
