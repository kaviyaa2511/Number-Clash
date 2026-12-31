"""Fake events so the screen can be previewed before the solvers exist.

Owner: Member B

This is NOT a solver: it writes random numbers and never checks a rule.
Never use it in a review.
"""

import random


def solve(board):
    n = len(board.givens)
    stats = {"nodes": 0, "pruned": 0, "max_depth": 0, "peak_queue": 0}
    grid = [row[:] for row in board.givens]
    for r in range(n):
        for c in range(n):
            if board.givens[r][c]:
                continue
            for kind in ("place", "remove", "place"):
                value = random.randint(1, 5)
                stats["nodes"] += kind == "place"
                stats["max_depth"] += kind == "place"
                grid[r][c] = value if kind == "place" else 0
                yield {"type": kind, "cell": (r, c), "value": value,
                       "grid": grid, "stats": stats}
    return {"solved": True, "grid": grid, "stats": stats}
