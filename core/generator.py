"""Makes random puzzles that have exactly one solution."""

import random

from core.board import Board
from solvers import backtracking, branch_and_bound

FILL_STEPS = 500      # give up early on regions that are hard or impossible to fill
CHECK_STEPS = 2000    # effort spent proving that an answer is unique
SOLVER_LIMIT = 3000   # most events a solver may need, so the app never stalls


def _random_regions(n, rng):
    """Split an n x n grid into connected regions of at most 5 cells."""
    regions = [[None] * n for _ in range(n)]
    region = 0
    for r in range(n):
        for c in range(n):
            if regions[r][c] is not None:
                continue
            regions[r][c] = region
            cells = [(r, c)]
            size = rng.randint(3, 5)
            while len(cells) < size:
                free = [(y, x) for cr, cc in cells
                        for y, x in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1))
                        if 0 <= y < n and 0 <= x < n and regions[y][x] is None]
                if not free:
                    break
                y, x = rng.choice(free)
                regions[y][x] = region
                cells.append((y, x))
            region += 1
    return regions


def _search(board, grid, limit, rng=None, budget=CHECK_STEPS):
    """Find up to `limit` solutions. Returns a list, or None if it takes too long."""
    n = len(grid)
    sizes, peers = {}, {}
    for r in range(n):
        for c in range(n):
            cells = board.region_cells(board.regions[r][c])
            sizes[r, c] = len(cells)
            peers[r, c] = set(cells + board.neighbours(r, c)) - {(r, c)}

    grid = [row[:] for row in grid]
    found = []
    steps = 0

    def options(cell):
        used = {grid[r][c] for r, c in peers[cell]}
        return [v for v in range(1, sizes[cell] + 1) if v not in used]

    def fill(empty):
        nonlocal steps
        if not empty:
            found.append([row[:] for row in grid])
            return len(found) >= limit
        # the cell with the fewest choices first
        cell, values = min(((x, options(x)) for x in empty), key=lambda item: len(item[1]))
        if rng:
            rng.shuffle(values)
        rest = [x for x in empty if x != cell]
        r, c = cell
        for value in values:
            steps += 1
            if steps > budget:
                return True
            grid[r][c] = value
            stop = fill(rest)
            grid[r][c] = 0
            if stop:
                return True
        return False

    fill([(r, c) for r in range(n) for c in range(n) if not grid[r][c]])
    return None if steps > budget else found


def _quick_to_solve(board):
    """True if both solvers finish within SOLVER_LIMIT events."""
    for solve in (backtracking.solve, branch_and_bound.solve):
        for count, _ in enumerate(solve(board)):
            if count >= SOLVER_LIMIT:
                return False
    return True


def generate(n, rng=None):
    """A new n x n puzzle with exactly one solution."""
    rng = rng or random.Random()
    while True:
        board = Board(f"{n}x{n} random", _random_regions(n, rng), [[0] * n for _ in range(n)])
        solutions = _search(board, board.givens, 1, rng, FILL_STEPS)
        if not solutions:
            continue  # these regions cannot be filled, try new ones

        givens = [row[:] for row in solutions[0]]
        cells = [(r, c) for r in range(n) for c in range(n)]
        rng.shuffle(cells)
        for r, c in cells:  # remove clues while the answer stays unique
            value, givens[r][c] = givens[r][c], 0
            answers = _search(board, givens, 2)
            if answers is None or len(answers) != 1:
                givens[r][c] = value

        board.givens = givens
        if _quick_to_solve(board):
            return board