"""Entry point of the desktop simulator."""

import logging
import math
from pathlib import Path

from uavsim.geometry.position import Position
from uavsim.terrain.generators.gaussian_hill import GaussianHillGenerator
from uavsim.utils.logging_setup import configure_logging
from uavsim.vehicles.base.velocity_limits import VelocityLimits
from uavsim.vehicles.kinematic_point.vehicle import KinematicPoint
from uavsim.viewer.camera import OrbitCamera
from uavsim.viewer.controls.keyboard import KeyboardControls, KeyboardMapping
from uavsim.viewer.window import SimulatorWindow
from uavsim.world.world import World

LOG_DIR = Path("logs")
SCOUT = "scout"

logger = logging.getLogger(__name__)


def main() -> None:
    """Configure logging and open the simulator window."""
    log_file = configure_logging(LOG_DIR)
    logger.info("Logging to file path=%s", log_file)
    terrain_generator = GaussianHillGenerator(
        size=200.0, spacing=2.0, peak_height=50.0, radius=25.0, summit=(40.0, 30.0)
    )
    terrain = terrain_generator.generate()
    limits = VelocityLimits(horizontal=15.0, vertical=8.0, yaw_rate=math.radians(90.0))
    scout = KinematicPoint(Position(0.0, -70.0, 15.0), math.radians(90.0), limits)
    world = World(terrain, {SCOUT: scout})
    camera = OrbitCamera(distance=15.0)
    controls = KeyboardControls(KeyboardMapping())
    SimulatorWindow(world, camera, controls, SCOUT).run()
