"""Drawing of vehicles."""

import math

import pyray as rl

from uavsim.geometry.orientation import Orientation
from uavsim.geometry.position import Position
from uavsim.geometry.transform import Transform
from uavsim.viewer.axes import to_raylib_axes

LENGTH = 1.6
WIDTH = 1.0
HEIGHT = 0.4
NOSE_SIZE = 0.4


def blend_transforms(start: Transform, end: Transform, progress: float) -> Transform:
    """Compute a transform between two others.

    Args:
        start: Earlier transform.
        end: Later transform, turned from the earlier one by less than half a turn.
        progress: 0 for the earlier transform, 1 for the later one.

    Returns:
        Transform on the way from the earlier one to the later one.
    """
    return Transform(
        _blend_positions(start.position, end.position, progress),
        _blend_orientations(start.orientation, end.orientation, progress),
    )


def draw_vehicle(transform: Transform) -> None:
    """Draw a vehicle as a box with a red nose; call it in 3D mode.

    Args:
        transform: Position and orientation of the vehicle.
    """
    position, turn = transform.position, transform.orientation
    place = to_raylib_axes(position.x, position.y, position.z)
    axis = to_raylib_axes(turn.x, turn.y, turn.z)
    angle = 2 * math.atan2(math.hypot(turn.x, turn.y, turn.z), turn.w)
    rl.rl_push_matrix()
    rl.rl_translatef(place.x, place.y, place.z)
    rl.rl_rotatef(math.degrees(angle), axis.x, axis.y, axis.z)
    middle = HEIGHT / 2
    rl.draw_cube(to_raylib_axes(0.0, 0.0, middle), LENGTH, HEIGHT, WIDTH, rl.DARKGRAY)
    rl.draw_cube(
        to_raylib_axes(LENGTH / 2, 0.0, middle), NOSE_SIZE, HEIGHT, NOSE_SIZE, rl.RED
    )
    rl.rl_pop_matrix()


def _blend_positions(start: Position, end: Position, progress: float) -> Position:
    return Position(
        x=start.x + (end.x - start.x) * progress,
        y=start.y + (end.y - start.y) * progress,
        z=start.z + (end.z - start.z) * progress,
    )


def _blend_orientations(
    start: Orientation, end: Orientation, progress: float
) -> Orientation:
    similarity = start.x * end.x + start.y * end.y + start.z * end.z + start.w * end.w
    # Opposite quaternions mean the same orientation; blend with the closer one.
    end_share = math.copysign(progress, similarity)
    start_share = 1.0 - progress
    x = start.x * start_share + end.x * end_share
    y = start.y * start_share + end.y * end_share
    z = start.z * start_share + end.z * end_share
    w = start.w * start_share + end.w * end_share
    length = math.hypot(x, y, z, w)
    return Orientation(x / length, y / length, z / length, w / length)
