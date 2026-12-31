"""Best-first (least cost) branch and bound.

Owner: Kaviyaa

Cost of a board = cells that can never be filled. A solution costs 0,
so any board whose lower bound reaches UPPER_BOUND is pruned.
"""

import heapq
from itertools import count

from core import rules
from core.board import Board
from solvers.bound import lower_bound

UPPER_BOUND = 1


def _empty_cells(grid):
    return [(r, c) for r, row in enumerate(grid)
            for c, value in enumerate(row) if not value]


def solve(board: Board):
    """Yield step events, then return the result.

    Event:  {"type": "place" | "remove" | "prune" | "expand" | "solved",
             "cell": (r, c), "value": int, "bound": int, "grid": list,
             "stats": dict (same keys as below, counts so far)}
    Return: {"solved": bool, "grid": list,
             "stats": {"nodes": int, "pruned": int,
                       "max_depth": int, "peak_queue": int}}
    """
    root = [row[:] for row in board.givens]
    failed = {"solved": False, "grid": root, "stats": {}}
    if not rules.validate(board, root) or lower_bound(board, root) >= UPPER_BOUND:
        return failed

    order = count()  # tie-breaker, so the heap never compares grids
    # Entry: (lower bound, empty cells, tie-breaker, grid)
    queue = [(0, len(_empty_cells(root)), next(order), root)]

    while queue:
        bound, _, _, grid = heapq.heappop(queue)  # best live node
        yield {"type": "expand", "cell": None, "value": None,
               "bound": bound, "grid": grid}
        empty = _empty_cells(grid)
        if not empty:
            yield {"type": "solved", "cell": None, "value": None,
                   "bound": 0, "grid": grid}
            return {"solved": True, "grid": grid, "stats": {}}

        # Branch on the most restricted cell
        r, c = min(empty, key=lambda cell: len(rules.candidates(board, grid, *cell)))
        for value in rules.candidates(board, grid, r, c):
            child = [row[:] for row in grid]
            child[r][c] = value
            child_bound = lower_bound(board, child)
            if child_bound < UPPER_BOUND:
                heapq.heappush(queue, (child_bound, len(empty) - 1, next(order), child))

    return failed
