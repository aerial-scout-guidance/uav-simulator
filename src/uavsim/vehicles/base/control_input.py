"""Flight input that fits every vehicle."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class ControlInput:
    """How a person or an agent wants the vehicle to move.

    All values go from -1 to 1. Each vehicle decides what they mean for it.

    Attributes:
        forward: Forward or back.
        left: To the left or to the right.
        up: Up or down.
        turn_left: Turn to the left or to the right.
    """

    forward: float = 0.0
    left: float = 0.0
    up: float = 0.0
    turn_left: float = 0.0
