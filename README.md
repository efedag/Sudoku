# 🎮 Sudoku

A modern, minimalist desktop **Sudoku** game built with **Python** and **CustomTkinter**, featuring a responsive UI, smooth animations, and a clean Catppuccin-inspired design.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2+-1E1E2E?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-A6E3A1?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-CBA6F7?style=for-the-badge)

---

## 🚀 Features

* 🎯 **4 Difficulty Levels** — Easy, Medium, Hard, Expert
* 🔒 **Unique Solution Guarantee** — every puzzle has exactly one valid solution
* 🖥️ **Responsive & Resizable** — grid and fonts scale automatically with window size
* 🌗 **Dark / Light Theme** — Catppuccin-inspired palette, toggle anytime
* 🌐 **Bilingual Interface** — full Turkish and English support (TR / EN toggle)
* ✏️ **Note Mode** — pencil-mark candidates in a 3×3 mini-grid per cell
* ✨ **Auto Notes** — fill all empty cells with valid candidates in one click
* 💡 **Hint System** — reveals a random correct cell (3 hints per game)
* ↩️ **Unlimited Undo** — full history with note restoration
* 🎨 **Smart Highlighting** — selected row, column, box and matching numbers
* ❌ **Error Limit** — 3 mistakes and the game is over
* 🎬 **Animations** — pop on correct entry, shake on error, confetti on win
* 🏆 **High Scores** — best times per difficulty saved locally
* ⌨️ **Full Keyboard Support** — arrow keys, 1-9, Delete, Ctrl+Z

---

## 🖼️ Screenshots

> Actual in-game screenshots from the application.

### 1️⃣ Dark Theme — Hard Difficulty

<p align="center">
  <img src="screenshots/dark_theme.png" alt="Dark Theme" width="700"/>
</p>

### 2️⃣ Gameplay — Expert Difficulty

<p align="center">
  <img src="screenshots/gameplay.png" alt="Gameplay" width="700"/>
</p>

---

## 📦 Installation

```bash
git clone https://github.com/efedag/Sudoku.git
cd Sudoku
pip install -r requirements.txt
```

---

## ▶️ Usage

```bash
python main.py
```

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| `1` – `9` | Place number / toggle note |
| `Delete` / `Backspace` | Clear cell |
| `↑` `↓` `←` `→` | Move selection |
| `Ctrl+Z` | Undo last action |

---

## 🧩 Architecture Overview

The project follows the **MVC (Model-View-Controller)** pattern for clean separation of concerns:

```
sudoku/
├── main.py                  # Entry point
├── requirements.txt         # Dependencies
│
├── models/                  # 🧠 Game Logic
│   ├── board.py             # Board state, notes, validation
│   ├── generator.py         # Puzzle generator (unique solution)
│   └── solver.py            # Backtracking solver with MRV heuristic
│
├── views/                   # 🖥️ User Interface
│   ├── grid_widget.py       # Canvas-based 9×9 grid + animations
│   └── main_window.py       # Main window, layout, theming
│
├── controllers/             # 🎮 Game Coordination
│   └── game_controller.py   # Undo stack, hints, timer, scoring
│
└── utils/                   # ⚙️ Utilities
    ├── constants.py          # Themes, sizes, configuration
    ├── translations.py       # TR / EN localization strings
    └── helpers.py            # Helper functions
```

---

## ⚙️ How It Works

### Puzzle Generation
1. The three **diagonal 3×3 boxes** are filled with random permutations of 1-9 (they share no row/column constraints)
2. The remaining cells are solved via **backtracking** with randomized number order
3. This produces a complete, valid 9×9 board

### Unique Solution Guarantee
* Cells are removed one by one in random order
* After each removal, a **solution counter** checks whether the puzzle still has exactly **one** solution
* If removing a cell creates multiple solutions, it stays filled

### MRV Heuristic
* The solver always picks the empty cell with the **fewest valid candidates** (Minimum Remaining Values)
* This dramatically prunes the search tree, making generation and validation fast (**< 1 second** even for Expert puzzles with 17-21 clues)

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.10+ |
| **GUI Framework** | CustomTkinter |
| **Canvas Rendering** | Tkinter Canvas |
| **Color Palette** | Catppuccin Mocha / Latte |
| **Data Storage** | JSON (high scores) |
| **Architecture** | MVC Pattern |

---

## 👨‍💻 Developer

**Efe Dag**

---

## 📌 Notes

* Designed with a focus on clean UX and modern aesthetics
* Fully responsive — works on any screen size
* Easily extendable with new features or themes

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use, modify, and distribute.

---

⭐ **If you like the project, feel free to star the repository!**
