"""Tests for the keyboard and mouse controls."""

from dataclasses import astuple

import pyray as rl
import pytest

from uavsim.vehicles.base.control_input import ControlInput
from uavsim.viewer.controls.base import CameraMotion
from uavsim.viewer.controls.keyboard import (
    ORBIT_SPEED,
    KeyboardControls,
    KeyboardMapping,
)


class FakeInput:
    """Replacement for the raylib input functions."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Start with no keys pressed and the mouse at rest."""
        self.keys: set[int] = set()
        self.drag: tuple[float, float] | None = None
        self.wheel = 0.0
        monkeypatch.setattr(rl, "is_key_down", self._is_key_down)
        monkeypatch.setattr(rl, "is_mouse_button_down", self._is_button_down)
        monkeypatch.setattr(
            rl, "get_mouse_delta", lambda: rl.Vector2(*(self.drag or (0.0, 0.0)))
        )
        monkeypatch.setattr(rl, "get_mouse_wheel_move", lambda: self.wheel)

    def _is_key_down(self, key: int) -> bool:
        return key in self.keys

    def _is_button_down(self, _button: int) -> bool:
        return self.drag is not None


@pytest.fixture
def user_input(monkeypatch: pytest.MonkeyPatch) -> FakeInput:
    return FakeInput(monkeypatch)


def read(frame_time: float = 0.1) -> CameraMotion:
    return KeyboardControls(KeyboardMapping()).read_camera_motion(frame_time)


@pytest.mark.usefixtures("user_input")
def test_camera_rests_without_input() -> None:
    assert read() == CameraMotion(right=0.0, up=0.0, zoom=0.0)


@pytest.mark.parametrize(
    ("key", "right", "up"),
    [
        (rl.KeyboardKey.KEY_RIGHT, 1, 0),
        (rl.KeyboardKey.KEY_LEFT, -1, 0),
        (rl.KeyboardKey.KEY_UP, 0, 1),
        (rl.KeyboardKey.KEY_DOWN, 0, -1),
    ],
)
def test_arrow_moves_camera_its_way(
    user_input: FakeInput, key: int, right: int, up: int
) -> None:
    user_input.keys = {key}
    turn = ORBIT_SPEED * 0.1

    assert read(0.1) == CameraMotion(right * turn, up * turn, zoom=0.0)


def test_opposite_keys_cancel_out(user_input: FakeInput) -> None:
    user_input.keys = {rl.KeyboardKey.KEY_LEFT, rl.KeyboardKey.KEY_RIGHT}

    assert read().right == 0.0


def test_motion_is_proportional_to_frame_time(user_input: FakeInput) -> None:
    user_input.keys = {rl.KeyboardKey.KEY_RIGHT, rl.KeyboardKey.KEY_EQUAL}
    short, long = read(1 / 120), read(1 / 60)

    assert long.right == pytest.approx(2 * short.right)
    assert long.zoom == pytest.approx(2 * short.zoom)


@pytest.mark.parametrize(
    ("key", "closer"),
    [
        (rl.KeyboardKey.KEY_EQUAL, True),
        (rl.KeyboardKey.KEY_KP_ADD, True),
        (rl.KeyboardKey.KEY_MINUS, False),
        (rl.KeyboardKey.KEY_KP_SUBTRACT, False),
    ],
)
def test_zoom_keys(user_input: FakeInput, key: int, closer: bool) -> None:
    user_input.keys = {key}

    assert read().zoom != 0.0
    assert (read().zoom > 0.0) is closer


def test_scene_follows_mouse_and_wheel_zooms(user_input: FakeInput) -> None:
    user_input.drag = (50.0, 20.0)
    user_input.wheel = 1.0
    motion = read()

    assert motion.right < 0.0
    assert motion.up > 0.0
    assert motion.zoom == 1.0


@pytest.mark.parametrize(
    ("key", "control_input"),
    [
        (rl.KeyboardKey.KEY_W, ControlInput(forward=1.0)),
        (rl.KeyboardKey.KEY_S, ControlInput(forward=-1.0)),
        (rl.KeyboardKey.KEY_A, ControlInput(left=1.0)),
        (rl.KeyboardKey.KEY_D, ControlInput(left=-1.0)),
        (rl.KeyboardKey.KEY_SPACE, ControlInput(up=1.0)),
        (rl.KeyboardKey.KEY_LEFT_SHIFT, ControlInput(up=-1.0)),
        (rl.KeyboardKey.KEY_Q, ControlInput(turn_left=1.0)),
        (rl.KeyboardKey.KEY_E, ControlInput(turn_left=-1.0)),
    ],
)
def test_flight_keys(
    user_input: FakeInput, key: int, control_input: ControlInput
) -> None:
    user_input.keys = {key}

    assert KeyboardControls(KeyboardMapping()).read_control_input() == control_input


def test_no_key_has_two_meanings() -> None:
    keys = [key for action in astuple(KeyboardMapping()) for key in action]

    assert len(keys) == len(set(keys))
