"""Tests for the generator of a single hill."""

import math
from dataclasses import replace

import pytest

from uavsim.terrain.generators.gaussian_hill import GaussianHillGenerator

GENERATOR = GaussianHillGenerator(
    size=200.0, spacing=2.0, peak_height=50.0, radius=30.0, summit=(40.0, -20.0)
)


def test_terrain_has_the_requested_size() -> None:
    terrain = GENERATOR.generate()

    assert terrain.heights.shape == (101, 101)
    assert (terrain.size_x, terrain.size_y) == (200.0, 200.0)


def test_hill_has_its_shape_around_the_summit() -> None:
    terrain = GENERATOR.generate()

    assert terrain.height(40.0, -20.0) == terrain.heights.max() == 50.0
    at_radius = [terrain.height(70.0, -20.0), terrain.height(40.0, 10.0)]
    assert at_radius == pytest.approx([50.0 * math.exp(-0.5)] * 2)


@pytest.mark.parametrize("name", ["size", "spacing", "peak_height", "radius"])
@pytest.mark.parametrize("value", [0.0, -1.0, math.nan, math.inf])
def test_wrong_dimension_is_rejected(name: str, value: float) -> None:
    dimensions = {"size": 200.0, "spacing": 2.0, "peak_height": 50.0, "radius": 30.0}
    dimensions[name] = value

    with pytest.raises(ValueError, match=f"{name} must be"):
        GaussianHillGenerator(
            size=dimensions["size"],
            spacing=dimensions["spacing"],
            peak_height=dimensions["peak_height"],
            radius=dimensions["radius"],
        )


def test_size_must_be_a_multiple_of_spacing() -> None:
    with pytest.raises(ValueError, match="multiple of spacing"):
        replace(GENERATOR, spacing=3.0)


def test_non_finite_summit_is_rejected() -> None:
    with pytest.raises(ValueError, match="summit must be finite"):
        replace(GENERATOR, summit=(math.nan, 0.0))
