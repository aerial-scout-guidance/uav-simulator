"""Logging configuration shared by all entry points."""

import copy
import logging
import sys
import time
from pathlib import Path
from types import TracebackType
from typing import override

import colorama

ENTRY_FORMAT = "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)-32s | %(message)s"
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
FILE_NAME_FORMAT = "%Y-%m-%d_%H-%M-%S.log"
PACKAGE_PREFIX = "uavsim."

logger = logging.getLogger(__name__)

RESET = "\033[0m"
LEVEL_COLORS = {
    logging.DEBUG: "\033[90m",
    logging.INFO: "\033[32m",
    logging.WARNING: "\033[33m",
    logging.ERROR: "\033[31m",
    logging.CRITICAL: "\033[1;31m",
}


class EntryFormatter(logging.Formatter):
    """Formatter that writes an entry in columns, without the package prefix."""

    def __init__(self) -> None:
        """Use the entry and time formats of the project."""
        super().__init__(ENTRY_FORMAT, TIME_FORMAT)

    @override
    def format(self, record: logging.LogRecord) -> str:
        # Handlers share the record, so only a copy can be changed.
        shortened = copy.copy(record)
        shortened.name = record.name.removeprefix(PACKAGE_PREFIX)
        return super().format(shortened)


class ColorFormatter(EntryFormatter):
    """Formatter that also colors the level name."""

    @override
    def format(self, record: logging.LogRecord) -> str:
        colored = copy.copy(record)
        color = LEVEL_COLORS.get(record.levelno, "")
        colored.levelname = f"{color}{record.levelname:<8}{RESET}"
        return super().format(colored)


def configure_logging(log_dir: Path, console_level: int = logging.INFO) -> Path:
    """Send log records of the whole program to the console and to a new file.

    The file gets every entry, also the ones that the console hides. An error that
    stops the program is recorded too. Call it once, at the start of an entry point.

    Args:
        log_dir: Directory for log files; created when it does not exist.
        console_level: Lowest level shown in the console, for example `logging.DEBUG`.

    Returns:
        Path of the log file of this run.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / time.strftime(FILE_NAME_FORMAT)

    # Older Windows consoles print color codes as text until this is called.
    colorama.just_fix_windows_console()
    console = logging.StreamHandler(sys.stderr)
    console.setLevel(console_level)
    console.setFormatter(ColorFormatter() if sys.stderr.isatty() else EntryFormatter())

    file = logging.FileHandler(log_file, encoding="utf-8")
    file.setFormatter(EntryFormatter())

    logging.basicConfig(level=logging.DEBUG, handlers=[console, file])
    sys.excepthook = _log_crash
    return log_file


def _log_crash(
    error_type: type[BaseException],
    error: BaseException,
    traceback: TracebackType | None,
) -> None:
    if issubclass(error_type, KeyboardInterrupt):
        logger.info("Stopped by the user")
        return
    logger.critical("Program crashed", exc_info=(error_type, error, traceback))
