"""Tests for app.py — logging configuration and console format."""

import pytest

from second_brain_tui.app import LEVEL_SHORT, console_format


class _Level:
    """Minimal stand-in for loguru's level record field."""

    def __init__(self, name):
        self.name = name


def _make_record(level_name="INFO"):
    return {"level": _Level(level_name)}


def test_console_format_returns_compact_string():
    record = _make_record("INFO")
    fmt = console_format(record)
    assert "INF" in fmt
    assert "|" in fmt


@pytest.mark.parametrize(
    "level,short",
    list(LEVEL_SHORT.items()),
)
def test_console_format_all_levels(level, short):
    record = _make_record(level)
    fmt = console_format(record)
    assert short in fmt


def test_console_format_unknown_level_falls_back_to_slice():
    record = _make_record("CUSTOM_LEVEL")
    fmt = console_format(record)
    assert "CUS" in fmt


def test_configure_logging_sets_handlers(tmp_path, monkeypatch):
    from loguru import logger

    from second_brain_tui.app import configure_logging

    log_file = tmp_path / "test_configure.log"
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("LOG_FILE", str(log_file))
    configure_logging()
    logger.info("test message")
    assert log_file.exists()
    assert "test message" in log_file.read_text()
