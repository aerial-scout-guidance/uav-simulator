"""Controls for the DualSense (PS5) controller."""

from typing import override

from uavsim.vehicles.base.control_input import ControlInput
from uavsim.viewer.controls.base import CameraMotion, Controls


class DualSenseControls(Controls):
    """DualSense controller; the button mapping does not exist yet."""

    @override
    def read_camera_motion(self, frame_time: float) -> CameraMotion:
        raise NotImplementedError

    @override
    def read_control_input(self) -> ControlInput:
        raise NotImplementedError
