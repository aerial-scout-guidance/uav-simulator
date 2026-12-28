"""Position in the world."""

from dataclasses import dataclass

from uavsim.utils.validation import require_finite_values


@dataclass(frozen=True)
class Position:
    """Point in the world.

    Attributes:
        x: Distance to the east of the map centre in metres.
        y: Distance to the north of the map centre in metres.
        z: Height in metres.
    """

    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        """Reject coordinates that are infinite or NaN."""
        require_finite_values(x=self.x, y=self.y, z=self.z)
