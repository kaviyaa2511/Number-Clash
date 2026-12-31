"""Depth-first backtracking.


"""

from core.board import Board
from core import rules


def solve(board: Board, improved=False):
    """Yield step events, then return the result.

    improved=False : first empty cell, row by row
    improved=True  : cell with fewest candidates + forward checking
    """
    grid = [row[:] for row in board.givens]  # never change the original
    stats = {"nodes": 0, "pruned": 0, "max_depth": 0, "peak_queue": 0}

    def event(kind, cell, value):
        return {"type": kind, "cell": cell, "value": value,
                "grid": grid, "stats": dict(stats)}

    def empty_cells():
        return [(r, c) for r in range(len(grid))
                for c in range(len(grid[r])) if grid[r][c] == 0]

    def options(cell):
        return rules.candidates(board, grid, *cell)

    def backtrack(depth):
        empty = empty_cells()
        if not empty:
            return True  # every cell is filled

        cell = min(empty, key=lambda x: len(options(x))) if improved else empty[0]
        r, c = cell
        for value in options(cell):
            grid[r][c] = value
            stats["nodes"] += 1
            stats["max_depth"] = max(stats["max_depth"], depth + 1)
            yield event("place", cell, value)

            # forward checking: stop early if some cell has no number left
            if improved and any(not options(x) for x in empty_cells()):
                grid[r][c] = 0
                stats["pruned"] += 1
                yield event("prune", cell, value)
                continue

            if (yield from backtrack(depth + 1)):
                return True

            grid[r][c] = 0  # undo and try the next number
            yield event("remove", cell, value)
        return False

    # if the clues already clash, there is no solution
    solved = rules.validate(board, grid) and (yield from backtrack(0))
    if solved:
        yield event("solved", None, 0)
    return {"solved": solved, "grid": grid, "stats": stats}


def get_solution(board):
    """Solve without animation (used for hints). Returns the grid, or None."""
    steps = solve(board, improved=True)
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            return stop.value["grid"] if stop.value["solved"] else None