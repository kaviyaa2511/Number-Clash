# Number-Clash

**Number-Clash** is a digital implementation of the classic **Tectonic** (also known as *Suguru*) logic-based number placement puzzle. Challenge your deductive reasoning across irregular regions where numbers clash if they touch—even diagonally!

---

## Table of Contents
- [About the Game](#about-the-game)
- [How to Play (Rules)](#how-to-play-rules)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

---

## About the Game
Unlike traditional Sudoku, which relies on uniform 3×3 boxes, rows, and columns, **Number-Clash** divides the grid into irregular, polyomino-shaped regions of varying sizes. Every puzzle has a unique logical solution that requires zero guessing.

## How to Play (Rules)
To solve a **Number-Clash** board, fill every empty cell following two simple rules:
1. **Region Rule:** A region of size N must contain every integer from 1 to N exactly once. (For example, a 4-cell region contains the numbers `1, 2, 3, 4`; a 1-cell region contains only `1`).
2. **No-Clash (Adjacency) Rule:** Identical numbers **cannot** be placed in orthogonally or diagonally adjacent cells—even if those cells belong to different regions.

## Features
- **Multiple Grid Sizes & Difficulties:** Play quick 5×5 warmups or tackle massive, expert-level grids.
- **Pencil Marks / Notes Mode:** Jot down candidate numbers inside cells to track possibilities.
- **Smart Hints & Validation:** Highlight rule clashes in real time or request a logical step-by-step hint when stuck.
- **Undo / Redo & Auto-Save:** Experiment freely with full move history and automatic progress saving.
- **Responsive Design:** Seamless play across desktop and mobile devices with dark/light mode support.

## Tech Stack
- **Frontend:** [Insert Framework, e.g., React / Vue / Unity / Vanilla JS]
- **Styling:** [Insert Styling Tool, e.g., Tailwind CSS / CSS Modules]
- **Puzzle Generator & Solver:** [Insert Language/Algorithm, e.g., TypeScript / Python / Backtracking & Constraint Propagation]

## Getting Started

### Prerequisites
Make sure you have the following installed on your machine:
- [Node.js](https://nodejs.org) (v18+ recommended) — *Update if using another runtime*
- `npm` or `yarn`

### Installation
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd number-clash
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run the development server:**
   ```bash
   npm run dev
   ```

4. Open your browser and navigate to `http://localhost:3000` (or the port shown in your terminal).

## Project Structure
```text
tectonic_puzzle_game/
│
├── main.py                  # Entry point: initializes the app, game loop, and UI states
├── config.py                # Global constants (grid sizes, colors, fonts, animation delays)
│
├── core/                    # Pure game logic & data structures (independent of UI)
│   ├── __init__.py
│   ├── board.py             # Grid, Cell, and Region classes + rule validation logic
│   └── generator.py         # Random region partitioning + clue removal (unique puzzle creator)
│
├── solvers/                 # DAA / Algorithm implementations
│   ├── __init__.py
│   ├── base_solver.py       # Abstract base class (tracks metrics: time, nodes, backtracks)
│   ├── backtracking.py      # Standard recursive Backtracking solver
│   └── branch_and_bound.py  # Optimized CSP solver (MRV heuristic + Forward Checking)
│
├── ui/                      # Visual rendering and user interaction
│   ├── __init__.py
│   ├── renderer.py          # Draws grid cells, thick region borders, numbers, and highlights
│   ├── controls.py          # Buttons (New Game, Hint, Solve BT, Solve B&B, Difficulty)
│   └── dashboard.py         # Side panel showing live algorithm metrics & comparison stats
│
├── assets/                  # Optional custom fonts, icons, or sound effects
│   └── font.ttf
│
└── tests/                   # Unit tests to verify solver accuracy before UI integration
    └── test_solvers.py      # Tests both algorithms on sample grids & benchmarks speed
```

## Contributing
Contributions, bug reports, and feature requests are welcome!
1. Fork the project.
2. Create your feature branch (`git checkout -b feature/NewMode`).
3. Commit your changes (`git commit -m "Add timed challenge mode"`).
4. Push to the branch (`git push origin feature/NewMode`).
5. Open a Pull Request.

## License
Distributed under the **MIT License**. See `LICENSE` for more information.
