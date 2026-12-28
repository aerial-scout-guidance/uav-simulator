"""Main window of the simulator."""

import logging

import pyray as rl

from uavsim.geometry.transform import Transform
from uavsim.viewer.camera import OrbitCamera
from uavsim.viewer.controls.base import Controls
from uavsim.viewer.step_timer import StepTimer
from uavsim.viewer.terrain_view import TerrainView
from uavsim.viewer.vehicle_view import blend_transforms, draw_vehicle
from uavsim.world.world import World

WINDOW_TITLE = "UAV simulator"

logger = logging.getLogger(__name__)


class SimulatorWindow:
    """Desktop window that runs and draws the simulation until the user closes it."""

    def __init__(
        self,
        world: World,
        camera: OrbitCamera,
        controls: Controls,
        user_vehicle: str,
        *,
        width: int = 1280,
        height: int = 720,
        max_fps: int = 60,
    ) -> None:
        """Store the window settings; the window opens in `run`.

        Args:
            world: World to run and show.
            camera: Camera that the scene is viewed through.
            controls: Input device of the user.
            user_vehicle: Name of the vehicle that the user flies; the camera follows it.
            width: Window width in pixels.
            height: Window height in pixels.
            max_fps: Upper limit of drawn frames per second.
        """
        self._world = world
        self._camera = camera
        self._controls = controls
        self._user_vehicle = user_vehicle
        self._previous_transforms = self._read_transforms()
        self._step_timer = StepTimer(world.time_step)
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
                transforms = self._advance_world()
                self._move_camera(transforms[self._user_vehicle])
                self._draw_frame(terrain_view, transforms)
            terrain_view.unload()
        finally:
            rl.close_window()
            logger.info("Window closed")

    def _advance_world(self) -> dict[str, Transform]:
        user_vehicle = self._world.vehicles[self._user_vehicle]
        user_vehicle.steer(self._controls.read_control_input())
        for _ in range(self._step_timer.count_steps(rl.get_frame_time())):
            self._previous_transforms = self._read_transforms()
            self._world.step()
        # Frames fall between steps; drawing only full steps would look jerky.
        return {
            name: blend_transforms(
                self._previous_transforms[name], transform, self._step_timer.progress
            )
            for name, transform in self._read_transforms().items()
        }

    def _read_transforms(self) -> dict[str, Transform]:
        return {
            name: vehicle.transform for name, vehicle in self._world.vehicles.items()
        }

    def _move_camera(self, followed: Transform) -> None:
        motion = self._controls.read_camera_motion(rl.get_frame_time())
        self._camera.orbit(motion.right, motion.up)
        self._camera.zoom(motion.zoom)
        self._camera.follow(followed.position, followed.orientation.heading)

    def _draw_frame(
        self, terrain_view: TerrainView, transforms: dict[str, Transform]
    ) -> None:
        rl.begin_drawing()
        rl.clear_background(rl.SKYBLUE)
        rl.begin_mode_3d(self._camera.build_camera())
        terrain_view.draw()
        for transform in transforms.values():
            draw_vehicle(transform)
        rl.end_mode_3d()
        rl.draw_fps(10, 10)
        rl.end_drawing()
