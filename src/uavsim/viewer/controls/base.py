"""Interface shared by all input devices of the viewer."""

from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

from uavsim.vehicles.base.control_input import ControlInput


@dataclass(frozen=True)
class CameraMotion:
    """Camera movement requested by the user during one frame.

    Attributes:
        right: Angle to move to the right in radians.
        up: Angle to move up in radians.
        zoom: Zoom steps; positive values move the camera closer.
    """

    right: float
    up: float
    zoom: float


class Controls(Protocol):
    """Input device that turns what the user does into actions."""

    @abstractmethod
    def read_camera_motion(self, frame_time: float) -> CameraMotion:
        """Read how the user moves the camera.

        Args:
            frame_time: Time since the previous frame in seconds.

        Returns:
            Camera movement for this frame.

        Raises:
            NotImplementedError: If the device does not define this method.
        """
        raise NotImplementedError

    @abstractmethod
    def read_control_input(self) -> ControlInput:
        """Read how the user flies the vehicle.

        Returns:
            Flight input at this moment.

        Raises:
            NotImplementedError: If the device does not define this method.
        """
        raise NotImplementedError
