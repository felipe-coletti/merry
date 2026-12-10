from functools import lru_cache
from pathlib import Path

import pygame


ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def asset_path(*parts):
    return ASSETS_DIR.joinpath(*parts)


@lru_cache(maxsize=None)
def load_image(*parts):
    '''
    Loads an image from assets/ only once.

    The returned surface is shared: do not modify it in place, use
    pygame.transform (which returns a copy).
    '''
    return pygame.image.load(asset_path(*parts)).convert_alpha()
