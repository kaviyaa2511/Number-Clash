"""Lower bound on the cells that cannot be filled.

Owner: Member C
"""

from core.board import Board
from core import rules


def lower_bound(board: Board, grid):
    # TODO: for each region, A = empty cells with no candidate
    # TODO: B = missing numbers with no cell that can take them
    # TODO: return the sum of max(A, B) over all regions
    raise NotImplementedError
