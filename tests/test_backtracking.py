"""Tests for backtracking.

Owner: Aniritha
"""

import unittest

from core import rules
from core.board import Board, load_puzzles
from solvers import backtracking


def run(board):
    steps = backtracking.solve(board)
    events = []
    while True:
        try:
            events.append(next(steps))
        except StopIteration as stop:
            return events, stop.value


class BacktrackingTests(unittest.TestCase):
    def setUp(self):
        self.board = load_puzzles("puzzles/puzzles.json")[0]

    def test_solves_sample(self):
        _, result = run(self.board)
        self.assertTrue(result["solved"])
        self.assertTrue(rules.is_solved(self.board, result["grid"]))

    def test_keeps_givens(self):
        before = [row[:] for row in self.board.givens]
        _, result = run(self.board)
        self.assertEqual(self.board.givens, before)
        for r, row in enumerate(before):
            for c, value in enumerate(row):
                if value:
                    self.assertEqual(result["grid"][r][c], value)

    def test_reports_no_solution(self):
        # the two clues touch diagonally, so this cannot be solved
        bad = Board("bad", [[0, 0], [1, 1]], [[1, 0], [0, 1]])
        _, result = run(bad)
        self.assertFalse(result["solved"])

    def test_counts_nodes(self):
        events, result = run(self.board)
        placed = [e for e in events if e["type"] == "place"]
        self.assertEqual(result["stats"]["nodes"], len(placed))


if __name__ == "__main__":
    unittest.main()