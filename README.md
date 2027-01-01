# Number Clash

## Contents

- [Puzzle rules](#puzzle-rules)
- [Project status](#project-status)
- [Algorithms](#algorithms)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Usage](#usage)
- [Puzzle format](#puzzle-format)
- [Solver interface](#solver-interface)
- [Results](#results)
- [Team](#team)
- [Contributing](#contributing)

## Puzzle rules

The grid is split into irregular regions. Fill every empty cell so that:

1. A region of N cells contains each number from 1 to N exactly once.
2. Equal numbers never touch: horizontally, vertically or diagonally, even across regions.

## Project status

Tick each item when it works on the `main` branch.

- [ ] Board parsing and clue validation
- [ ] Backtracking solver
- [x] Branch and bound solver
- [ ] Pygame simulation (play, pause, step, speed)
- [ ] Side-by-side comparison
- [ ] Benchmark script
- [ ] Unit tests

## Algorithms

Both search a state-space tree: each node is a partly filled board, and each branch puts one number in one empty cell.

| | Backtracking | Branch and bound |
| --- | --- | --- |
| Search order | Depth-first | Best live node first (`heapq`) |
| Next cell | First empty cell, row by row | Empty cell with the fewest candidates |
| Pruning | Rejects a number that breaks a rule | Rejects a board that cannot be completed |
| Memory | One board and the recursion stack | A queue of boards |
| Worst-case time | O(k^n) | O(k^n), with more work per node |

`n` is the number of empty cells and `k` is the largest region size.

### Lower bound

Branch and bound treats the puzzle as minimising the number of cells that cannot be filled. A solution has cost 0.

For each region:

- **A** = empty cells with no legal number
- **B** = missing numbers with no legal cell

The lower bound is the sum of `max(A, B)` over all regions. A board with a bound of 1 or more is pruned. Among the rest, the one with the fewest empty cells is expanded first.

## Project structure

```text
Number-Clash/
├── main.py                  # Starts the simulation
├── requirements.txt
├── core/
│   ├── __init__.py
│   ├── board.py             # Grid, regions, neighbours, puzzle loading
│   └── rules.py             # Candidates and validation
├── puzzles/
│   └── puzzles.json         # Sample puzzles, 4x4 to 7x7
├── solvers/
│   ├── __init__.py
│   ├── backtracking.py
│   ├── bound.py             # Lower bound function
│   └── branch_and_bound.py
├── ui/
│   ├── __init__.py
│   ├── theme.py             # Colours and fonts
│   ├── board_view.py        # Coloured board and live counts
│   ├── runner.py            # Drives a solver step by step
│   ├── demo.py              # Fake events for previewing
│   ├── controls.py          # Buttons, speed slider, shortcuts
│   └── compare.py           # Comparison strip
├── bench/
│   ├── __init__.py
│   └── run.py               # Timing and node counts, no animation
└── tests/
    ├── __init__.py
    ├── test_core.py
    ├── test_backtracking.py
    └── test_branch_and_bound.py
```

## Setup

Requires Python 3.10 or later.

```bash
git clone <your-repository-url>
cd Number-Clash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` needs one line:

```text
pygame
```

## Usage

Run these from the project root once the matching files are built.

```bash
python main.py                   # Simulation
python main.py --demo            # Preview the screen with fake events
python -m bench.run              # Benchmark
python -m unittest discover      # Tests
```

## Puzzle format

`regions` gives a region ID for each cell. `givens` holds the clues, with `0` for an empty cell.

```json
[
  {
    "name": "4x4-sample",
    "regions": [
      [0, 0, 1, 1],
      [0, 1, 1, 1],
      [2, 2, 2, 3],
      [2, 2, 3, 3]
    ],
    "givens": [
      [1, 0, 0, 4],
      [0, 0, 3, 0],
      [0, 2, 0, 0],
      [0, 0, 0, 0]
    ]
  }
]
```

This puzzle has exactly one solution:

```text
1 2 1 4
3 5 3 2
1 2 4 1
3 5 3 2
```

## Solver interface

Both solvers are generator functions, so the same code drives the simulation and the benchmark.

```python
def solve(puzzle):
    # yields:  {"type": "place" | "remove" | "prune" | "expand" | "solved",
    #           "cell": ..., "value": ..., "bound": ..., "grid": ..., "stats": ...}
    # returns: {"solved": ..., "grid": ...,
    #           "stats": {"nodes": ..., "pruned": ..., "max_depth": ..., "peak_queue": ...}}
    ...
```

A *node* is one number tried. Measure time in the benchmark only, never during animation.

## Results

To be filled from `python -m bench.run`.

| Grid | Backtracking nodes | B&B nodes | Backtracking time (ms) | B&B time (ms) |
| --- | --- | --- | --- | --- |
| 4x4 | | 12 | | |
| 5x5 | | 39 | | |
| 6x6 | | 41 | | |
| 7x7 | | 48 | | |
| 8x8 | | | | |

B&B node counts are for the sample puzzle of each size.

### Branch and bound compared with backtracking

- **Stronger pruning:** the lower bound looks at every region, so a dead end is found before the search walks into it.
- **Better cell choice:** branching on the most restricted cell creates fewer children.
- **Higher cost per node:** each child needs a full bound calculation.
- **More memory:** live boards are stored in a queue.
- **Limit on this puzzle:** every queued board has a bound of 0, so the tie-break on empty cells makes the search behave much like depth-first.

**Conclusion:** to be written after the backtracking results are in.

## Team

| Member | Code | Tests and report |
| --- | --- | --- |
| Vinisha | `core/`, playable game mode | Core tests, rules and architecture |
| Aniritha | `solvers/backtracking.py`, `bench/` | Backtracking tests, results |
| Kaviyaa | `solvers/bound.py`, `solvers/branch_and_bound.py` | B&B tests, conclusion |

## Contributing

1. Create a branch: `git checkout -b feature/short-name`
2. Commit from your own GitHub account when a piece works.
3. Open a pull request and get one teammate to review it.

