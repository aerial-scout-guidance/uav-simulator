"""Limiting of values to a range."""


def clamp_magnitude(value: float, limit: float) -> float:
    """Bring a value into the range from `-limit` to `limit`.

    Args:
        value: Value to limit.
        limit: Highest allowed distance from zero.

    Returns:
        The value itself or the nearer end of the range.
    """
    return min(max(value, -limit), limit)
