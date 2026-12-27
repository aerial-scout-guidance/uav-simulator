"""Camera of the viewer."""

import math

import pyray as rl

from uavsim.viewer.axes import to_raylib_axes

FIELD_OF_VIEW_DEG = 45.0
ZOOM_PER_STEP = 0.9
MIN_DISTANCE = 10.0
MAX_DISTANCE = 1000.0
MIN_ELEVATION = math.radians(5.0)
MAX_ELEVATION = math.radians(89.0)


class OrbitCamera:
    """Camera that circles around a point and always looks at it.

    It starts south of the target, so north is up on the screen and east is on the
    right, like on a map.
    """

    def __init__(
        self,
        distance: float,
        target: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        """Place the camera south of the target.

        Args:
            distance: Distance from the target in metres.
            target: Point to look at, as (x, y, z) in world axes, in metres.
        """
        self._distance = distance
        self._target = target
        self._azimuth = math.radians(-90.0)
        self._elevation = math.radians(35.0)

    @property
    def position(self) -> tuple[float, float, float]:
        """Position of the camera as (x, y, z) in world axes, in metres."""
        x, y, z = self._target
        horizontal = self._distance * math.cos(self._elevation)
        return (
            x + horizontal * math.cos(self._azimuth),
            y + horizontal * math.sin(self._azimuth),
            z + self._distance * math.sin(self._elevation),
        )

    def orbit(self, right: float, up: float) -> None:
        """Move the camera around the target; the height angle is limited.

        Args:
            right: Angle to move to the right in radians.
            up: Angle to move up in radians.
        """
        self._azimuth += right
        self._elevation = min(max(self._elevation + up, MIN_ELEVATION), MAX_ELEVATION)

    def zoom(self, steps: float) -> None:
        """Move the camera closer to the target or away from it.

        Args:
            steps: Zoom steps, one per mouse wheel notch; positive values move the camera closer.
        """
        distance = self._distance * ZOOM_PER_STEP**steps
        self._distance = min(max(distance, MIN_DISTANCE), MAX_DISTANCE)

    def build_camera(self) -> rl.Camera3D:
        """Build the raylib camera for the current position.

        Returns:
            Perspective camera in raylib axes.
        """
        return rl.Camera3D(
            to_raylib_axes(*self.position),
            to_raylib_axes(*self._target),
            to_raylib_axes(0.0, 0.0, 1.0),
            FIELD_OF_VIEW_DEG,
            rl.CameraProjection.CAMERA_PERSPECTIVE,
        )
