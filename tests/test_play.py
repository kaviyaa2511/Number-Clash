"""Tests for the play screen logic (no window needed)."""

import unittest
from pathlib import Path

from core.board import load_puzzles
from solvers.backtracking import get_solution
from ui.play import PlayScreen

PUZZLES = Path(__file__).parent.parent / "puzzles" / "puzzles.json"


class PlayScreenTests(unittest.TestCase):
    def setUp(self):
        self.play = PlayScreen(load_puzzles(PUZZLES))
        self.play.selected = (0, 1)  # an empty cell in the 4x4 sample

    def test_enter_and_undo(self):
        self.play.enter(2)
        self.assertEqual(self.play.values[0][1], 2)
        self.play.undo()
        self.assertEqual(self.play.values[0][1], 0)

    def test_erase(self):
        self.play.enter(2)
        self.play.erase()
        self.assertEqual(self.play.values[0][1], 0)

    def test_clue_cannot_change(self):
        self.play.selected = (0, 0)
        self.play.enter(2)
        self.assertEqual(self.play.values[0][0], 1)

    def test_rejects_number_too_big_for_region(self):
        self.play.enter(4)  # this region has 3 cells
        self.assertEqual(self.play.values[0][1], 0)

    def test_notes(self):
        self.play.note_mode = True
        self.play.enter(2)
        self.assertEqual(self.play.notes[0][1], {2})
        self.play.enter(2)
        self.assertEqual(self.play.notes[0][1], set())

    def test_wrong_move_is_flagged_then_cleared(self):
        self.play.enter(1)  # touches the clue 1 at (0, 0)
        self.assertIn((0, 1), self.play.conflicts())
        self.play.undo()
        self.assertEqual(self.play.conflicts(), set())

    def test_hint_fixes_selected_cell(self):
        self.play.enter(1)
        self.play.hint()
        self.assertEqual(self.play.values[0][1], get_solution(self.play.board)[0][1])
        self.assertEqual(self.play.hints, 1)

    def test_hints_solve_every_puzzle(self):
        for index in range(len(self.play.puzzles)):
            self.play.load(index)
            for _ in range(100):
                self.play.hint()
            self.assertTrue(self.play.solved)


if __name__ == "__main__":
    unittest.main()