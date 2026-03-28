# Sudoku

A modern, clean desktop Sudoku game built with Python and CustomTkinter.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- **4 difficulty levels** — Easy, Medium, Hard, Expert with unique-solution guarantee
- **Responsive UI** — window freely resizable, grid scales automatically
- **Dark / Light theme** — Catppuccin-inspired color palette, toggle anytime
- **Bilingual** — full Turkish and English interface (TR / EN toggle)
- **Note mode** — pencil-mark candidates in a 3×3 mini-grid per cell
- **Auto Notes** — fill every empty cell with all valid candidates in one click
- **Hint system** — reveals a random correct cell (3 hints per game)
- **Unlimited undo** — full history including note restoration
- **Conflict highlighting** — selected row, column, box and same-number cells highlighted
- **Error limit** — 3 mistakes and the game is over
- **Animations** — pop on correct entry, shake on error, confetti on win
- **High scores** — best times per difficulty saved to JSON
- **Keyboard support** — arrow keys, 1-9, Delete, Ctrl+Z

## Screenshots

| Dark theme | Light theme |
|:---:|:---:|
| ![dark](https://via.placeholder.com/300x400?text=Dark+Theme) | ![light](https://via.placeholder.com/300x400?text=Light+Theme) |

## Installation

```bash
git clone https://github.com/efedag/sudoku.git
cd sudoku
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| `1`–`9` | Place number / toggle note |
| `Delete` / `Backspace` | Clear cell |
| `Arrow keys` | Move selection |
| `Ctrl+Z` | Undo |

## Project Structure

```
sudoku/
├── main.py                  # Entry point
├── requirements.txt
├── models/
│   ├── board.py             # Board state, notes, validation
│   ├── generator.py         # Puzzle generator (unique solution)
│   └── solver.py            # Backtracking solver with MRV heuristic
├── views/
│   ├── grid_widget.py       # Canvas-based 9×9 grid + animations
│   └── main_window.py       # Main window, layout, all UI
├── controllers/
│   └── game_controller.py   # Game logic, undo, hints, timer
└── utils/
    ├── constants.py          # Themes, sizes, config
    ├── translations.py       # TR / EN strings
    └── helpers.py            # Utility functions
```

## How It Works

1. **Generation** — diagonal 3×3 boxes are filled randomly, then the rest is solved via backtracking with randomized number order.
2. **Unique solution** — cells are removed one by one; after each removal a solution counter verifies exactly one solution remains.
3. **MRV heuristic** — the solver always picks the empty cell with the fewest valid candidates, making both generation and validation fast (< 1 s even for Expert).

## License

MIT
