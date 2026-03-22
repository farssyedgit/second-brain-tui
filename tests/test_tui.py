"""Tests for the Textual TUI."""

import pytest

from second_brain_tui.tui import SecondBrainApp, get_notes_dir, load_note_paths


def test_get_notes_dir_from_env(tmp_path, monkeypatch):
    d = tmp_path / "my_notes"
    monkeypatch.setenv("NOTES_DIR", str(d))
    result = get_notes_dir()
    assert result == d
    assert result.is_dir()


def test_load_note_paths_returns_sorted_md_files(tmp_path):
    (tmp_path / "beta.md").write_text("b")
    (tmp_path / "alpha.md").write_text("a")
    (tmp_path / "not_a_note.txt").write_text("x")
    paths = load_note_paths(tmp_path)
    assert [p.name for p in paths] == ["alpha.md", "beta.md"]


def test_load_note_paths_empty_dir(tmp_path):
    assert load_note_paths(tmp_path) == []


@pytest.mark.asyncio
async def test_app_launches(notes_dir):
    async with SecondBrainApp().run_test() as pilot:
        assert pilot.app.title == "Second Brain"


@pytest.mark.asyncio
async def test_note_list_shows_files(notes_dir):
    (notes_dir / "hello.md").write_text("# Hello")
    (notes_dir / "world.md").write_text("# World")

    async with SecondBrainApp().run_test() as pilot:
        from textual.widgets import ListView

        note_list = pilot.app.query_one("#note-list", ListView)
        assert len(note_list) == 2


@pytest.mark.asyncio
async def test_create_button_switches_to_edit_mode(notes_dir):
    async with SecondBrainApp().run_test() as pilot:
        await pilot.click("#create-btn")
        editor = pilot.app.query_one("#editor")
        assert editor.styles.display == "block"
        edit_buttons = pilot.app.query_one("#edit-buttons")
        assert edit_buttons.styles.display == "block"


@pytest.mark.asyncio
async def test_cancel_returns_to_view_mode(notes_dir):
    async with SecondBrainApp().run_test() as pilot:
        await pilot.click("#create-btn")
        await pilot.click("#cancel-btn")
        editor = pilot.app.query_one("#editor")
        assert editor.styles.display == "none"
        viewer = pilot.app.query_one("#viewer")
        assert viewer.styles.display == "block"


@pytest.mark.asyncio
async def test_save_creates_file(notes_dir):
    async with SecondBrainApp().run_test() as pilot:
        from textual.widgets import TextArea

        await pilot.click("#create-btn")
        editor = pilot.app.query_one("#editor", TextArea)
        editor.text = "# My Note\n\nSome content."
        await pilot.click("#save-btn")

        files = list(notes_dir.glob("*.md"))
        assert len(files) == 1
        assert "Some content." in files[0].read_text()


@pytest.mark.asyncio
async def test_save_empty_does_nothing(notes_dir):
    async with SecondBrainApp().run_test() as pilot:
        await pilot.click("#create-btn")
        # editor is empty by default
        await pilot.click("#save-btn")
        files = list(notes_dir.glob("*.md"))
        assert len(files) == 0


@pytest.mark.asyncio
async def test_selecting_note_shows_content(notes_dir):
    (notes_dir / "hello.md").write_text("# Hello World\n\nThis is a test note.")

    async with SecondBrainApp().run_test() as pilot:
        from textual.widgets import ListView

        note_list = pilot.app.query_one("#note-list", ListView)
        # Select the first item
        note_list.index = 0
        await pilot.pause()
        note_list.action_select_cursor()
        await pilot.pause()
        viewer = pilot.app.query_one("#viewer")
        assert viewer.styles.display == "block"


@pytest.mark.asyncio
async def test_save_duplicate_filename(notes_dir):
    """Saving a note with an existing slug appends a counter."""
    (notes_dir / "my-note.md").write_text("existing")

    async with SecondBrainApp().run_test() as pilot:
        from textual.widgets import TextArea

        await pilot.click("#create-btn")
        editor = pilot.app.query_one("#editor", TextArea)
        editor.text = "# My Note\n\nNew content."
        await pilot.click("#save-btn")

        files = sorted(notes_dir.glob("*.md"))
        assert len(files) == 2
        names = [f.name for f in files]
        assert "my-note.md" in names
        assert "my-note-1.md" in names


@pytest.mark.asyncio
async def test_new_note_keybinding(notes_dir):
    """Pressing 'n' opens the editor."""
    async with SecondBrainApp().run_test() as pilot:
        await pilot.press("n")
        editor = pilot.app.query_one("#editor")
        assert editor.styles.display == "block"
