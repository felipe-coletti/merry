'''
The game's clock, in milliseconds: pygame's own, minus the time spent
paused. Everything timed in a level (cooldowns, the adrenaline's decay,
the kill streak, the angels' attacks) reads it, so a pause stops them
all, and the level goes on as if it never happened.
'''

import pygame


_paused_total = 0
_paused_at = None


def now():
    '''
    Milliseconds since the game started, not counting pauses.
    '''
    if _paused_at is not None:
        return _paused_at - _paused_total

    return pygame.time.get_ticks() - _paused_total


def pause():
    '''
    Stops the clock.
    '''
    global _paused_at

    if _paused_at is None:
        _paused_at = pygame.time.get_ticks()


def resume():
    '''
    Starts the clock again.
    '''
    global _paused_at, _paused_total

    if _paused_at is not None:
        _paused_total += pygame.time.get_ticks() - _paused_at
        _paused_at = None
