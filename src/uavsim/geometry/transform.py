"""Position and orientation together."""

from dataclasses import dataclass

from uavsim.geometry.orientation import Orientation
from uavsim.geometry.position import Position


@dataclass(frozen=True)
class Transform:
    """Where something is and which way it is turned, known in robotics as a pose.

    Attributes:
        position: Place in the world.
        orientation: Turn relative to the axes of the world.
    """

    position: Position
    orientation: Orientation
