"""Rules shared by both solvers.

Owner: Member A
"""


def candidates(board, grid, r, c):
    """Numbers that can legally go in (r, c), smallest first."""
    cells = board.region_cells(board.regions[r][c])
    used = {grid[rr][cc] for rr, cc in cells + board.neighbours(r, c)
            if (rr, cc) != (r, c)}
    return [v for v in range(1, len(cells) + 1) if v not in used]


def conflicts(board, grid):
    """Filled cells that break a rule."""
    bad = set()
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if not value:
                continue
            cells = board.region_cells(board.regions[r][c])
            clashes = {(rr, cc) for rr, cc in cells + board.neighbours(r, c)
                       if (rr, cc) != (r, c) and grid[rr][cc] == value}
            if clashes or not 1 <= value <= len(cells):
                bad |= clashes | {(r, c)}
    return bad


def validate(board, grid):
    """False if the grid has the wrong shape or a filled cell breaks a rule."""
    if [len(row) for row in grid] != [len(row) for row in board.regions]:
        return False
    return not conflicts(board, grid)


def is_solved(board, grid):
    return all(all(row) for row in grid) and validate(board, grid)