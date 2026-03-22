"""Textual TUI for second_brain_tui — two-pane note viewer/editor."""

from __future__ import annotations

import os
from datetime import UTC
from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Button,
    Footer,
    Header,
    Label,
    ListItem,
    ListView,
    MarkdownViewer,
    TextArea,
)


def get_notes_dir() -> Path:
    """Return the notes directory, creating it if needed."""
    notes_dir = Path(
        os.environ.get("NOTES_DIR", Path.home() / "second_brain" / "notes")
    ).expanduser()
    notes_dir.mkdir(parents=True, exist_ok=True)
    return notes_dir


def load_note_paths(notes_dir: Path) -> list[Path]:
    """Return sorted list of .md files in the notes directory."""
    return sorted(notes_dir.glob("*.md"))


class SecondBrainApp(App):
    """A two-pane TUI for browsing and creating markdown notes."""

    CSS = """
    #sidebar {
        width: 30;
        dock: left;
        height: 100%;
        border-right: solid $accent;
    }

    #note-list {
        height: 1fr;
    }

    #create-btn {
        width: 100%;
        margin: 1 0 0 0;
    }

    #main-content {
        height: 100%;
        width: 1fr;
    }

    #viewer {
        height: 1fr;
    }

    #editor {
        height: 1fr;
        display: none;
    }

    #edit-buttons {
        display: none;
        height: 3;
        align: center middle;
    }

    #edit-buttons Button {
        margin: 0 1;
    }

    .hidden {
        display: none;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("n", "new_note", "New note"),
    ]

    TITLE = "Second Brain"

    def compose(self) -> ComposeResult:
        """Build the two-pane layout."""
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield ListView(id="note-list")
                yield Button("Create", id="create-btn", variant="primary")
            with Vertical(id="main-content"):
                yield MarkdownViewer(
                    "Select a note or create a new one.",
                    id="viewer",
                    show_table_of_contents=False,
                )
                yield TextArea(id="editor")
                with Horizontal(id="edit-buttons"):
                    yield Button("Save", id="save-btn", variant="success")
                    yield Button("Cancel", id="cancel-btn", variant="error")
        yield Footer()

    def on_mount(self) -> None:
        """Populate the note list on startup."""
        self._refresh_note_list()

    def _refresh_note_list(self) -> None:
        """Scan the notes directory and populate the ListView."""
        note_list = self.query_one("#note-list", ListView)
        note_list.clear()
        notes_dir = get_notes_dir()
        paths = load_note_paths(notes_dir)
        for p in paths:
            item = ListItem(Label(p.stem))
            item.data = p  # type: ignore[attr-defined]
            note_list.append(item)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Display the selected note in the markdown viewer."""
        path: Path = event.item.data  # type: ignore[attr-defined]
        content = path.read_text(encoding="utf-8")
        viewer = self.query_one("#viewer", MarkdownViewer)
        viewer.document.update(content)
        self._exit_edit_mode()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle Create, Save, and Cancel button presses."""
        if event.button.id == "create-btn":
            self._enter_edit_mode()
        elif event.button.id == "save-btn":
            self._save_note()
        elif event.button.id == "cancel-btn":
            self._exit_edit_mode()

    def action_new_note(self) -> None:
        """Keybinding action for creating a new note."""
        self._enter_edit_mode()

    def _enter_edit_mode(self) -> None:
        """Show editor and edit buttons, hide viewer."""
        self.query_one("#viewer").styles.display = "none"
        editor = self.query_one("#editor", TextArea)
        editor.styles.display = "block"
        editor.text = ""
        editor.focus()
        self.query_one("#edit-buttons").styles.display = "block"

    def _exit_edit_mode(self) -> None:
        """Hide editor and edit buttons, show viewer."""
        self.query_one("#editor").styles.display = "none"
        self.query_one("#edit-buttons").styles.display = "none"
        self.query_one("#viewer").styles.display = "block"

    def _save_note(self) -> None:
        """Write editor content to a new .md file and refresh the list."""
        editor = self.query_one("#editor", TextArea)
        content = editor.text.strip()
        if not content:
            return

        # Derive filename from first line or use a timestamp
        first_line = content.split("\n", 1)[0].strip().lstrip("# ").strip()
        if first_line:
            slug = (
                first_line.lower().replace(" ", "-").encode("ascii", "ignore").decode()
            )
            slug = "".join(c for c in slug if c.isalnum() or c == "-")[:50]
        else:
            from datetime import datetime

            slug = datetime.now(tz=UTC).strftime("%Y%m%d-%H%M%S")

        notes_dir = get_notes_dir()
        path = notes_dir / f"{slug}.md"

        # Avoid overwriting existing files
        counter = 1
        while path.exists():
            path = notes_dir / f"{slug}-{counter}.md"
            counter += 1

        path.write_text(content, encoding="utf-8")
        self._refresh_note_list()
        self._exit_edit_mode()

        # Show the newly created note
        viewer = self.query_one("#viewer", MarkdownViewer)
        viewer.document.update(content)
