"""Checks of parameter values."""

import math


def require_positive_values(**values: float) -> None:
    """Reject values that are not finite positive numbers.

    Args:
        **values: Values to check by their names, which appear in the error message.

    Raises:
        ValueError: If a value is zero, negative, infinite or NaN.
    """
    for name, value in values.items():
        if not (math.isfinite(value) and value > 0):
            msg = f"{name} must be finite and positive, got {value}"
            raise ValueError(msg)


def require_finite_values(**values: float) -> None:
    """Reject values that are not finite numbers.

    Args:
        **values: Values to check by their names, which appear in the error message.

    Raises:
        ValueError: If a value is infinite or NaN.
    """
    for name, value in values.items():
        if not math.isfinite(value):
            msg = f"{name} must be finite, got {value}"
            raise ValueError(msg)
