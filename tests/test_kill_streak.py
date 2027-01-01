import unittest
from unittest import mock

import pygame

from entities.characters.merry import Merry


class KillStreakTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        pygame.display.set_mode((1, 1))

        # The game's clock, fixed, so the test sets every moment itself.
        self.now = 0
        patcher = mock.patch('utils.clock.now', lambda: self.now)
        patcher.start()
        self.addCleanup(patcher.stop)

        self.merry = Merry((0, 0))

    def kill_at(self, moment):
        self.now = moment
        self.merry.register_kill(10)

    def test_each_kill_adds_one(self):
        for moment in (0, 300, 600, 900):
            self.kill_at(moment)

        self.assertEqual(self.merry.current_streak, 4)

    def test_the_streak_falls_one_count_per_second(self):
        for moment in (0, 100, 200, 300):
            self.kill_at(moment)

        for since_last_kill, left in ((999, 4), (1000, 3), (2000, 2), (3999, 1), (4000, 0), (9000, 0)):
            self.now = 300 + since_last_kill
            self.assertEqual(self.merry.current_streak, left, since_last_kill)

    def test_the_next_kill_goes_on_from_what_is_left(self):
        for moment in (0, 100, 200, 300):
            self.kill_at(moment)

        # Two counts gone: the kill makes it 3, not 5.
        self.kill_at(2300)

        self.assertEqual(self.merry.current_streak, 3)

    def test_the_bonus_is_the_count_shown(self):
        self.kill_at(0)
        self.merry.adrenaline = 0
        self.kill_at(100)

        # "x2": 20% more than the base.
        self.assertAlmostEqual(self.merry.adrenaline, 12)
