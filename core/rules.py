"""Rules shared by both solvers.

Owner: Member A
"""

def candidates(board, grid, r, c):
    # TODO: start with 1..size of the region
    # TODO: remove numbers used in the region
    # TODO: remove numbers used by the 8 neighbours
    raise NotImplementedError


def validate(board, grid):
    # TODO: return False if any filled cell breaks a rule
    # TODO: check the clues with this before solving
    # TODO: check region numbers are within 1..size
    raise NotImplementedError


def is_solved(board, grid):
    # TODO: no empty cells and validate() is True
    raise NotImplementedError
