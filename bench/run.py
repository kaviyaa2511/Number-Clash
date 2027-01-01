"""Timing and node counts, without animation.

Owner: Aniritha
"""

import time
from functools import partial

from core import rules
from core.board import load_puzzles
from solvers import backtracking, branch_and_bound

REPEATS = 5


def run(solve, board):
    """Solve the board once. Returns (result, time in ms)."""
    start = time.perf_counter()
    steps = solve(board)
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            result = stop.value
            break
    elapsed = (time.perf_counter() - start) * 1000

    if not result["solved"] or not rules.is_solved(board, result["grid"]):
        raise ValueError(f"{board.name}: wrong answer")
    return result, elapsed


def measure(solve, board):
    """Nodes and the median time over a few runs."""
    times = []
    for _ in range(REPEATS):
        result, elapsed = run(solve, board)
        times.append(elapsed)
    times.sort()
    return result["stats"]["nodes"], times[REPEATS // 2]


def main():
    solvers = (backtracking.solve,
               partial(backtracking.solve, improved=True),
               branch_and_bound.solve)
    print("| Grid | Backtracking nodes | Improved BT nodes | B&B nodes "
          "| Backtracking time (ms) | Improved BT time (ms) | B&B time (ms) |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for board in load_puzzles("puzzles/puzzles.json"):
        nodes, times = zip(*(measure(solve, board) for solve in solvers))
        size = f"{len(board.givens)}x{len(board.givens[0])}"
        cells = [size, *map(str, nodes), *(f"{t:.2f}" for t in times)]
        print("| " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()