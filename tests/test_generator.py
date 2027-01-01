"""Tests for the random puzzle generator."""

import random
import unittest

from core import rules
from core.generator import _search, generate


class GeneratorTests(unittest.TestCase):
    def test_every_size_has_one_solution(self):
        for n in (4, 5, 6, 7):
            with self.subTest(n):
                board = generate(n, random.Random(n))
                answers = _search(board, board.givens, 2)
                self.assertEqual(len(answers), 1)
                self.assertTrue(rules.is_solved(board, answers[0]))
                self.assertEqual(len(board.givens), n)

    def test_puzzles_differ(self):
        rng = random.Random(1)
        first, second = generate(5, rng), generate(5, rng)
        self.assertNotEqual((first.regions, first.givens), (second.regions, second.givens))


if __name__ == "__main__":
    unittest.main()