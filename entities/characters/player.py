import pygame

from entities.characters.character import Character
from utils import clock


class Player(Character):
    '''
    The character the player controls: health, adrenaline and a weapon.
    '''

    MAX_HEALTH = 100
    DAMAGE_COOLDOWN = 500

    MAX_ADRENALINE = 100
    ADRENALINE_DECAY = 1
    ADRENALINE_DECAY_DELAY = 1000
    ADRENALINE_DECAY_COOLDOWN = 500

    # Each kill in a streak gives more adrenaline than the one before, up
    # to a maximum: killing again is the way not to stop. The streak
    # drains like the bar: after the same delay it loses one count at the
    # bar's pace, and the next kill goes on from what is left.
    KILL_STREAK_DECAY_DELAY = ADRENALINE_DECAY_DELAY
    KILL_STREAK_DECAY_COOLDOWN = ADRENALINE_DECAY_COOLDOWN
    # The bonus is what the HUD shows: "x3" is 30% more than the base.
    # The first kill, which shows no count, gives only the base.
    KILL_STREAK_BONUS = 0.10  # extra per count of the streak
    KILL_STREAK_MAX_MULTIPLIER = 2.0
    # Bonuses at a full bar. They scale with adrenaline: half the bar
    # gives half the bonus. Adrenaline never changes damage: the magnum
    # is already lethal on its own.
    ADRENALINE_MAX_SPEED_BONUS = 300  # extra pixels/s (doubles the speed)
    ADRENALINE_MAX_RELOAD_BONUS = 1.0  # reloads 100% faster

    MOVEMENT_KEYS = (
        ((pygame.K_LEFT, pygame.K_a), "left", (-1, 0)),
        ((pygame.K_RIGHT, pygame.K_d), "right", (1, 0)),
        ((pygame.K_UP, pygame.K_w), "up", (0, -1)),
        ((pygame.K_DOWN, pygame.K_s), "down", (0, 1)),
    )

    def __init__(self, skin, position, weapon):
        super().__init__(skin, position)

        self.max_health = self.MAX_HEALTH
        self.health = self.max_health
        self.last_damage = -self.DAMAGE_COOLDOWN

        self.max_adrenaline = self.MAX_ADRENALINE
        self.adrenaline = 0
        self.last_adrenaline = 0
        self.last_adrenaline_decay = 0

        self.kill_streak = 0
        self.last_kill = 0

        self.weapon = weapon
        self.previous_position = self.position

    @property
    def dead(self):
        '''
        Whether its health ran out.
        '''
        return self.health <= 0

    def take_damage(self, damage):
        '''
        Impact damage: respects the invulnerability window after each hit.
        '''
        current_time = clock.now()

        if current_time - self.last_damage < self.DAMAGE_COOLDOWN:
            return

        self.last_damage = current_time
        self.health = max(0, self.health - damage)

    def take_damage_over_time(self, damage_per_second, dt):
        '''
        Continuous damage (e.g. beams): ignores invulnerability.
        '''
        self.health = max(0, self.health - damage_per_second * dt)

    def add_adrenaline(self, amount):
        '''
        Gains adrenaline, up to the most it can hold.
        '''
        self.adrenaline = min(self.adrenaline + amount, self.max_adrenaline)

        self.last_adrenaline = clock.now()

    def register_kill(self, reward):
        '''Adrenaline for a kill, more for each kill in a streak.'''
        self.kill_streak = self.current_streak + 1
        self.last_kill = clock.now()

        multiplier = 1.0

        if self.kill_streak >= 2:
            multiplier = min(1 + self.KILL_STREAK_BONUS * self.kill_streak, self.KILL_STREAK_MAX_MULTIPLIER)

        self.add_adrenaline(reward * multiplier)

    @property
    def current_streak(self):
        '''What is left of the streak, as it drains after the last kill.'''
        since_kill = clock.now() - self.last_kill

        if since_kill < self.KILL_STREAK_DECAY_DELAY:
            return self.kill_streak

        # One count right at the delay, as the bar, then one per cooldown.
        lost = 1 + ((since_kill - self.KILL_STREAK_DECAY_DELAY) // self.KILL_STREAK_DECAY_COOLDOWN)

        return max(0, self.kill_streak - lost)

    def update_adrenaline(self):
        '''
        Loses adrenaline over time once it stops gaining it.
        '''
        current_time = clock.now()

        since_gain = current_time - self.last_adrenaline
        since_decay = current_time - self.last_adrenaline_decay

        if since_gain < self.ADRENALINE_DECAY_DELAY:
            return

        if since_decay < self.ADRENALINE_DECAY_COOLDOWN:
            return

        self.last_adrenaline_decay = current_time

        self.adrenaline = max(0, self.adrenaline - self.ADRENALINE_DECAY)

    @property
    def adrenaline_ratio(self):
        '''
        Adrenaline as a share of the most it can hold.
        '''
        return self.adrenaline / self.max_adrenaline

    def current_speed(self):
        '''
        Its speed, faster with adrenaline.
        '''
        return self.speed + self.adrenaline_ratio * self.ADRENALINE_MAX_SPEED_BONUS

    def reload_speed_multiplier(self):
        '''
        How much faster it reloads with adrenaline.
        '''
        return 1 + self.adrenaline_ratio * self.ADRENALINE_MAX_RELOAD_BONUS

    def move(self, velocity, dt, level):
        '''
        Each axis is tested separately so the player can slide along walls.
        '''
        for axis in (0, 1):
            new_position = self.float_position.copy()
            new_position[axis] += velocity[axis] * dt

            new_rect = self.rect.copy()
            new_rect.topleft = (round(new_position.x), round(new_position.y))

            if level.can_move(new_rect):
                self.float_position = new_position
                self.rect.topleft = new_rect.topleft

    @property
    def moved(self):
        '''
        Whether it moved in the last update.
        '''
        return self.position != self.previous_position

    def update(self, keys, level, dt):
        '''
        Walks with the keys held for dt seconds.
        '''
        self.previous_position = self.position

        direction = pygame.Vector2()

        for key_codes, facing, step in self.MOVEMENT_KEYS:
            if any(keys[key] for key in key_codes):
                self.direction = facing
                direction += step

        moving = direction.length_squared() > 0

        if moving:
            # Normalize so diagonal movement is not faster.
            velocity = direction.normalize() * self.current_speed()
            self.move(velocity, dt, level)

        self.animate(moving, dt)

    def aim(self, camera, dt):
        '''
        Points the weapon at the mouse.
        '''
        self.weapon.reload_speed_multiplier = self.reload_speed_multiplier()

        self.weapon.update(self.center, camera.position, dt)

    def draw(self, screen, camera):
        '''
        Draws the character and its weapon.
        '''
        super().draw(screen, camera)

        self.weapon.draw(screen, camera)
