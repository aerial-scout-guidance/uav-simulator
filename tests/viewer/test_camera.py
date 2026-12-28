"""Tests for the viewer camera."""

import math

import pytest

from uavsim.geometry.position import Position
from uavsim.viewer.camera import MAX_DISTANCE, MIN_DISTANCE, OrbitCamera


def distance_from_centre(camera: OrbitCamera) -> float:
    return math.hypot(camera.position.x, camera.position.y, camera.position.z)


def test_starts_behind_target_and_above_it() -> None:
    position = OrbitCamera(100.0, target=Position(10.0, 20.0, 5.0)).position

    assert position.x == pytest.approx(10.0)
    assert position.y < 20.0
    assert position.z > 5.0


def test_orbiting_right_moves_camera_east() -> None:
    camera = OrbitCamera(100.0)
    camera.orbit(right=0.2, up=0.0)

    assert camera.position.x > 0.0


@pytest.mark.parametrize("orbit", [0.0, 0.5])
def test_keeps_its_angle_when_target_moves_and_turns(orbit: float) -> None:
    camera = OrbitCamera(100.0)
    camera.orbit(right=orbit, up=0.0)
    before = camera.position
    camera.follow(Position(10.0, 20.0, 5.0), heading=math.pi)
    after = camera.position

    # Turning from north to west rotates (x, y) into (-y, x).
    assert after.x == pytest.approx(10.0 - before.y)
    assert after.y == pytest.approx(20.0 + before.x)
    assert after.z == pytest.approx(5.0 + before.z)


@pytest.mark.parametrize("up", [-10.0, 10.0])
def test_camera_stays_above_ground_and_keeps_distance(up: float) -> None:
    camera = OrbitCamera(100.0)
    camera.orbit(right=0.3, up=up)

    assert 0.0 < camera.position.z < 100.0
    assert distance_from_centre(camera) == pytest.approx(100.0)


@pytest.mark.parametrize(
    ("steps", "distance"), [(1000.0, MIN_DISTANCE), (-1000.0, MAX_DISTANCE)]
)
def test_zoom_is_limited(steps: float, distance: float) -> None:
    camera = OrbitCamera(100.0)
    camera.zoom(steps)

    assert distance_from_centre(camera) == pytest.approx(distance)


def test_raylib_camera_uses_y_as_up_axis() -> None:
    camera = OrbitCamera(100.0)
    position = camera.position
    converted = camera.build_camera()

    assert converted.position.x == pytest.approx(position.x, abs=1e-4)
    assert converted.position.y == pytest.approx(position.z, abs=1e-4)
    assert converted.position.z == pytest.approx(-position.y, abs=1e-4)
    assert (converted.up.x, converted.up.y, converted.up.z) == (0.0, 1.0, 0.0)
