"""Tests for the movement of the kinematic point."""

import math

import pytest

from uavsim.geometry.position import Position
from uavsim.geometry.transform import Transform
from uavsim.vehicles.base.control_input import ControlInput
from uavsim.vehicles.base.velocity_limits import VelocityLimits
from uavsim.vehicles.kinematic_point.command import KinematicPointCommand
from uavsim.vehicles.kinematic_point.vehicle import KinematicPoint

NORTH = math.pi / 2
START = Position(1.0, 2.0, 3.0)
LIMITS = VelocityLimits(horizontal=10.0, vertical=5.0, yaw_rate=2.0)


def fly(heading: float, command: KinematicPointCommand, duration: float) -> Transform:
    point = KinematicPoint(START, heading, LIMITS)
    point.set_command(command)
    point.step(duration)
    return point.transform


def assert_moved_by(transform: Transform, east: float, north: float, up: float) -> None:
    assert transform.position.x - START.x == pytest.approx(east)
    assert transform.position.y - START.y == pytest.approx(north)
    assert transform.position.z - START.z == pytest.approx(up)


@pytest.mark.parametrize(
    ("heading", "command", "east", "north", "up"),
    [
        (0.0, KinematicPointCommand(forward=3.0), 6.0, 0.0, 0.0),
        (0.0, KinematicPointCommand(left=3.0), 0.0, 6.0, 0.0),
        (NORTH, KinematicPointCommand(forward=3.0), 0.0, 6.0, 0.0),
        (NORTH, KinematicPointCommand(left=3.0), -6.0, 0.0, 0.0),
        (NORTH, KinematicPointCommand(up=3.0), 0.0, 0.0, 6.0),
    ],
)
def test_moves_relative_to_its_nose(
    heading: float, command: KinematicPointCommand, east: float, north: float, up: float
) -> None:
    transform = fly(heading, command, duration=2.0)

    assert_moved_by(transform, east, north, up)
    assert transform.orientation.heading == pytest.approx(heading)


def test_rests_without_a_command() -> None:
    point = KinematicPoint(START, 0.0, LIMITS)
    point.step(1.0)

    assert point.transform.position == START


def test_positive_yaw_rate_turns_left() -> None:
    transform = fly(0.0, KinematicPointCommand(yaw_rate=0.5), duration=1.0)

    assert transform.orientation.heading == pytest.approx(0.5)


@pytest.mark.parametrize("sign", [1.0, -1.0])
def test_too_fast_command_is_reduced(sign: float) -> None:
    fast = sign * 100.0
    moved = fly(
        0.0, KinematicPointCommand(forward=fast, left=fast, up=fast), duration=1.0
    )
    turned = fly(0.0, KinematicPointCommand(yaw_rate=fast), duration=1.0)

    assert_moved_by(moved, sign * 10.0, sign * 10.0, sign * 5.0)
    assert turned.orientation.heading == pytest.approx(sign * 2.0)


def test_control_input_is_scaled_to_the_limits() -> None:
    point = KinematicPoint(START, 0.0, LIMITS)
    point.steer(ControlInput(forward=1.0, left=-0.5, up=0.4, turn_left=-1.0))
    point.step(1.0)

    assert_moved_by(point.transform, 10.0, -5.0, 2.0)
    assert point.transform.orientation.heading == pytest.approx(-2.0)
