"""Logging configuration shared by all entry points."""

import copy
import logging
import sys
import time
from pathlib import Path
from typing import override

ENTRY_FORMAT = "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)-20s | %(message)s"
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
FILE_NAME_FORMAT = "%Y-%m-%d_%H-%M-%S.log"
PACKAGE_PREFIX = "uavsim."

RESET = "\033[0m"
LEVEL_COLORS = {
    logging.DEBUG: "\033[90m",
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
    """Formatter that colors the whole entry by its level; INFO stays plain."""

    @override
    def format(self, record: logging.LogRecord) -> str:
        text = super().format(record)
        color = LEVEL_COLORS.get(record.levelno)
        return f"{color}{text}{RESET}" if color else text


def configure_logging(log_dir: Path, level: int = logging.INFO) -> Path:
    """Send log records of the whole program to the console and to a new file.

    Call it once, at the start of an entry point.

    Args:
        log_dir: Directory for log files; created when it does not exist.
        level: Lowest level that is recorded, for example `logging.DEBUG`.

    Returns:
        Path of the log file of this run.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / time.strftime(FILE_NAME_FORMAT)

    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(ColorFormatter() if sys.stderr.isatty() else EntryFormatter())

    file = logging.FileHandler(log_file, encoding="utf-8")
    file.setFormatter(EntryFormatter())

    logging.basicConfig(level=level, handlers=[console, file])
    return log_file
