"""
Number-Clash (Tectonic / Suguru) Backtracking Solver
"""

from collections import Counter
from typing import Dict, List, Optional, Tuple


class NumberClashSolver:
    def __init__(self, grid: List[List[int]], regions: List[List[int]]):
        """
        :param grid: 2D list of integers where 0 represents an empty cell.
        :param regions: 2D list of region IDs matching the dimensions of `grid`.
        """
        self.grid = [row[:] for row in grid]
        self.regions = regions
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0
        self.region_sizes = self._compute_region_sizes()

    def _compute_region_sizes(self) -> Dict[int, int]:
        """Automatically counts how many cells belong to each region ID."""
        counts = Counter()
        for row in self.regions:
            counts.update(row)
        return dict(counts)

    def is_valid(self, r: int, c: int, num: int) -> bool:
        """Checks if placing `num` at (r, c) satisfies both Tectonic rules."""
        region_id = self.regions[r][c]

        # 1. Region Rule: `num` must not already exist in the same region
        for i in range(self.rows):
            for j in range(self.cols):
                if self.regions[i][j] == region_id and self.grid[i][j] == num:
                    return False

        # 2. No-Clash Rule: `num` must not appear in any of the 8 surrounding cells
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.grid[nr][nc] == num:
                        return False

        return True

    def _find_empty_cell(self) -> Optional[Tuple[int, int]]:
        """Finds the next unassigned cell (0). Returns None if board is full."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == 0:
                    return (r, c)
        return None

    def solve(self) -> bool:
        """Solves the puzzle in-place using recursive backtracking."""
        empty = self._find_empty_cell()
        if not empty:
            return True  # Puzzle solved

        r, c = empty
        max_num = self.region_sizes[self.regions[r][c]]

        for num in range(1, max_num + 1):
            if self.is_valid(r, c, num):
                self.grid[r][c] = num

                if self.solve():
                    return True

                # Backtrack
                self.grid[r][c] = 0

        return False

    def print_board(self) -> None:
        """Prints the current board cleanly to the console."""
        for row in self.grid:
            print(" ".join(str(val) if val != 0 else "." for val in row))


if __name__ == "__main__":
    # Sample 4x4 Number-Clash puzzle (0 = empty cell)
    initial_board = [,
 ,
 ,
 ,
    ]

    # Irregular polyomino regions (IDs 0 through 5)
    region_layout = [,
 ,
 ,
 ,
    ]

    solver = NumberClashSolver(initial_board, region_layout)

    print("Initial Board:")
    solver.print_board()
    print("-" * 15)

    if solver.solve():
        print("Solved Board:")
        solver.print_board()
    else:
        print("No valid solution exists.")
