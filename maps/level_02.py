import pygame

from maps.level import Level

from entities.enemies.butterflies.cyan_butterfly import CyanButterfly
from entities.enemies.angel.angel import Angel
from entities.items.ammo.magnum_ammo import MagnumAmmo


class Level02(Level):
    '''
    Momentum level: build up adrenaline at the start, then run to keep it.

    1. Start room: 10 butterflies close together fill the bar.
    2. East corridor: small groups, one fight every 400 px or so.
    3. Plaza: an angel and four butterflies, with pillars for cover.
    4. South and west corridors: more small groups.
    5. Final arena: an angel surrounded by butterflies, with the exit on
       its west wall.

    Ammo is placed along the route, about one box every four kills.
    '''

    def __init__(self):
        super().__init__(
            size=(4000, 2800),

            player_spawn=(250, 500),

            floor_areas=[
                # Start room
                pygame.Rect(100, 100, 1000, 800),
                # East corridor
                pygame.Rect(1100, 400, 1800, 300),
                # Plaza
                pygame.Rect(2900, 150, 900, 1000),
                # South corridor
                pygame.Rect(3300, 1150, 300, 1100),
                # West corridor
                pygame.Rect(1500, 1950, 1800, 300),
                # Final arena
                pygame.Rect(300, 1700, 1200, 900),
            ],

            obstacles=[
                # Start room
                pygame.Rect(600, 300, 80, 80),
                pygame.Rect(850, 600, 80, 80),
                # East corridor: staggered cover
                pygame.Rect(1650, 400, 60, 110),
                pygame.Rect(2050, 590, 60, 110),
                pygame.Rect(2450, 400, 60, 110),
                # Plaza pillars
                pygame.Rect(3150, 400, 80, 80),
                pygame.Rect(3550, 400, 80, 80),
                pygame.Rect(3150, 850, 80, 80),
                pygame.Rect(3550, 850, 80, 80),
                # West corridor
                pygame.Rect(2700, 1950, 60, 110),
                pygame.Rect(2100, 2140, 60, 110),
                # Final arena pillars
                pygame.Rect(650, 1900, 80, 80),
                pygame.Rect(1050, 2300, 80, 80),
            ],

            enemies=[
                # Start room: wake up a few at a time as Merry advances
                (CyanButterfly, (500, 250)),
                (CyanButterfly, (550, 750)),
                (CyanButterfly, (700, 500)),
                (CyanButterfly, (800, 200)),
                (CyanButterfly, (850, 800)),
                (CyanButterfly, (950, 400)),
                (CyanButterfly, (1000, 650)),
                (CyanButterfly, (1050, 200)),
                (CyanButterfly, (1050, 800)),
                (CyanButterfly, (1080, 500)),

                # East corridor
                (CyanButterfly, (1450, 470)),
                (CyanButterfly, (1500, 630)),
                (CyanButterfly, (1850, 550)),
                (CyanButterfly, (2250, 460)),
                (CyanButterfly, (2300, 640)),
                (CyanButterfly, (2650, 550)),
                (CyanButterfly, (2800, 450)),
                (CyanButterfly, (2800, 650)),

                # Plaza
                (Angel, (3500, 650)),
                (CyanButterfly, (3050, 250)),
                (CyanButterfly, (3700, 250)),
                (CyanButterfly, (3050, 1050)),
                (CyanButterfly, (3700, 1050)),

                # South corridor
                (CyanButterfly, (3400, 1400)),
                (CyanButterfly, (3500, 1650)),
                (CyanButterfly, (3380, 1850)),
                (CyanButterfly, (3520, 1900)),
                (CyanButterfly, (3450, 2150)),

                # West corridor
                (CyanButterfly, (3000, 2020)),
                (CyanButterfly, (2950, 2180)),
                (CyanButterfly, (2500, 2100)),
                (CyanButterfly, (2200, 2020)),
                (CyanButterfly, (1850, 2180)),
                (CyanButterfly, (1650, 2050)),

                # Final arena
                (Angel, (700, 2150)),
                (CyanButterfly, (1350, 1800)),
                (CyanButterfly, (1350, 2500)),
                (CyanButterfly, (900, 1780)),
                (CyanButterfly, (900, 2520)),
                (CyanButterfly, (450, 1800)),
                (CyanButterfly, (450, 2500)),
            ],

            ammo=[
                (MagnumAmmo, (750, 850)),
                (MagnumAmmo, (1050, 350)),
                (MagnumAmmo, (2050, 470)),
                (MagnumAmmo, (2650, 650)),
                (MagnumAmmo, (2950, 650)),
                (MagnumAmmo, (3750, 650)),
                (MagnumAmmo, (3450, 1750)),
                (MagnumAmmo, (2450, 2200)),
                (MagnumAmmo, (1400, 2150)),
                (MagnumAmmo, (400, 2150)),
            ],

            # West wall of the final arena, north of the last ammo box.
            exit_area=pygame.Rect(300, 1920, 100, 140)
        )
