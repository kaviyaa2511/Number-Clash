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
    stats = {"nodes": 0, "pruned": 0, "max_depth": 0, "peak_queue": 0}

    def event(kind, grid, bound, cell=None, value=None):
        return {"type": kind, "cell": cell, "value": value, "bound": bound,
                "grid": grid, "stats": dict(stats)}

    def result(solved, grid):
        return {"solved": solved, "grid": grid, "stats": dict(stats)}

    if not rules.validate(board, root) or lower_bound(board, root) >= UPPER_BOUND:
        return result(False, root)

    start_empty = len(_empty_cells(root))
    order = count()  # tie-breaker, so the heap never compares grids
    # Entry: (lower bound, empty cells, tie-breaker, grid)
    queue = [(0, start_empty, next(order), root)]
    stats["peak_queue"] = 1

    while queue:
        bound, _, _, grid = heapq.heappop(queue)  # best live node
        yield event("expand", grid, bound)
        empty = _empty_cells(grid)
        if not empty:
            yield event("solved", grid, 0)
            return result(True, grid)

        # Branch on the most restricted cell
        r, c = min(empty, key=lambda cell: len(rules.candidates(board, grid, *cell)))
        for value in rules.candidates(board, grid, r, c):
            child = [row[:] for row in grid]
            child[r][c] = value
            child_bound = lower_bound(board, child)
            stats["nodes"] += 1
            if child_bound >= UPPER_BOUND:
                stats["pruned"] += 1
                yield event("prune", child, child_bound, (r, c), value)
                continue
            heapq.heappush(queue, (child_bound, len(empty) - 1, next(order), child))
            stats["peak_queue"] = max(stats["peak_queue"], len(queue))
            stats["max_depth"] = max(stats["max_depth"], start_empty - len(empty) + 1)
            yield event("place", child, child_bound, (r, c), value)

    return result(False, root)
