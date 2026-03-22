# Architecture

## Module Dependency Graph

> No circular dependencies. All import paths are acyclic.

```mermaid
flowchart LR
    subgraph package["second_brain_tui"]
        direction LR

        subgraph entry["Entry Points"]
            MAIN["__main__.py"]
        end

        subgraph core["Core"]
            APP["app.py"]
            TUI["tui.py"]
            INIT["__init__.py"]
        end

        subgraph tests["Tests"]
            T_APP["test_app.py"]
            T_TUI["test_tui.py"]
            CONF["conftest.py"]
        end

        subgraph scripts["Scripts"]
            SERVE["serve_docs.py"]
        end
    end

    MAIN -->|"from app import main"| APP
    APP -->|"from tui import SecondBrainApp"| TUI
    T_APP -->|"from app import console_format"| APP
    T_TUI -->|"from tui import SecondBrainApp"| TUI

    subgraph external["External Packages"]
        LOGURU["loguru"]
        TEXTUAL["textual"]
        PYTEST["pytest"]
        MKDOCS["mkdocs"]
    end

    APP -.-> LOGURU
    TUI -.-> TEXTUAL
    CONF -.-> PYTEST
    SERVE -.-> MKDOCS

    classDef entry fill:#a8d8ea,stroke:#3a7ca5,color:#000
    classDef core fill:#f9e79f,stroke:#b7950b,color:#000
    classDef test fill:#d5f5e3,stroke:#1e8449,color:#000
    classDef script fill:#e8daef,stroke:#6c3483,color:#000
    classDef ext fill:#f2f3f4,stroke:#999,color:#555,stroke-dasharray:5 5

    class MAIN entry
    class APP,TUI,INIT core
    class T_APP,T_TUI,CONF test
    class SERVE script
    class LOGURU,TEXTUAL,PYTEST,MKDOCS ext
```

## TUI Component Tree

```mermaid
flowchart TD
    APP["SecondBrainApp"]
    APP --> HEADER["Header"]
    APP --> HORIZ["Horizontal"]
    APP --> FOOTER["Footer"]

    HORIZ --> SIDEBAR["Vertical #sidebar"]
    HORIZ --> CONTENT["Vertical #main-content"]

    SIDEBAR --> LISTVIEW["ListView #note-list"]
    SIDEBAR --> CREATE["Button 'Create'"]

    LISTVIEW --> ITEM1["ListItem (note 1)"]
    LISTVIEW --> ITEM2["ListItem (note 2)"]
    LISTVIEW --> ITEMN["ListItem (note N)"]

    CONTENT --> VIEWER["MarkdownViewer #viewer"]
    CONTENT --> EDITOR["TextArea #editor\n(hidden)"]
    CONTENT --> EDITBTNS["Horizontal #edit-buttons\n(hidden)"]

    EDITBTNS --> SAVE["Button 'Save'"]
    EDITBTNS --> CANCEL["Button 'Cancel'"]

    classDef layout fill:#e8daef,stroke:#6c3483,color:#000
    classDef widget fill:#a8d8ea,stroke:#3a7ca5,color:#000
    classDef hidden fill:#f2f3f4,stroke:#999,color:#555,stroke-dasharray:5 5

    class APP,HORIZ,SIDEBAR,CONTENT,EDITBTNS layout
    class HEADER,FOOTER,LISTVIEW,CREATE,VIEWER,ITEM1,ITEM2,ITEMN,SAVE,CANCEL widget
    class EDITOR hidden
```

## User Flow

```mermaid
stateDiagram-v2
    [*] --> Launch: run second_brain_tui

    Launch --> ViewMode: App mounts, scans NOTES_DIR

    state ViewMode {
        [*] --> NoteList: Display .md files
        NoteList --> NoteSelected: Click a note
        NoteSelected --> NoteList: Click different note
    }

    ViewMode --> EditMode: Click "Create" or press N

    state EditMode {
        [*] --> Editing: Empty TextArea focused
        Editing --> Saving: Click "Save"
        Editing --> Cancelled: Click "Cancel"
    }

    Saving --> ViewMode: File written, list refreshed
    Cancelled --> ViewMode: Editor dismissed

    ViewMode --> [*]: Press Q to quit
```

## Data Flow

```mermaid
flowchart LR
    FS["📁 NOTES_DIR\n~~/second_brain/notes"]
    TUI["🖥️ SecondBrainApp"]
    LOG["📝 LOG_FILE\napp.log"]

    FS -->|"glob *.md"| TUI
    TUI -->|"write .md"| FS
    TUI -->|"loguru"| LOG

    style FS fill:#d5f5e3,stroke:#1e8449,color:#000
    style TUI fill:#a8d8ea,stroke:#3a7ca5,color:#000
    style LOG fill:#f9e79f,stroke:#b7950b,color:#000
```

## Safe-to-Change Analysis

| Module | Impact if changed |
|--------|-------------------|
| `tui.py` | **Medium** — `app.py` imports from it, all TUI tests depend on it. |
| `app.py` | **Highest** — both `__main__.py` and `test_app.py` depend on it. Run all tests after any change. |
| `__main__.py` | **Low** — leaf node, nothing imports from it. |
| `conftest.py` | **Low** — only affects test fixtures. |
| `serve_docs.py` | **No impact** — fully isolated script. |
| `__init__.py` | **No impact** — empty package marker. |
