import math

import pygame

from utils.assets import load_image


class Observer:
    '''
    A small white figure that follows Merry once the game is finished.

    It gives nothing and takes nothing: it does not fight, give resources
    or open paths (pillar 2). It floats, so it ignores the scenery, and it
    is not an enemy, so bullets go through it without hitting it, damaging
    it or changing what it does. It only follows Merry and looks at her.

    Sprite and bob come from Humanity Simulator.
    '''
    # One step above Merry's scale of 2, so its eye reads at a glance.
    SCALE = 3

    # Frames in the sprite sheet, left to right.
    DIRECTIONS = ("down", "left", "right", "up")

    # Same bob as in Humanity Simulator, in native pixels.
    BOB_PIXELS = 2
    BOB_SPEED = 2.5

    # Distance it keeps from Merry, measured between its point on the
    # ground and her feet.
    FOLLOW_DISTANCE = 70

    # How fast it closes the gap: the higher, the tighter it follows.
    # Exponential, so it catches up even at Merry's top speed.
    FOLLOW_RATE = 4

    # How high above its point on the ground it floats.
    FLOAT_HEIGHT = 40


    def __init__(self, position):
        sheet = load_image("images", "characters", "observer", "observer.png")
        size = sheet.get_height()

        self.frames = {
            direction: pygame.transform.scale_by(
                sheet.subsurface((index * size, 0, size, size)),
                self.SCALE
            )
            for index, direction in enumerate(self.DIRECTIONS)
        }

        # Its point on the ground, under it.
        self.position = pygame.Vector2(position)
        self.direction = "down"
        self.time = 0.0


    def update(self, merry, dt):
        self.time += dt

        feet = pygame.Vector2(merry.rect.midbottom)
        offset = self.position - feet

        # Heads for the point at FOLLOW_DISTANCE from Merry, on its side of
        # her, so it trails behind wherever she goes.
        if offset.length_squared() > self.FOLLOW_DISTANCE ** 2:
            target = feet + offset.normalize() * self.FOLLOW_DISTANCE
            self.position += (target - self.position) * min(
                1,
                self.FOLLOW_RATE * dt
            )

        self.direction = self._facing(feet - self.position)


    @staticmethod
    def _facing(towards):
        # Always looks at Merry.
        if abs(towards.x) > abs(towards.y):
            return "right" if towards.x > 0 else "left"

        return "down" if towards.y > 0 else "up"


    def _image_rect(self):
        # Where its frame is drawn in the level, bob included.
        bob = math.sin(self.time * self.BOB_SPEED) * self.BOB_PIXELS
        bob *= self.SCALE

        return self.frames[self.direction].get_rect(
            midbottom=(
                round(self.position.x),
                round(self.position.y - self.FLOAT_HEIGHT + bob)
            )
        )


    @property
    def body_rect(self):
        '''
        The visible part of its frame, in the level. Only used to notice a
        bullet going through it: nothing ever collides with it.
        '''
        image = self.frames[self.direction]
        rect = self._image_rect()

        return image.get_bounding_rect().move(rect.topleft)


    def draw(self, screen, camera):
        image = self.frames[self.direction]
        screen.blit(image, camera.apply(self._image_rect()))
