import pygame

from entities.enemies.angel.forms.angel_form_1 import AngelForm1
from entities.enemies.angel.forms.angel_form_2 import AngelForm2
from entities.enemies.enemy import Enemy


class Angel(Enemy):
    '''
    Enemy with several forms; dies when it leaves the last one.

    Form 1: keeps a medium distance and stabs with one of its orbiting
            swords; falls after 3 shots and drops the swords.
    Form 2: an eye that backs away and fires a continuous-damage beam;
            one shot to the eye kills it.
    '''

    ADRENALINE_REWARD = 25

    def __init__(self, position):
        super().__init__()

        self.position = pygame.Vector2(position)

        self.form_index = 0

        self.forms = [
            AngelForm1(self),
            AngelForm2(self),
        ]

        self.current_form.enter()

        self.rect = self.current_form.rect

    @property
    def current_form(self):
        '''
        The form the angel fights in now.
        '''
        return self.forms[min(self.form_index, len(self.forms) - 1)]

    @property
    def dead(self):
        '''
        Whether it went through all its forms.
        '''
        return self.form_index >= len(self.forms)

    @property
    def projectile_blockers(self):
        '''
        What stops projectiles before they reach the current form.
        '''
        if self.dead:
            return []

        return self.current_form.projectile_blockers

    def move_to(self, position, level):
        '''
        Moves the angel without letting it leave the floor area.
        '''
        bounds = level.floor_bounds

        self.position.update(
            max(bounds.left, min(position[0], bounds.right)), max(bounds.top, min(position[1], bounds.bottom))
        )

    def next_form(self):
        '''
        Leaves the current form behind and enters the next.
        '''
        self.released_objects.extend(self.current_form.release_objects())

        self.form_index += 1

        if not self.dead:
            self.current_form.enter()
            self.rect = self.current_form.rect

    def take_damage(self, damage):
        '''
        Passes the damage to the current form.
        '''
        if not self.dead:
            self.current_form.take_damage(damage)

    def attack(self, player, dt):
        '''
        Attacks the player with the current form.
        '''
        if not self.dead:
            self.current_form.attack(player, dt)

    def update(self, player, dt, level):
        '''
        Advances the current form by dt seconds.
        '''
        if self.dead:
            return

        self.current_form.update(player, dt, level)

        if not self.dead:
            self.rect = self.current_form.rect

    def draw(self, screen, camera):
        '''
        Draws the current form.
        '''
        if not self.dead:
            self.current_form.draw(screen, camera)
