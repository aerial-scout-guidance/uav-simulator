"""Orientation in the world."""

import math
from dataclasses import dataclass
from typing import Self

UNIT_LENGTH_TOLERANCE = 1e-6


@dataclass(frozen=True)
class Orientation:
    """Unit quaternion that turns the axes of a vehicle into the axes of the world.

    The axes of a vehicle point forward, left and up.

    Attributes:
        x: First component of the vector part.
        y: Second component of the vector part.
        z: Third component of the vector part.
        w: Scalar part.
    """

    x: float
    y: float
    z: float
    w: float

    def __post_init__(self) -> None:
        """Check the values.

        Raises:
            ValueError: If the length of the quaternion is not 1.
        """
        length = math.hypot(self.x, self.y, self.z, self.w)
        if not math.isclose(length, 1.0, abs_tol=UNIT_LENGTH_TOLERANCE):
            msg = f"orientation must be a unit quaternion, got {self}"
            raise ValueError(msg)

    @classmethod
    def from_heading(cls, heading: float) -> Self:
        """Create the orientation of a vehicle that does not tilt.

        Args:
            heading: Direction of the nose in radians; 0 is east, positive values turn
                left.

        Returns:
            New orientation.
        """
        return cls(x=0.0, y=0.0, z=math.sin(heading / 2), w=math.cos(heading / 2))

    @property
    def heading(self) -> float:
        """Direction of the nose on the map in radians; 0 is east."""
        return math.atan2(
            2 * (self.x * self.y + self.z * self.w),
            1 - 2 * (self.y * self.y + self.z * self.z),
        )
