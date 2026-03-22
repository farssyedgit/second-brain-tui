# Usage

## Installation

Clone the repository and install dependencies:

```bash
uv sync
```

## Running

Via the CLI entrypoint (launches the TUI):

```bash
uv run second_brain_tui
uv run --env-file .env second_brain_tui
```

Or as a Python module:

```bash
uv run python -m second_brain_tui
```

## TUI Controls

| Key | Action |
|-----|--------|
| `q` | Quit the application |
| `n` | Create a new note |

- **Left sidebar**: scrollable list of notes. Click to view.
- **Create button**: opens the editor to write a new note.
- **Save / Cancel**: appear during editing.

## Environment Variables

| Variable    | Default                  | Description                          |
|-------------|--------------------------|--------------------------------------|
| `LOG_LEVEL` | `INFO`                   | Console log level (DEBUG, INFO, …)   |
| `LOG_FILE`  | `app.log`                | Path to the log file                 |
| `NOTES_DIR` | `~/second_brain/notes`   | Directory where .md notes are stored |

Copy `.env.example` to `.env` for development defaults, then run with `uv run --env-file .env`.
