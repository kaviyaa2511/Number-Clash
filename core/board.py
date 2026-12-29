"""Grid, regions, neighbours and puzzle loading.

Owner: Member A
"""

from dataclasses import dataclass


@dataclass
class Board:
    name: str
    regions: list  # regions[r][c] = region ID
    givens: list   # givens[r][c] = clue, 0 if empty

    def region_cells(self, region_id):
        # TODO: return every (row, col) in the region
        raise NotImplementedError

    def neighbours(self, r, c):
        # TODO: return up to 8 surrounding cells, inside the grid only
        raise NotImplementedError


def load_puzzles(path):
    # TODO: read the JSON file and return a list of Board objects
    # TODO: reject grids whose regions and givens differ in size
    raise NotImplementedError
