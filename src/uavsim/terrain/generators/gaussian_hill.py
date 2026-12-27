"""Terrain with a single smooth hill."""

import logging
import math
from dataclasses import dataclass
from typing import override

import numpy as np

from uavsim.terrain.generators.base import TerrainGenerator
from uavsim.terrain.model import Terrain
from uavsim.validation import require_positive

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GaussianHillGenerator(TerrainGenerator):
    """Creates a flat square terrain with one hill.

    Attributes:
        size: Side length of the terrain in metres, a multiple of `spacing`.
        spacing: Distance between neighbouring nodes in metres.
        peak_height: Height of the summit in metres.
        radius: Distance from the summit, in metres, at which the hill has 61% of its
            height (one standard deviation).
        summit: Position of the summit as (x, y) in metres.
    """

    size: float
    spacing: float
    peak_height: float
    radius: float
    summit: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        """Check the settings.

        Raises:
            ValueError: If a dimension is not positive, `size` is not a multiple of
                `spacing` or the summit position is not finite.
        """
        require_positive("size", self.size)
        require_positive("spacing", self.spacing)
        require_positive("peak_height", self.peak_height)
        require_positive("radius", self.radius)
        if not math.isclose(self._cells * self.spacing, self.size):
            msg = (
                f"size must be a multiple of spacing, "
                f"got {self.size} and {self.spacing}"
            )
            raise ValueError(msg)
        if not all(math.isfinite(coordinate) for coordinate in self.summit):
            msg = f"summit must be finite, got {self.summit}"
            raise ValueError(msg)

    @override
    def generate(self) -> Terrain:
        axis = np.linspace(-self.size / 2, self.size / 2, self._cells + 1)
        x, y = np.meshgrid(axis, axis)
        summit_x, summit_y = self.summit
        distance_squared = (x - summit_x) ** 2 + (y - summit_y) ** 2
        heights = self.peak_height * np.exp(-distance_squared / (2 * self.radius**2))
        terrain = Terrain(heights, self.spacing)
        logger.info("Terrain generated settings=%s", self)
        return terrain

    @property
    def _cells(self) -> int:
        return round(self.size / self.spacing)
