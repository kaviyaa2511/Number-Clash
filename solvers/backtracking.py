"""Depth-first backtracking.

"""

from core.board import Board


def get_candidates(board, grid, r, c):
    """Numbers that can legally go in cell (r, c)."""
    rows, cols = len(grid), len(grid[0])
    used = set()
    size = 0

    # numbers already in the same region
    for i in range(rows):
        for j in range(cols):
            if board.regions[i][j] == board.regions[r][c]:
                size += 1
                if (i, j) != (r, c):
                    used.add(grid[i][j])

    # numbers in the 8 neighbours
    for i in range(max(0, r - 1), min(rows, r + 2)):
        for j in range(max(0, c - 1), min(cols, c + 2)):
            if (i, j) != (r, c):
                used.add(grid[i][j])

    return [v for v in range(1, size + 1) if v not in used]


def solve(board: Board):
    """Yield step events, then return the result."""
    grid = [row[:] for row in board.givens]  # never change the original
    stats = {"nodes": 0, "pruned": 0, "max_depth": 0, "peak_queue": 0}

    def event(kind, cell, value):
        return {"type": kind, "cell": cell, "value": value,
                "grid": grid, "stats": dict(stats)}

    def first_empty():
        for r in range(len(grid)):
            for c in range(len(grid[r])):
                if grid[r][c] == 0:
                    return r, c
        return None

    def backtrack(depth):
        cell = first_empty()
        if cell is None:
            return True  # every cell is filled

        r, c = cell
        for value in get_candidates(board, grid, r, c):
            grid[r][c] = value
            stats["nodes"] += 1
            stats["max_depth"] = max(stats["max_depth"], depth + 1)
            yield event("place", cell, value)

            if (yield from backtrack(depth + 1)):
                return True

            grid[r][c] = 0  # undo and try the next number
            yield event("remove", cell, value)
        return False

    # if the clues already clash, there is no solution
    valid = all(board.givens[r][c] in get_candidates(board, grid, r, c)
                for r in range(len(grid))
                for c in range(len(grid[r])) if board.givens[r][c])

    solved = valid and (yield from backtrack(0))
    if solved:
        yield event("solved", None, 0)
    return {"solved": solved, "grid": grid, "stats": stats}


def get_solution(board):
    """Solve without animation. Returns the grid, or None."""
    steps = solve(board)
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            return stop.value["grid"] if stop.value["solved"] else None