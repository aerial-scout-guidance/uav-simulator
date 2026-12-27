"""Tests for the logging configuration."""

import logging
import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

import pytest

from uavsim.logging_setup import configure_logging


@contextmanager
def configured_logging(
    log_dir: Path, console_level: int = logging.INFO
) -> Generator[Path]:
    """Configure logging without the handlers that pytest adds for each test."""
    root = logging.getLogger()
    pytest_handlers, pytest_level = root.handlers[:], root.level
    root.handlers.clear()
    try:
        yield configure_logging(log_dir, console_level)
    finally:
        for handler in root.handlers:
            handler.close()
        root.handlers[:] = pytest_handlers
        root.setLevel(pytest_level)


def test_file_entry_splits_into_columns(tmp_path: Path) -> None:
    with configured_logging(tmp_path / "new" / "logs") as log_file:
        logging.getLogger("uavsim.world").info("Map loaded name=%s", "wzgórze")

    _, level, name, message = log_file.read_text("utf-8").rstrip().split(" | ", 3)

    assert level.strip() == "INFO"
    assert name.strip() == "world"
    assert message == "Map loaded name=wzgórze"


def test_messages_start_in_the_same_column(tmp_path: Path) -> None:
    with configured_logging(tmp_path) as log_file:
        logging.getLogger("uavsim.world").info("message")
        logging.getLogger("uavsim.viewer.window").warning("message")

    first, second = log_file.read_text("utf-8").splitlines()

    assert first.index("message") == second.index("message")


def test_console_hides_entries_that_file_keeps(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with configured_logging(tmp_path) as log_file:
        logging.getLogger("demo").debug("details")
        logging.getLogger("demo").info("milestone")

    console = capsys.readouterr().err
    assert "details" not in console
    assert "milestone" in console
    assert "details" in log_file.read_text("utf-8")


@pytest.mark.parametrize("is_terminal", [True, False])
def test_only_terminal_gets_colors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    is_terminal: bool,
) -> None:
    monkeypatch.setattr(sys.stderr, "isatty", lambda: is_terminal)
    with configured_logging(tmp_path) as log_file:
        logging.getLogger("demo").error("failed")

    assert ("\033[31m" in capsys.readouterr().err) is is_terminal
    assert "\033" not in log_file.read_text("utf-8")
