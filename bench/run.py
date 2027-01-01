"""Timing and node counts, without animation.

Owner: Aniritha
"""

import time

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
    print("| Grid | Backtracking nodes | B&B nodes "
          "| Backtracking time (ms) | B&B time (ms) |")
    print("| --- | --- | --- | --- | --- |")
    for board in load_puzzles("puzzles/puzzles.json"):
        bt_nodes, bt_time = measure(backtracking.solve, board)
        bb_nodes, bb_time = measure(branch_and_bound.solve, board)
        size = f"{len(board.givens)}x{len(board.givens[0])}"
        print(f"| {size} | {bt_nodes} | {bb_nodes} | {bt_time:.2f} | {bb_time:.2f} |")


if __name__ == "__main__":
    main()