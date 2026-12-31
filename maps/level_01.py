import pygame

from entities.enemies.angel.angel import Angel
from entities.enemies.butterflies.cyan_butterfly import CyanButterfly
from entities.items.ammo.magnum_ammo import MagnumAmmo
from maps.level import Level


class Level01(Level):
    '''
    The first level.
    '''

    def __init__(self):
        super().__init__(
            size=(1600, 1200),
            player_spawn=(400, 300),
            floor_areas=[
                pygame.Rect(100, 100, 600, 400),
                pygame.Rect(500, 300, 500, 200),
                pygame.Rect(900, 150, 500, 500),
            ],
            obstacles=[
                pygame.Rect(300, 200, 100, 40),
                pygame.Rect(500, 350, 40, 120),
            ],
            enemies=[
                (CyanButterfly, (600, 300)),
                (CyanButterfly, (200, 400)),
                (CyanButterfly, (650, 500)),
                (Angel, (900, 400)),
            ],
            ammo=[
                (MagnumAmmo, (100, 100)),
                (MagnumAmmo, (1000, 400)),
            ],
            exit_area=pygame.Rect(1300, 330, 100, 140),
        )
