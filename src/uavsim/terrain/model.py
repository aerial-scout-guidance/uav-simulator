"""Shape of the ground."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from uavsim.utils.validation import require_positive_values

GRID_DIMENSIONS = 2
MIN_NODES_PER_SIDE = 2


@dataclass(frozen=True, eq=False)
class Terrain:
    """Ground given by heights on a regular grid, centred on the world origin (ADR-0003).

    Attributes:
        heights: Heights of the grid nodes in metres, indexed as `[iy, ix]`. Rows go
            from south to north and columns from west to east.
        spacing: Distance between neighbouring nodes in metres.
    """

    heights: NDArray[np.float64]
    spacing: float

    def __post_init__(self) -> None:
        """Check the grid and keep a read-only copy of it.

        Raises:
            ValueError: If the grid is smaller than 2x2, a height is not finite or
                the spacing is not positive.
        """
        heights = np.array(self.heights, dtype=np.float64)
        if heights.ndim != GRID_DIMENSIONS or min(heights.shape) < MIN_NODES_PER_SIDE:
            msg = f"heights must be a grid of at least 2x2 nodes, got {heights.shape}"
            raise ValueError(msg)
        if not np.isfinite(heights).all():
            msg = "heights must be finite"
            raise ValueError(msg)
        require_positive_values(spacing=self.spacing)
        heights.setflags(write=False)
        object.__setattr__(self, "heights", heights)

    @property
    def size_x(self) -> float:
        """Length from west to east in metres."""
        return (self.heights.shape[1] - 1) * self.spacing

    @property
    def size_y(self) -> float:
        """Length from south to north in metres."""
        return (self.heights.shape[0] - 1) * self.spacing

    def contains(self, x: float, y: float) -> bool:
        """Check whether a point lies on the terrain.

        Args:
            x: Position to the east in metres.
            y: Position to the north in metres.

        Returns:
            True for points on the terrain, including its edges.
        """
        return abs(x) <= self.size_x / 2 and abs(y) <= self.size_y / 2

    def height(self, x: float, y: float) -> float:
        """Interpolate the ground height from the four surrounding nodes.

        Args:
            x: Position to the east in metres.
            y: Position to the north in metres.

        Returns:
            Ground height in metres.

        Raises:
            ValueError: If the point lies off the terrain.
        """
        if not self.contains(x, y):
            msg = f"point ({x}, {y}) lies off the terrain"
            raise ValueError(msg)
        rows, columns = self.heights.shape
        ix, east = self._locate(x + self.size_x / 2, columns)
        iy, north = self._locate(y + self.size_y / 2, rows)
        cell = self.heights[iy : iy + 2, ix : ix + 2]
        south_edge, north_edge = cell[:, 0] * (1 - east) + cell[:, 1] * east
        return float(south_edge * (1 - north) + north_edge * north)

    def heights_at(
        self, x: NDArray[np.float64], y: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        """Interpolate the ground height at many points at once, like `height`.

        Args:
            x: Positions to the east in metres.
            y: Positions to the north in metres, in an array of the same shape.

        Returns:
            Ground heights in metres, in an array of the same shape.

        Raises:
            ValueError: If the shapes differ or any point lies off the terrain.
        """
        if x.shape != y.shape:
            msg = f"x and y must have the same shape, got {x.shape} and {y.shape}"
            raise ValueError(msg)
        inside = (np.abs(x) <= self.size_x / 2) & (np.abs(y) <= self.size_y / 2)
        if not inside.all():
            msg = f"{np.count_nonzero(~inside)} of {x.size} points lie off the terrain"
            raise ValueError(msg)
        rows, columns = self.heights.shape
        ix, east = self._locate_many(x + self.size_x / 2, columns)
        iy, north = self._locate_many(y + self.size_y / 2, rows)
        south_edge = self.heights[iy, ix] * (1 - east) + self.heights[iy, ix + 1] * east
        north_edge = (
            self.heights[iy + 1, ix] * (1 - east) + self.heights[iy + 1, ix + 1] * east
        )
        return south_edge * (1 - north) + north_edge * north

    def _locate(self, offset: float, nodes: int) -> tuple[int, float]:
        position = offset / self.spacing
        # A point on the last node belongs to the last cell.
        cell = min(int(position), nodes - 2)
        return cell, position - cell

    def _locate_many(
        self, offsets: NDArray[np.float64], nodes: int
    ) -> tuple[NDArray[np.intp], NDArray[np.float64]]:
        positions = offsets / self.spacing
        cells = np.minimum(positions.astype(np.intp), nodes - 2)
        return cells, positions - cells
