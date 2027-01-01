"""Tests for the bound and branch and bound.

Owner: Kaviyaa
"""

import unittest
from pathlib import Path

from core import rules
from core.board import Board, load_puzzles
from solvers import backtracking, branch_and_bound
from solvers.bound import lower_bound

PUZZLES = Path(__file__).parent.parent / "puzzles" / "puzzles.json"

SOLUTION = [[1, 2, 1, 4],
            [3, 5, 3, 2],
            [1, 2, 4, 1],
            [3, 5, 3, 2]]

# Cell (0, 1) can take 1, 2 or 3, and its neighbours use all three
DEAD = [[1, 0, 2, 0],
        [0, 0, 3, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]]


def run(solve, board):
    """Exhaust a solver and return (events, result)."""
    steps, events = solve(board), []
    while True:
        try:
            events.append(next(steps))
        except StopIteration as stop:
            return events, stop.value


class BranchAndBoundTests(unittest.TestCase):
    def setUp(self):
        self.puzzles = load_puzzles(PUZZLES)
        self.board = self.puzzles[0]

    def test_bound_is_zero_on_solution(self):
        self.assertEqual(lower_bound(self.board, SOLUTION), 0)

    def test_bound_detects_dead_cell(self):
        self.assertGreaterEqual(lower_bound(self.board, DEAD), 1)

    def test_solves_sample(self):
        _, result = run(branch_and_bound.solve, self.board)
        self.assertTrue(result["solved"])
        self.assertEqual(result["grid"], SOLUTION)

    def test_solves_every_puzzle_and_keeps_clues(self):
        for board in self.puzzles:
            with self.subTest(board.name):
                clues = [row[:] for row in board.givens]
                _, result = run(branch_and_bound.solve, board)
                self.assertTrue(rules.is_solved(board, result["grid"]))
                self.assertEqual(board.givens, clues)
                for given, filled in zip(clues, result["grid"]):
                    for clue, value in zip(given, filled):
                        self.assertIn(clue, (0, value))

    def test_counts_match_events(self):
        events, result = run(branch_and_bound.solve, self.puzzles[-1])
        kinds = [event["type"] for event in events]
        stats = result["stats"]
        self.assertEqual(stats["pruned"], kinds.count("prune"))
        self.assertEqual(stats["nodes"], kinds.count("prune") + kinds.count("place"))
        self.assertGreaterEqual(stats["peak_queue"], 1)

    def test_matches_backtracking_answer(self):
        try:
            _, other = run(backtracking.solve, self.board)
        except NotImplementedError:
            self.skipTest("backtracking is not written yet")
        _, mine = run(branch_and_bound.solve, self.board)
        self.assertEqual(mine["grid"], other["grid"])

    def test_reports_no_solution(self):
        clash = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        for givens in (clash, DEAD):
            board = Board("bad", self.board.regions, givens)
            _, result = run(branch_and_bound.solve, board)
            self.assertFalse(result["solved"])


if __name__ == "__main__":
    unittest.main()
