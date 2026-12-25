# card-game

A Python Dracula card game supporting both a CLI mode and a Pygame GUI (PvP and PvE).

## Running

- **CLI version:** `python main.py`
- **GUI version (requires `pygame`):** `python menu.py`

## Structure

- `main.py` — CLI entry point
- `menu.py` — Pygame main menu (PvP / PvE / Quit)
- `gui.py` — Pygame game loop and rendering
- `classes/` — card and game logic (`Card.py`, `DraculaGame.py`, `define.py`)
- `cards/` — SVG playing card assets
