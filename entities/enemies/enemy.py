class Enemy:
    # Common interface for all enemies, used by Game.

    DAMAGE = 0
    ADRENALINE_REWARD = 0


    def __init__(self):
        self.released_objects = []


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
