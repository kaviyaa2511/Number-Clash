"""Timing and node counts, without animation.

Owner: Member B
"""

import time

from core.board import load_puzzles
from solvers import backtracking, branch_and_bound


def run(solve, board):
    # TODO: exhaust the generator and read its return value (StopIteration.value)
    # TODO: time it with time.perf_counter()
    # TODO: check the answer with rules.is_solved
    raise NotImplementedError


def main():
    # TODO: run both solvers on every puzzle
    # TODO: print one row per grid size for the README table
    raise NotImplementedError


if __name__ == "__main__":
    main()
