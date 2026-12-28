"""Controls for the keyboard and mouse."""

import math
from dataclasses import dataclass
from typing import override

import pyray as rl

from uavsim.vehicles.base.control_input import ControlInput
from uavsim.viewer.controls.base import CameraMotion, Controls

RADIANS_PER_PIXEL = 0.005
ORBIT_SPEED = math.radians(90.0)
ZOOM_STEPS_PER_SECOND = 8.0


@dataclass(frozen=True)
class KeyboardMapping:
    """Keys of all actions; any key of a tuple triggers the action.

    Every key belongs here, so that one key never gets two meanings.
    """

    fly_forward: tuple[int, ...] = (rl.KeyboardKey.KEY_W,)
    fly_back: tuple[int, ...] = (rl.KeyboardKey.KEY_S,)
    fly_left: tuple[int, ...] = (rl.KeyboardKey.KEY_A,)
    fly_right: tuple[int, ...] = (rl.KeyboardKey.KEY_D,)
    fly_up: tuple[int, ...] = (rl.KeyboardKey.KEY_SPACE,)
    fly_down: tuple[int, ...] = (rl.KeyboardKey.KEY_LEFT_SHIFT,)
    turn_left: tuple[int, ...] = (rl.KeyboardKey.KEY_Q,)
    turn_right: tuple[int, ...] = (rl.KeyboardKey.KEY_E,)
    camera_left: tuple[int, ...] = (rl.KeyboardKey.KEY_LEFT,)
    camera_right: tuple[int, ...] = (rl.KeyboardKey.KEY_RIGHT,)
    camera_up: tuple[int, ...] = (rl.KeyboardKey.KEY_UP,)
    camera_down: tuple[int, ...] = (rl.KeyboardKey.KEY_DOWN,)
    zoom_in: tuple[int, ...] = (
        rl.KeyboardKey.KEY_EQUAL,
        rl.KeyboardKey.KEY_KP_ADD,
    )
    zoom_out: tuple[int, ...] = (
        rl.KeyboardKey.KEY_MINUS,
        rl.KeyboardKey.KEY_KP_SUBTRACT,
    )


class KeyboardControls(Controls):
    """Keyboard with a mouse."""

    def __init__(self, mapping: KeyboardMapping) -> None:
        """Use the given keys.

        Args:
            mapping: Keys assigned to the actions.
        """
        self._mapping = mapping

    @override
    def read_camera_motion(self, frame_time: float) -> CameraMotion:
        keys = self._mapping
        turn = ORBIT_SPEED * frame_time
        right = turn * self._direction(keys.camera_right, keys.camera_left)
        up = turn * self._direction(keys.camera_up, keys.camera_down)
        zoom = (
            ZOOM_STEPS_PER_SECOND
            * frame_time
            * self._direction(keys.zoom_in, keys.zoom_out)
        )
        if rl.is_mouse_button_down(rl.MouseButton.MOUSE_BUTTON_LEFT):
            drag = rl.get_mouse_delta()
            # The scene follows the mouse, so the camera moves the opposite way.
            right -= drag.x * RADIANS_PER_PIXEL
            up += drag.y * RADIANS_PER_PIXEL
        return CameraMotion(right, up, zoom + rl.get_mouse_wheel_move())

    @override
    def read_control_input(self) -> ControlInput:
        keys = self._mapping
        return ControlInput(
            forward=self._direction(keys.fly_forward, keys.fly_back),
            left=self._direction(keys.fly_left, keys.fly_right),
            up=self._direction(keys.fly_up, keys.fly_down),
            turn_left=self._direction(keys.turn_left, keys.turn_right),
        )

    def _direction(self, positive: tuple[int, ...], negative: tuple[int, ...]) -> int:
        return self._is_down(positive) - self._is_down(negative)

    def _is_down(self, keys: tuple[int, ...]) -> bool:
        return any(rl.is_key_down(key) for key in keys)
