import pygame


class Ammo:
    '''
    Ammunition lying on the floor, picked up by walking over it.
    '''

    AMMO_AMOUNT = 6

    def __init__(self, image, position, scale=1):
        self.image = pygame.transform.scale_by(image, scale)
        self.rect = self.image.get_rect(center=position)

    def draw(self, screen, camera):
        '''
        Draws the ammunition.
        '''
        screen.blit(self.image, camera.apply(self.rect))
