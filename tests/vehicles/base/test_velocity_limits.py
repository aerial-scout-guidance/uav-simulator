"""Tests for the velocity limits."""

import pytest

from uavsim.vehicles.base.velocity_limits import VelocityLimits


def test_wrong_limit_is_rejected() -> None:
    with pytest.raises(ValueError, match="vertical must be"):
        VelocityLimits(horizontal=1.0, vertical=0.0, yaw_rate=1.0)
