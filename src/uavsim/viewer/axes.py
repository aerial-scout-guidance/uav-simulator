"""Conversion from the axes of the simulation to the axes of raylib."""

import numpy as np
import pyray as rl
from numpy.typing import NDArray


def to_raylib_axes(x: float, y: float, z: float) -> rl.Vector3:
    """Convert a point from world axes (z up) to raylib axes (y up).

    Args:
        x: Position to the east in metres.
        y: Position to the north in metres.
        z: Height in metres.

    Returns:
        The same point in raylib axes.
    """
    return rl.Vector3(x, z, -y)


def points_to_raylib_axes(points: NDArray[np.float64]) -> NDArray[np.float64]:
    """Convert many points from world axes to raylib axes.

    Args:
        points: Points with (x, y, z) in the last dimension.

    Returns:
        Points of the same shape in raylib axes.
    """
    x, y, z = np.moveaxis(points, -1, 0)
    return np.stack([x, z, -y], axis=-1)
