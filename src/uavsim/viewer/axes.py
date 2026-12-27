"""Conversion from the axes of the simulation to the axes of raylib."""

import pyray as rl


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
