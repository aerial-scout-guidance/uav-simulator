"""Tests for the terrain model."""

import math

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from uavsim.terrain.model import Terrain

HEIGHTS = np.array([[0.0, 10.0, 20.0], [100.0, 110.0, 180.0]])


@pytest.fixture
def terrain() -> Terrain:
    return Terrain(HEIGHTS, spacing=10.0)


def test_columns_go_east_and_rows_go_north(terrain: Terrain) -> None:
    assert (terrain.size_x, terrain.size_y) == (20.0, 10.0)
    assert terrain.height(-10.0, -5.0) == 0.0
    assert terrain.height(10.0, -5.0) == 20.0
    assert terrain.height(-10.0, 5.0) == 100.0
    assert terrain.height(10.0, 5.0) == 180.0


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [(-5.0, -5.0, 5.0), (-10.0, 0.0, 50.0), (5.0, 0.0, 80.0)],
    ids=["between-columns", "between-rows", "cell-centre"],
)
def test_height_between_nodes(
    terrain: Terrain, x: float, y: float, expected: float
) -> None:
    assert terrain.height(x, y) == pytest.approx(expected)


@given(x=st.floats(-15.0, 15.0), y=st.floats(-10.0, 10.0))
def test_even_slope_is_reproduced(x: float, y: float) -> None:
    node_x, node_y = np.meshgrid(np.arange(-15, 16, 10), np.arange(-10, 11, 10))
    slope = Terrain(2.0 * node_x - 3.0 * node_y, spacing=10.0)

    assert slope.height(x, y) == pytest.approx(2 * x - 3 * y, abs=1e-9)


@pytest.mark.parametrize(
    ("x", "y"), [(10.1, 0.0), (-10.1, 0.0), (0.0, 5.1), (0.0, -5.1), (math.nan, 0.0)]
)
def test_point_off_the_terrain_is_rejected(
    terrain: Terrain, x: float, y: float
) -> None:
    assert not terrain.contains(x, y)
    with pytest.raises(ValueError, match="off the terrain"):
        terrain.height(x, y)


@given(
    points=st.lists(
        st.tuples(st.floats(-10.0, 10.0), st.floats(-5.0, 5.0)), min_size=1, max_size=50
    )
)
def test_many_points_give_the_same_heights_as_single_ones(
    points: list[tuple[float, float]],
) -> None:
    terrain = Terrain(HEIGHTS, spacing=10.0)
    x, y = np.array(points).T
    expected = [terrain.height(*point) for point in points]

    assert terrain.heights_at(x, y) == pytest.approx(np.array(expected))


def test_many_points_keep_their_shape(terrain: Terrain) -> None:
    x, y = np.meshgrid([-10.0, 0.0, 10.0], [-5.0, 5.0])

    assert np.array_equal(terrain.heights_at(x, y), HEIGHTS)


@pytest.mark.parametrize("x", [10.1, math.nan])
def test_one_of_many_points_off_the_terrain_is_rejected(
    terrain: Terrain, x: float
) -> None:
    with pytest.raises(ValueError, match="1 of 2 points lie off the terrain"):
        terrain.heights_at(np.array([0.0, x]), np.zeros(2))


def test_different_shapes_are_rejected(terrain: Terrain) -> None:
    with pytest.raises(ValueError, match="same shape"):
        terrain.heights_at(np.zeros(3), np.zeros(2))


def test_heights_are_a_read_only_copy() -> None:
    heights = np.zeros((2, 2))
    terrain = Terrain(heights, spacing=1.0)
    heights[:] = 99.0

    assert terrain.height(0.0, 0.0) == 0.0
    with pytest.raises(ValueError, match="read-only"):
        terrain.heights[0, 0] = 1.0


@pytest.mark.parametrize("shape", [(4,), (1, 3), (3, 1), (2, 2, 2)])
def test_wrong_grid_shape_is_rejected(shape: tuple[int, ...]) -> None:
    with pytest.raises(ValueError, match="grid of at least 2x2"):
        Terrain(np.zeros(shape), spacing=1.0)


def test_non_finite_height_is_rejected() -> None:
    with pytest.raises(ValueError, match="heights must be finite"):
        Terrain(np.array([[0.0, 0.0], [0.0, math.nan]]), spacing=1.0)


@pytest.mark.parametrize("spacing", [0.0, -1.0, math.nan, math.inf])
def test_wrong_spacing_is_rejected(spacing: float) -> None:
    with pytest.raises(ValueError, match="spacing must be"):
        Terrain(HEIGHTS, spacing)
