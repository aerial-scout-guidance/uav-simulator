"""Tests for the world."""

import math

import numpy as np
import pytest

from uavsim.geometry.position import Position
from uavsim.terrain.generators.gaussian_hill import GaussianHillGenerator
from uavsim.terrain.model import Terrain
from uavsim.vehicles.base.velocity_limits import VelocityLimits
from uavsim.vehicles.kinematic_point.command import KinematicPointCommand
from uavsim.vehicles.kinematic_point.vehicle import KinematicPoint
from uavsim.world.world import World

FLAT = Terrain(np.zeros((3, 3)), spacing=50.0)
LIMITS = VelocityLimits(horizontal=50.0, vertical=50.0, yaw_rate=10.0)


def make_point(x: float = 0.0, z: float = 10.0, heading: float = 0.0) -> KinematicPoint:
    return KinematicPoint(Position(x, 0.0, z), heading, LIMITS)


def fly(
    point: KinematicPoint,
    command: KinematicPointCommand,
    seconds: float,
    time_step: float = 0.01,
) -> Position:
    world = World(FLAT, {"point": point}, time_step)
    point.set_command(command)
    for _ in range(round(seconds / time_step)):
        world.step()
    return point.transform.position


def test_step_moves_vehicles_by_the_time_step() -> None:
    position = fly(make_point(), KinematicPointCommand(forward=5.0), seconds=2.0)

    assert (position.x, position.y) == pytest.approx((10.0, 0.0))


def test_each_vehicle_follows_its_own_command() -> None:
    first, second = make_point(), make_point()
    world = World(FLAT, {"first": first, "second": second})
    first.set_command(KinematicPointCommand(forward=5.0))
    world.step()

    assert first.transform.position.x > 0.0
    assert second.transform.position.x == 0.0


def test_half_the_time_step_gives_nearly_the_same_turn() -> None:
    command = KinematicPointCommand(forward=15.0, yaw_rate=math.radians(90.0))
    normal = fly(make_point(), command, 3.0, time_step=0.01)
    fine = fly(make_point(), command, 3.0, time_step=0.005)

    assert math.hypot(normal.x - fine.x, normal.y - fine.y) < 0.1


def test_ground_stops_vehicle() -> None:
    assert fly(make_point(z=1.0), KinematicPointCommand(up=-5.0), 1.0).z == 0.0


def test_vehicle_never_enters_a_hill() -> None:
    hill = GaussianHillGenerator(100.0, 2.0, peak_height=30.0, radius=15.0).generate()
    point = make_point(x=-45.0, z=5.0)
    world = World(hill, {"point": point})
    point.set_command(KinematicPointCommand(forward=15.0))
    for _ in range(600):
        world.step()
        position = point.transform.position
        assert position.z >= hill.height(position.x, position.y)

    assert point.transform.position.x > 40.0


@pytest.mark.parametrize("heading", [0.0, 1.0, 2.5, -2.0])
def test_vehicle_stays_on_the_map(heading: float) -> None:
    point = make_point(heading=heading)
    position = fly(point, KinematicPointCommand(forward=50.0), seconds=5.0)

    assert FLAT.contains(position.x, position.y)


def test_same_commands_give_the_same_flight() -> None:
    commands = [
        KinematicPointCommand(forward=i % 7, yaw_rate=math.sin(i)) for i in range(500)
    ]
    points = [make_point(), make_point()]
    for point in points:
        world = World(FLAT, {"point": point})
        for command in commands:
            point.set_command(command)
            world.step()

    assert points[0].transform == points[1].transform


def test_many_steps_at_once_equal_single_steps() -> None:
    command = KinematicPointCommand(forward=20.0, up=-3.0, yaw_rate=1.0)
    at_once, one_by_one = make_point(), make_point()
    at_once.set_command(command)
    one_by_one.set_command(command)
    World(FLAT, {"point": at_once}).step(count=500)
    world = World(FLAT, {"point": one_by_one})
    for _ in range(500):
        world.step()

    assert at_once.transform == one_by_one.transform


@pytest.mark.parametrize("count", [0, -1])
def test_wrong_number_of_steps_is_rejected(count: int) -> None:
    with pytest.raises(ValueError, match="count must be at least 1"):
        World(FLAT, {}).step(count)


def test_start_under_the_ground_is_rejected() -> None:
    with pytest.raises(ValueError, match="scout must start above the ground"):
        World(FLAT, {"scout": make_point(z=-0.1)})


def test_start_off_the_map_is_rejected() -> None:
    with pytest.raises(ValueError, match="off the terrain"):
        World(FLAT, {"scout": make_point(x=1000.0)})
