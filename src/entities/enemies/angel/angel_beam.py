import math

import pygame


class AngelBeam:
    '''
    Beam made of the charge orb stretched to its current reach.

    The orb is cut in half: one half sits at the origin, the other at the
    tip, and the middle column is repeated between them. The beam becomes
    a capsule with an even border and undistorted pixels.
    '''

    DAMAGE_PER_SECOND = 25

    # The beam tip follows the player's distance, but at most at this
    # speed: backing away fast enough gets the player out of reach.
    EXTEND_SPEED = 150  # pixels per second

    def __init__(self, image, position, direction, length):
        '''
        image: last frame of the charge orb (width = height).
        length: starts at the player's distance when the beam fires.
        '''
        width, height = image.get_size()
        half = width // 2

        self.left_cap = image.subsurface((0, 0, half, height))
        self.right_cap = image.subsurface((half, 0, width - half, height))
        self.middle = image.subsurface((half, 0, 1, height))

        self.position = pygame.Vector2(position)
        self.direction = pygame.Vector2(direction).normalize()
        self.length = length

    def update(self, position, direction, target_length, dt):
        '''
        Follows the eye and grows toward its target length.
        '''
        self.position = pygame.Vector2(position)

        if direction.length_squared() > 0:
            self.direction = pygame.Vector2(direction).normalize()

        max_step = self.EXTEND_SPEED * dt
        difference = target_length - self.length

        self.length = max(0, self.length + max(-max_step, min(difference, max_step)))

    def get_end_position(self):
        '''
        Where the beam's tip is.
        '''
        return self.position + self.direction * self.length

    def hits(self, point, radius):
        '''
        True if `point` is within `radius` of the beam tip.

        The beam comes from above: the rest of it passes over the player
        and only the tip, where it touches the ground, deals damage.
        '''
        return self.get_end_position().distance_to(point) <= radius

    def _build_image(self):
        length = round(self.length)
        cap_width = self.left_cap.get_width()
        height = self.left_cap.get_height()

        image = pygame.Surface((cap_width * 2 + length, height), pygame.SRCALPHA)

        image.blit(self.left_cap, (0, 0))

        if length > 0:
            image.blit(pygame.transform.scale(self.middle, (length, height)), (cap_width, 0))

        image.blit(self.right_cap, (cap_width + length, 0))

        angle = -math.degrees(math.atan2(self.direction.y, self.direction.x))

        return pygame.transform.rotate(image, angle)

    def draw(self, screen, camera):
        '''
        Draws the beam from the eye to its tip.
        '''
        image = self._build_image()

        center = (self.position + self.get_end_position()) / 2

        rect = image.get_rect(center=center)

        screen.blit(image, camera.apply(rect))
