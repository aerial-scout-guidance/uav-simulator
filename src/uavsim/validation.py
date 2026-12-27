"""Checks of parameter values."""

import math


def require_positive(name: str, value: float) -> None:
    """Reject a value that is not a finite positive number.

    Args:
        name: Name of the parameter, used in the error message.
        value: Value to check.

    Raises:
        ValueError: If the value is zero, negative, infinite or NaN.
    """
    if not (math.isfinite(value) and value > 0):
        msg = f"{name} must be finite and positive, got {value}"
        raise ValueError(msg)
