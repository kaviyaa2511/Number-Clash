"""Tests for board and rules.

Owner: Member A
"""

import unittest
from pathlib import Path

from core import rules
from core.board import load_puzzles

PUZZLES = Path(__file__).parent.parent / "puzzles" / "puzzles.json"


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.board = load_puzzles(PUZZLES)[0]

    def empty(self):
        return [[0] * 4 for _ in range(4)]

    def test_loads_sample_puzzle(self):
        self.assertEqual(self.board.name, "4x4-sample")
        self.assertEqual(len(self.board.givens), 4)

    def test_neighbours_at_corner(self):
        self.assertEqual(sorted(self.board.neighbours(0, 0)), [(0, 1), (1, 0), (1, 1)])

    def test_candidates_exclude_diagonal_values(self):
        grid = self.empty()
        grid[0][1] = 2
        self.assertNotIn(2, rules.candidates(self.board, grid, 1, 2))

    def test_rejects_invalid_clues(self):
        grid = self.empty()
        grid[0][0] = grid[1][1] = 1  # touching diagonally
        self.assertFalse(rules.validate(self.board, grid))


if __name__ == "__main__":
    unittest.main()