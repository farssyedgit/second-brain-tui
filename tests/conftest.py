"""Shared test fixtures."""

import pytest


@pytest.fixture(autouse=True)
def _test_log_file(tmp_path, monkeypatch):
    monkeypatch.setenv("LOG_FILE", str(tmp_path / "test.log"))


@pytest.fixture()
def notes_dir(tmp_path, monkeypatch):
    """Provide a temporary notes directory."""
    d = tmp_path / "notes"
    d.mkdir()
    monkeypatch.setenv("NOTES_DIR", str(d))
    return d
