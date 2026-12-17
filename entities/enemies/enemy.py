import pygame


class Enemy:
    # Common interface for all enemies, used by Game.

    DAMAGE = 0
    ADRENALINE_REWARD = 0

    # Enemies sleep until Merry comes this close or shoots them, so a long
    # level does not send every creature after her at once. About half the
    # screen's diagonal: they wake up as they come into view.
    ACTIVATION_DISTANCE = 500


    def __init__(self):
        self.released_objects = []
        self.awake = False


    @property
    def projectile_blockers(self):
        # Objects that stop projectiles before they reach the enemy.
        return []


    @property
    def dead(self):
        raise NotImplementedError


    def take_damage(self, damage):
        raise NotImplementedError


    def damages_player(self, player):
        return False


    def notices(self, player):
        distance = pygame.Vector2(self.rect.center).distance_to(player.center)

        return distance <= self.ACTIVATION_DISTANCE


    def idle(self, dt):
        # Called instead of `update` while the enemy is asleep.
        pass


    def attack(self, player, dt):
        if self.damages_player(player):
            player.take_damage(self.DAMAGE)


    def pop_released_objects(self):
        released = self.released_objects
        self.released_objects = []

        return released


    def update(self, player, dt, level):
        pass


    def draw(self, screen, camera):
        pass
