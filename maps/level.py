from itertools import pairwise

import pygame

from settings import EXIT_COLOR, OBSTACLE_COLOR
from utils.assets import load_image


def is_covered(rect, areas):
    '''
    True if `rect` is fully covered by the union of `areas`.

    Splits `rect` at the edges of the areas that touch it and checks that
    the center of every cell is inside some area. Works even when the rect
    crosses the seam between two areas.
    '''
    clips = [
        clip for clip in (area.clip(rect) for area in areas)
        if clip.width and clip.height
    ]

    if not clips:
        return False

    xs = sorted({rect.left, rect.right}.union(
        edge for clip in clips for edge in (clip.left, clip.right)
    ))
    ys = sorted({rect.top, rect.bottom}.union(
        edge for clip in clips for edge in (clip.top, clip.bottom)
    ))

    for left, right in pairwise(xs):
        center_x = (left + right) / 2

        for top, bottom in pairwise(ys):
            center_y = (top + bottom) / 2

            if not any(
                clip.left <= center_x < clip.right
                and clip.top <= center_y < clip.bottom
                for clip in clips
            ):
                return False

    return True


class Level:
    FLOOR_TILE_SCALE = 2


    def __init__(
        self,
        size,
        player_spawn,
        floor_areas,
        obstacles,
        enemies,
        ammo,
        exit_area
    ):
        self.size = size
        self.player_spawn = player_spawn

        self.floor_areas = floor_areas
        self.obstacles = obstacles

        self.enemies = enemies
        self.ammo = ammo

        # Reaching it ends the level. It is always open: the player never
        # has to stop and clear the level to leave (pillar 3).
        self.exit_area = exit_area

        self.bounds = pygame.Rect((0, 0), self.size)

        # Rect around the whole floor: flying enemies stay inside it so
        # they do not drift off into the sky.
        self.floor_bounds = floor_areas[0].unionall(floor_areas[1:])

        self.floor_surface = self._render_floor()


    def _render_floor(self):
        # Draws the floor once onto a surface the size of the level.
        tile = pygame.transform.scale_by(
            load_image("images", "maps", "floor.png"),
            self.FLOOR_TILE_SCALE
        )

        tile_width, tile_height = tile.get_size()

        surface = pygame.Surface(self.size, pygame.SRCALPHA)

        for floor in self.floor_areas:
            surface.set_clip(floor)

            # Tiles follow a global grid, so neighboring areas fit together
            # without a visible seam.
            start_x = floor.left - floor.left % tile_width
            start_y = floor.top - floor.top % tile_height

            for x in range(start_x, floor.right, tile_width):
                for y in range(start_y, floor.bottom, tile_height):
                    surface.blit(tile, (x, y))

        surface.set_clip(None)

        return surface


    def can_walk(self, movement_rect):
        return is_covered(movement_rect, self.floor_areas)


    def can_move(self, rect):
        # Only the bottom half (the feet) collides with the scenery.
        movement_rect = pygame.Rect(
            rect.left,
            rect.centery,
            rect.width,
            rect.height // 2
        )

        if not self.can_walk(movement_rect):
            return False

        return movement_rect.collidelist(self.obstacles) == -1


    def reached_exit(self, rect):
        # Same feet rule as the scenery: the exit counts once the feet are
        # on it.
        return self.exit_area.collidepoint(rect.midbottom)


    def draw(self, screen, camera):
        screen.blit(self.floor_surface, camera.apply(self.bounds))

        # Placeholder until the gate pixel art exists.
        pygame.draw.rect(screen, EXIT_COLOR, camera.apply(self.exit_area))

        for obstacle in self.obstacles:
            pygame.draw.rect(screen, OBSTACLE_COLOR, camera.apply(obstacle))
