import pygame


class Character:
    '''
    Something that walks in four directions with an animated skin.
    '''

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
        '''
        Walks through the frames while moving; standing, it shows the first.
        '''
        if not moving:
            self.frame_index = 0
            return

        frame_count = len(self.skin.frames[self.direction])

        self.frame_index = (self.frame_index + self.animation_fps * dt) % frame_count

    @property
    def image(self):
        '''
        The frame shown now.
        '''
        return self.skin.frames[self.direction][int(self.frame_index)]

    @property
    def mask(self):
        '''
        The mask of the frame shown now, for exact collisions.
        '''
        return self.skin.masks[self.direction][int(self.frame_index)]

    @property
    def position(self):
        '''
        The top-left corner of its rect.
        '''
        return self.rect.topleft

    @property
    def center(self):
        '''
        The center of its rect.
        '''
        return self.rect.center

    def draw(self, screen, camera):
        '''
        Draws the character.
        '''
        screen.blit(self.image, camera.apply(self.rect))
