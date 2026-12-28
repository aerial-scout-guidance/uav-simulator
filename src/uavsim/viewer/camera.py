"""Camera of the viewer."""

import math

import pyray as rl

from uavsim.geometry.position import Position
from uavsim.viewer.axes import to_raylib_axes

FIELD_OF_VIEW_DEG = 45.0
ZOOM_PER_STEP = 0.9
MIN_DISTANCE = 5.0
MAX_DISTANCE = 1000.0
MIN_ELEVATION = math.radians(5.0)
MAX_ELEVATION = math.radians(89.0)
START_ELEVATION = math.radians(20.0)
NORTH = math.radians(90.0)
MAP_CENTRE = Position(0.0, 0.0, 0.0)


class OrbitCamera:
    """Camera that stays behind a target and always looks at it.

    The user can move it around the target; it keeps that angle when the target turns.
    """

    def __init__(
        self,
        distance: float,
        target: Position = MAP_CENTRE,
        heading: float = NORTH,
    ) -> None:
        """Place the camera behind the target.

        Args:
            distance: Distance from the target in metres.
            target: Point to look at.
            heading: Direction that the target faces, in radians; 0 is east.
        """
        self._distance = distance
        self._target = target
        self._heading = heading
        self._angle_from_behind = 0.0
        self._elevation = START_ELEVATION

    @property
    def position(self) -> Position:
        """Place of the camera in the world."""
        azimuth = self._heading + math.pi + self._angle_from_behind
        horizontal = self._distance * math.cos(self._elevation)
        return Position(
            x=self._target.x + horizontal * math.cos(azimuth),
            y=self._target.y + horizontal * math.sin(azimuth),
            z=self._target.z + self._distance * math.sin(self._elevation),
        )

    def follow(self, target: Position, heading: float) -> None:
        """Move and turn together with the target.

        Args:
            target: Point to look at.
            heading: Direction that the target faces, in radians; 0 is east.
        """
        self._target = target
        self._heading = heading

    def orbit(self, right: float, up: float) -> None:
        """Move the camera around the target; the height angle is limited.

        Args:
            right: Angle to move to the right in radians.
            up: Angle to move up in radians.
        """
        self._angle_from_behind += right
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
        position, target = self.position, self._target
        return rl.Camera3D(
            to_raylib_axes(position.x, position.y, position.z),
            to_raylib_axes(target.x, target.y, target.z),
            to_raylib_axes(0.0, 0.0, 1.0),
            FIELD_OF_VIEW_DEG,
            rl.CameraProjection.CAMERA_PERSPECTIVE,
        )
