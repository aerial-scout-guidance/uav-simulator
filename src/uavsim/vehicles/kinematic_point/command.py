"""Command of the kinematic point."""

from dataclasses import dataclass

from uavsim.utils.validation import require_finite_values


@dataclass(frozen=True, kw_only=True)
class KinematicPointCommand:
    """Velocity requested from the point, relative to its nose and not to the map.

    Attributes:
        forward: Speed forward in metres per second.
        left: Speed to the left in metres per second.
        up: Speed up in metres per second.
        yaw_rate: Turning speed in radians per second; positive values turn left.
    """

    forward: float = 0.0
    left: float = 0.0
    up: float = 0.0
    yaw_rate: float = 0.0

    def __post_init__(self) -> None:
        """Reject values that are infinite or NaN."""
        require_finite_values(
            forward=self.forward, left=self.left, up=self.up, yaw_rate=self.yaw_rate
        )
