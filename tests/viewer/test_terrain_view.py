"""Tests for the terrain geometry prepared for drawing."""

import numpy as np
import pytest

from uavsim.terrain.generators.gaussian_hill import GaussianHillGenerator
from uavsim.terrain.model import Terrain
from uavsim.viewer.axes import points_to_raylib_axes, to_raylib_axes
from uavsim.viewer.terrain_view import build_triangles, color_triangles


@pytest.fixture
def triangles() -> np.ndarray:
    hill = GaussianHillGenerator(
        size=40.0, spacing=2.0, peak_height=10.0, radius=8.0, summit=(6.0, -4.0)
    )
    return build_triangles(hill.generate())


def test_every_corner_lies_on_the_terrain() -> None:
    terrain = Terrain(np.arange(12.0).reshape(3, 4) ** 2, spacing=5.0)
    corners = build_triangles(terrain).reshape(-1, 3)

    assert len(corners) == 3 * 2 * (2 * 3)
    for x, y, z in corners:
        assert terrain.height(x, y) == pytest.approx(z)


def test_triangles_face_up_and_cover_the_whole_ground(triangles: np.ndarray) -> None:
    first, second, third = np.moveaxis(triangles, 1, 0)
    ground_areas = np.cross(second - first, third - first)[:, 2] / 2

    assert (ground_areas > 0.0).all()
    assert ground_areas.sum() == pytest.approx(40.0 * 40.0)


def test_slope_facing_the_light_is_brighter(triangles: np.ndarray) -> None:
    brightness = color_triangles(triangles)[:, :3].sum(axis=1)
    x, y, _ = np.moveaxis(triangles.mean(axis=1), -1, 0)
    near_row = np.abs(y + 4.0) < 2.0
    west = near_row & (np.abs(x - (6.0 - 8.0)) < 2.0)
    east = near_row & (np.abs(x - (6.0 + 8.0)) < 2.0)

    assert brightness[west].min() > brightness[east].max()


def test_flat_ground_has_one_color() -> None:
    colors = color_triangles(build_triangles(Terrain(np.zeros((3, 3)), spacing=1.0)))

    assert len(np.unique(colors, axis=0)) == 1
    assert (colors[:, 3] == 255).all()


def test_both_axis_conversions_agree() -> None:
    single = to_raylib_axes(1.0, 2.0, 3.0)
    many = points_to_raylib_axes(np.array([[1.0, 2.0, 3.0]]))

    assert many.tolist() == [[single.x, single.y, single.z]]
