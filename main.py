import sys
from pathlib import Path


# Modules import each other from src/ (e.g. `from game import Game`).
sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

import pygame


def main():
    '''
    The game is made for pygame-ce. Plain pygame installs under the same name
    and lacks parts of it, so stop with a clear message instead of failing
    midway.
    '''
    if not getattr(pygame, "IS_CE", False):
        sys.exit(
            "Merry needs pygame-ce, but plain pygame is installed.\nInstall it with: pip install -r requirements.txt"
        )

    from game import Game

    pygame.init()

    game = Game()
    game.run()

    pygame.quit()


if __name__ == "__main__":
    main()
