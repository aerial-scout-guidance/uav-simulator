"""Highest speeds of a vehicle."""

from dataclasses import dataclass

from uavsim.utils.validation import require_positive_values


@dataclass(frozen=True, kw_only=True)
class VelocityLimits:
    """Highest speeds of a vehicle.

    Attributes:
        horizontal: Speed forward, back and to each side in metres per second.
        vertical: Speed up and down in metres per second.
        yaw_rate: Turning speed in radians per second.
    """

    horizontal: float
    vertical: float
    yaw_rate: float

    def __post_init__(self) -> None:
        """Reject limits that are not positive."""
        require_positive_values(
            horizontal=self.horizontal,
            vertical=self.vertical,
            yaw_rate=self.yaw_rate,
        )
