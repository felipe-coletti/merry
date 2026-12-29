import pygame


def feet_rect(rect):
    '''
    The part of a character that touches the ground: the bottom half of
    its rect. It is what collides with the scenery and what steps on
    dropped swords.
    '''
    return pygame.Rect(
        rect.left,
        rect.centery,
        rect.width,
        rect.height // 2
    )
