"""Entry point of the desktop simulator."""

import logging
from pathlib import Path

from uavsim.logging_setup import configure_logging
from uavsim.terrain.generators.gaussian_hill import GaussianHillGenerator
from uavsim.viewer.camera import OrbitCamera
from uavsim.viewer.controls.keyboard import KeyboardControls, KeyboardMapping
from uavsim.viewer.window import SimulatorWindow
from uavsim.world import World

LOG_DIR = Path("logs")

logger = logging.getLogger(__name__)


def main() -> None:
    """Configure logging and open the simulator window."""
    log_file = configure_logging(LOG_DIR)
    logger.info("Logging to file path=%s", log_file)
    terrain_generator = GaussianHillGenerator(
        size=200.0, spacing=2.0, peak_height=50.0, radius=25.0, summit=(40.0, 30.0)
    )
    terrain = terrain_generator.generate()
    camera = OrbitCamera(distance=250.0)
    controls = KeyboardControls(KeyboardMapping())
    SimulatorWindow(World(terrain), camera, controls).run()
