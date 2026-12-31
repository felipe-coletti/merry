from functools import cache

import pygame

from resources import ASSETS


ASSETS_DIR = ASSETS


def asset_path(*parts):
    '''
    The path of a file in assets/.
    '''
    return ASSETS_DIR.joinpath(*parts)


@cache
def load_image(*parts):
    '''
    Loads an image from assets/ only once.

    The returned surface is shared: do not modify it in place, use
    pygame.transform (which returns a copy).
    '''
    return pygame.image.load(asset_path(*parts)).convert_alpha()
