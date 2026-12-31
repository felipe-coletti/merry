import unittest

import pygame

from game import Game
from settings import MAX_FRAME, STEP


class GameTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.game = Game()

        # Keeps the steps the game was given, instead of playing them.
        self.steps = []
        self.game.update = self.steps.append

    def test_the_game_advances_in_whole_steps(self):
        self.game.advance(STEP * 2.5)
        self.assertEqual(self.steps, [STEP] * 2)

        # The half step left over counts toward the next frame.
        self.game.advance(STEP * 0.6)
        self.assertEqual(self.steps, [STEP] * 3)

    def test_a_stall_is_not_caught_up_with_whole(self):
        self.game.advance(60)

        self.assertLessEqual(len(self.steps), MAX_FRAME / STEP + 1)

    def test_closing_the_window_ends_the_game(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        self.game.handle_events()

        self.assertFalse(self.game.running)
