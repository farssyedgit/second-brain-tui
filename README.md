# second-brain-tui

A terminal-based note-taking app built with [Textual](https://textual.textualize.io/). Two-pane layout: browse notes on the left, view/edit markdown on the right.

## Installation

```bash
git clone <repo-url>
cd second-brain-tui
uv sync
```

## Usage

```bash
uv run second_brain_tui                          # launch TUI
uv run --env-file .env second_brain_tui          # with dev settings
uv run python -m second_brain_tui                # as module
```

## Environment Variables

| Variable    | Default                  | Description                        |
|-------------|--------------------------|-------------------------------------|
| `LOG_LEVEL` | `INFO`                   | Console log level (DEBUG, INFO, …) |
| `LOG_FILE`  | `app.log`                | Path to the log file               |
| `NOTES_DIR` | `~/second_brain/notes`   | Directory for .md note files       |

Copy `.env.example` to `.env` for development defaults.

## Testing

```bash
uv run pytest                # run all tests
uv run pytest --cov          # with coverage (80% minimum)
```

## Documentation

```bash
uv run python scripts/serve_docs.py   # live-serve docs
uv run mkdocs build                    # build static site
```
