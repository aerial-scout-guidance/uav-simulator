"""Entry point of the desktop simulator."""

import logging
from pathlib import Path

from uavsim.logging_setup import configure_logging
from uavsim.viewer.camera import OrbitCamera
from uavsim.viewer.window import SimulatorWindow

LOG_DIR = Path("logs")

logger = logging.getLogger(__name__)


def main() -> None:
    """Configure logging and open the simulator window."""
    log_file = configure_logging(LOG_DIR)
    logger.info("Logging to file path=%s", log_file)
    SimulatorWindow(OrbitCamera(distance=250.0)).run()
