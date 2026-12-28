"""Smoke test of the desktop simulator."""

from pathlib import Path

import pyray as rl
import pytest

from uavsim.viewer import main


@pytest.mark.render
def test_simulator_opens_draws_and_closes(monkeypatch: pytest.MonkeyPatch) -> None:
    window_states: list[bool] = []

    def close_after_three_frames() -> bool:
        window_states.append(rl.is_window_ready())
        return len(window_states) > 3

    def skip_logging(log_dir: Path) -> Path:
        return log_dir

    monkeypatch.setattr(main, "configure_logging", skip_logging)
    monkeypatch.setattr(rl, "window_should_close", close_after_three_frames)
    rl.set_config_flags(rl.ConfigFlags.FLAG_WINDOW_HIDDEN)

    main.main()

    assert window_states == [True] * 4
    assert not rl.is_window_ready()
