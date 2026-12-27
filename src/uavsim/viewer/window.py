"""Main window of the simulator."""

import logging

import pyray as rl

from uavsim.viewer.camera import OrbitCamera

WINDOW_TITLE = "UAV simulator"
GRID_CELLS = 20
GRID_CELL_SIZE = 10.0

logger = logging.getLogger(__name__)


class SimulatorWindow:
    """Desktop window that draws the simulation until the user closes it."""

    def __init__(
        self,
        camera: OrbitCamera,
        width: int = 1280,
        height: int = 720,
        max_fps: int = 60,
    ) -> None:
        """Store the window settings; the window opens in `run`.

        Args:
            camera: Camera that the scene is viewed through.
            width: Window width in pixels.
            height: Window height in pixels.
            max_fps: Upper limit of drawn frames per second.
        """
        self._camera = camera
        self._width = width
        self._height = height
        self._max_fps = max_fps

    def run(self) -> None:
        """Open the window and draw frames until the user closes it."""
        rl.set_trace_log_level(rl.TraceLogLevel.LOG_WARNING)
        rl.init_window(self._width, self._height, WINDOW_TITLE)
        rl.set_target_fps(self._max_fps)
        logger.info("Window opened width=%d height=%d", self._width, self._height)
        try:
            while not rl.window_should_close():
                self._move_camera()
                self._draw_frame()
        finally:
            rl.close_window()
            logger.info("Window closed")

    def _move_camera(self) -> None:
        if rl.is_mouse_button_down(rl.MouseButton.MOUSE_BUTTON_LEFT):
            drag = rl.get_mouse_delta()
            self._camera.drag(drag.x, drag.y)
        self._camera.zoom(rl.get_mouse_wheel_move())

    def _draw_frame(self) -> None:
        rl.begin_drawing()
        rl.clear_background(rl.SKYBLUE)
        rl.begin_mode_3d(self._camera.build_camera())
        rl.draw_grid(GRID_CELLS, GRID_CELL_SIZE)
        rl.end_mode_3d()
        rl.draw_fps(10, 10)
        rl.end_drawing()
