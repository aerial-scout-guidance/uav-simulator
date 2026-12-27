"""Main window of the simulator."""

import logging

import pyray as rl

from uavsim.viewer.camera import OrbitCamera
from uavsim.viewer.controls.base import Controls
from uavsim.viewer.terrain_view import TerrainView
from uavsim.world import World

WINDOW_TITLE = "UAV simulator"

logger = logging.getLogger(__name__)


class SimulatorWindow:
    """Desktop window that draws the simulation until the user closes it."""

    def __init__(
        self,
        world: World,
        camera: OrbitCamera,
        controls: Controls,
        *,
        width: int = 1280,
        height: int = 720,
        max_fps: int = 60,
    ) -> None:
        """Store the window settings; the window opens in `run`.

        Args:
            world: World to show.
            camera: Camera that the scene is viewed through.
            controls: Input device of the user.
            width: Window width in pixels.
            height: Window height in pixels.
            max_fps: Upper limit of drawn frames per second.
        """
        self._world = world
        self._camera = camera
        self._controls = controls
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
            terrain_view = TerrainView(self._world.terrain)
            while not rl.window_should_close():
                self._move_camera()
                self._draw_frame(terrain_view)
            terrain_view.unload()
        finally:
            rl.close_window()
            logger.info("Window closed")

    def _move_camera(self) -> None:
        motion = self._controls.read_camera_motion(rl.get_frame_time())
        self._camera.orbit(motion.right, motion.up)
        self._camera.zoom(motion.zoom)

    def _draw_frame(self, terrain_view: TerrainView) -> None:
        rl.begin_drawing()
        rl.clear_background(rl.SKYBLUE)
        rl.begin_mode_3d(self._camera.build_camera())
        terrain_view.draw()
        rl.end_mode_3d()
        rl.draw_fps(10, 10)
        rl.end_drawing()
