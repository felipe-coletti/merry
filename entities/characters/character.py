import pygame


class Character:
    def __init__(self, skin, position, speed=300, animation_fps=6):
        '''
        speed: pixels per second.
        animation_fps: animation frames per second while walking.
        '''
        self.skin = skin
        self.direction = "down"
        self.frame_index = 0

        self.rect = self.image.get_rect(topleft=position)

        # Floating-point position: Rect only stores integers, and small
        # per-frame movements would be lost to rounding.
        self.float_position = pygame.Vector2(self.rect.topleft)

        self.animation_fps = animation_fps

        self.speed = speed


    def animate(self, moving, dt):
        if not moving:
            self.frame_index = 0
            return

        frame_count = len(self.skin.frames[self.direction])

        self.frame_index = (
            self.frame_index + self.animation_fps * dt
        ) % frame_count


    @property
    def image(self):
        return self.skin.frames[self.direction][int(self.frame_index)]


    @property
    def mask(self):
        return self.skin.masks[self.direction][int(self.frame_index)]


    @property
    def position(self):
        return self.rect.topleft


    @property
    def center(self):
        return self.rect.center


    def draw(self, screen, camera):
        screen.blit(self.image, camera.apply(self.rect))
