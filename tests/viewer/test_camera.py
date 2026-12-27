"""Tests for the viewer camera."""

import math

import pytest

from uavsim.viewer.camera import MAX_DISTANCE, MIN_DISTANCE, OrbitCamera


def test_starts_south_of_target_and_above_it() -> None:
    x, y, z = OrbitCamera(100.0, target=(10.0, 20.0, 5.0)).position

    assert x == pytest.approx(10.0)
    assert y < 20.0
    assert z > 5.0


def test_orbiting_right_moves_camera_east() -> None:
    camera = OrbitCamera(100.0)
    camera.orbit(right=0.2, up=0.0)

    assert camera.position[0] > 0.0


@pytest.mark.parametrize("up", [-10.0, 10.0])
def test_camera_stays_above_ground_and_keeps_distance(up: float) -> None:
    camera = OrbitCamera(100.0)
    camera.orbit(right=0.3, up=up)

    assert 0.0 < camera.position[2] < 100.0
    assert math.hypot(*camera.position) == pytest.approx(100.0)


@pytest.mark.parametrize(
    ("steps", "distance"), [(1000.0, MIN_DISTANCE), (-1000.0, MAX_DISTANCE)]
)
def test_zoom_is_limited(steps: float, distance: float) -> None:
    camera = OrbitCamera(100.0)
    camera.zoom(steps)

    assert math.hypot(*camera.position) == pytest.approx(distance)


def test_raylib_camera_uses_y_as_up_axis() -> None:
    camera = OrbitCamera(100.0)
    x, y, z = camera.position
    converted = camera.build_camera()

    assert converted.position.x == pytest.approx(x, abs=1e-4)
    assert converted.position.y == pytest.approx(z, abs=1e-4)
    assert converted.position.z == pytest.approx(-y, abs=1e-4)
    assert (converted.up.x, converted.up.y, converted.up.z) == (0.0, 1.0, 0.0)
