"""Best-first branch and bound.

Owner: Member C
"""

import heapq

from core.board import Board
from core import rules
from solvers.bound import lower_bound


def solve(board: Board):
    """Yield step events, then return the result.

    Event:  {"type": "place" | "remove" | "prune" | "expand" | "solved",
             "cell": (r, c), "value": int, "bound": int, "grid": list,
             "stats": dict (same keys as below, counts so far)}
    Return: {"solved": bool, "grid": list,
             "stats": {"nodes": int, "pruned": int,
                       "max_depth": int, "peak_queue": int}}
    """
    # TODO: queue entry: (bound, empty_count, tie_breaker, grid)
    # TODO: pop the best live node and yield 'expand' with its grid
    # TODO: branch on the empty cell with the fewest candidates
    # TODO: if a child's bound is 1 or more, yield 'prune'; else push it
    # TODO: stop when a node has no empty cells
    # TODO: track nodes, pruned, max_depth and peak_queue
    raise NotImplementedError
