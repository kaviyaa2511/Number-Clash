"""Depth-first backtracking.

Owner: Member B
"""

from core.board import Board
from core import rules


def solve(board: Board):
    """Yield step events, then return the result.

    Event:  {"type": "place" | "remove" | "prune" | "expand" | "solved",
             "cell": (r, c), "value": int, "bound": int, "grid": list,
             "stats": dict (same keys as below, counts so far)}
    Return: {"solved": bool, "grid": list,
             "stats": {"nodes": int, "pruned": int,
                       "max_depth": int, "peak_queue": int}}
    """
    # TODO: copy the givens; never change the original
    # TODO: pick the first empty cell, row by row
    # TODO: try each legal number and count it as a node
    # TODO: recurse with 'yield from'
    # TODO: on failure reset the cell and yield a 'remove' event
    # TODO: track nodes and max_depth (peak_queue stays 0)
    # TODO: later: improved version with fewest candidates and forward checking
    raise NotImplementedError
