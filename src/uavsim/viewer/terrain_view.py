"""Drawing of the terrain."""

import logging

import numpy as np
import pyray as rl
from numpy.typing import NDArray
from raylib import ffi

from uavsim.terrain.model import Terrain
from uavsim.viewer.axes import points_to_raylib_axes, to_raylib_axes

LOWEST_COLOR = np.array([96.0, 150.0, 76.0])
HIGHEST_COLOR = np.array([158.0, 128.0, 92.0])
LIGHT_DIRECTION = np.array([-0.6, -0.3, 0.74])
SHADOW_BRIGHTNESS = 0.35
MIN_HEIGHT_RANGE = 1.0

logger = logging.getLogger(__name__)


def build_triangles(terrain: Terrain) -> NDArray[np.float64]:
    """Split every grid cell of the terrain into two triangles.

    Args:
        terrain: Terrain to convert.

    Returns:
        Corners in world axes with shape `(triangles, 3, 3)`, counter-clockwise when
        seen from above.
    """
    rows, columns = terrain.heights.shape
    x = np.arange(columns) * terrain.spacing - terrain.size_x / 2
    y = np.arange(rows) * terrain.spacing - terrain.size_y / 2
    nodes = np.stack([*np.meshgrid(x, y), terrain.heights], axis=-1)

    south_west, south_east = nodes[:-1, :-1], nodes[:-1, 1:]
    north_west, north_east = nodes[1:, :-1], nodes[1:, 1:]
    corners = [
        *(south_west, south_east, north_east),
        *(south_west, north_east, north_west),
    ]
    return np.stack(corners, axis=2).reshape(-1, 3, 3)


def color_triangles(triangles: NDArray[np.float64]) -> NDArray[np.uint8]:
    """Color triangles by their height and by how much light they get.

    Args:
        triangles: Corners in world axes with shape `(triangles, 3, 3)`.

    Returns:
        One RGBA color per triangle, with shape `(triangles, 4)`.
    """
    heights = triangles[:, :, 2].mean(axis=1)
    # On flat ground the range would be zero or only rounding noise.
    height_range = max(float(np.ptp(heights)), MIN_HEIGHT_RANGE)
    level = ((heights - heights.min()) / height_range)[:, np.newaxis]
    base = LOWEST_COLOR + (HIGHEST_COLOR - LOWEST_COLOR) * level

    first, second, third = np.moveaxis(triangles, 1, 0)
    normals = np.cross(second - first, third - first)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    light = np.clip(normals @ LIGHT_DIRECTION, 0.0, 1.0)[:, np.newaxis]
    rgb = base * (SHADOW_BRIGHTNESS + (1.0 - SHADOW_BRIGHTNESS) * light)

    opaque = np.full((len(rgb), 1), 255.0)
    return np.hstack([rgb, opaque]).astype(np.uint8)


class TerrainView:
    """Terrain stored on the graphics card and ready to draw."""

    def __init__(self, terrain: Terrain) -> None:
        """Send the terrain to the graphics card; the window must be open.

        Args:
            terrain: Terrain to draw.
        """
        triangles = build_triangles(terrain)
        colors = np.repeat(color_triangles(triangles), 3, axis=0)
        vertices = points_to_raylib_axes(triangles).astype(np.float32)

        mesh = rl.Mesh()
        mesh.triangleCount = len(triangles)
        mesh.vertexCount = len(triangles) * 3
        mesh.vertices = ffi.from_buffer("float *", vertices)
        # The raylib type stubs wrongly describe the colors as bytes.
        mesh.colors = ffi.from_buffer("unsigned char *", colors)  # pyrefly: ignore[bad-assignment]
        rl.upload_mesh(mesh, False)
        # The arrays belong to numpy, so raylib must not free them with the model.
        mesh.vertices = ffi.NULL
        mesh.colors = ffi.NULL  # pyrefly: ignore[bad-assignment]
        self._model = rl.load_model_from_mesh(mesh)
        logger.debug("Terrain sent to graphics card triangles=%d", len(triangles))

    def draw(self) -> None:
        """Draw the terrain; call it in 3D mode."""
        rl.draw_model(self._model, to_raylib_axes(0.0, 0.0, 0.0), 1.0, rl.WHITE)

    def unload(self) -> None:
        """Free the graphics card memory; call it before the window closes."""
        rl.unload_model(self._model)
        logger.debug("Terrain removed from graphics card")
