"""Lower bound on the cells that cannot be filled.

Owner: Kaviyaa
"""

from core import rules
from core.board import Board


def lower_bound(board: Board, grid):
    """Least number of cells that must stay empty if we continue from grid.

    0 means the board may still be completed.
    1 or more means it cannot, so it is safe to prune.
    """
    total = 0
    for region_id in {region for row in board.regions for region in row}:
        cells = board.region_cells(region_id)
        options = [rules.candidates(board, grid, r, c)
                   for r, c in cells if not grid[r][c]]

        # A: empty cells that no number can go into
        dead_cells = sum(1 for numbers in options if not numbers)

        # B: missing numbers that no empty cell can take
        missing = set(range(1, len(cells) + 1)) - {grid[r][c] for r, c in cells}
        possible = {number for numbers in options for number in numbers}
        homeless = len(missing - possible)

        # One empty cell can account for both, so take the larger, not the sum
        total += max(dead_cells, homeless)
    return total
