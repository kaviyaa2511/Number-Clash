"""Grid, regions, neighbours and puzzle loading.

Owner: Member A
"""

import json
from dataclasses import dataclass


@dataclass
class Board:
    name: str
    regions: list  # regions[r][c] = region ID
    givens: list   # givens[r][c] = clue, 0 if empty

    def region_cells(self, region_id):
        return [(r, c) for r, row in enumerate(self.regions)
                for c, region in enumerate(row) if region == region_id]

    def neighbours(self, r, c):
        return [(rr, cc)
                for rr in range(max(0, r - 1), min(len(self.regions), r + 2))
                for cc in range(max(0, c - 1), min(len(self.regions[rr]), c + 2))
                if (rr, cc) != (r, c)]


def load_puzzles(path):
    with open(path, encoding="utf-8") as file:
        boards = [Board(**item) for item in json.load(file)]
    for board in boards:
        if [len(row) for row in board.regions] != [len(row) for row in board.givens]:
            raise ValueError(f"{board.name}: regions and givens differ in size")
    return boards