import pygame

from entities.enemies.enemy import Enemy


class Butterfly(Enemy):
    '''
    An enemy that flies toward the player and hurts on contact.
    '''

    DAMAGE = 10
    ADRENALINE_REWARD = 10

    def __init__(self, skin, position, speed=120, health=1, animation_fps=9):
        # speed: pixels per second.
        super().__init__()

        self.skin = skin

        self.position = pygame.Vector2(position)
        self.rect = self.skin.frames[0].get_rect(center=self.position)

        self.frame_index = 0
        self.animation_fps = animation_fps

        self.speed = speed
        self.health = health

    def animate(self, dt):
        '''
        Flaps its wings for dt seconds.
        '''
        self.frame_index = (self.frame_index + self.animation_fps * dt) % len(self.skin.frames)

    def idle(self, dt):
        '''
        Hovers in place, flapping its wings.
        '''
        self.animate(dt)

    def take_damage(self, damage):
        '''
        Loses health.
        '''
        self.health = max(0, self.health - damage)

    def damages_player(self, player):
        '''
        Whether it touches the player.
        '''
        return self.rect.colliderect(player.rect)

    @property
    def dead(self):
        '''
        Whether its health ran out.
        '''
        return self.health <= 0

    def update(self, player, dt, level):
        '''
        Flies toward the player for dt seconds.
        '''
        direction = pygame.Vector2(player.center) - self.position

        if direction.length_squared() > 0:
            self.position += direction.normalize() * self.speed * dt

        self.rect.center = self.position

        self.animate(dt)

    def draw(self, screen, camera):
        '''
        Draws the current frame.
        '''
        frame = self.skin.frames[int(self.frame_index)]

        rect = frame.get_rect(center=self.rect.center)

        screen.blit(frame, camera.apply(rect))
