import pygame

from entities.projectiles.projectile import Projectile
from ui.canvas import to_units
from utils import clock
from utils.assets import load_image


class Weapon:
    '''
    A gun aimed at the mouse, with a magazine, reserve ammunition and
    reloading.
    '''

    MUZZLE_FLASH_DURATION = 50

    def __init__(
        self,
        image,
        projectile_image,
        muzzle_flash_image,
        distance=30,
        projectile_speed=600,
        projectile_damage=25,
        projectile_scale=0.5,
        muzzle_offset=(20, -3),
        fire_cooldown=150,
        recoil_amount=6,
        recoil_recovery=60,
        capacity=6,
        reserve_ammo=6,
        reload_time=1500,
    ):
        '''
        projectile_speed: pixels per second.
        recoil_recovery: recoil pixels recovered per second.
        fire_cooldown / reload_time: milliseconds.
        '''
        self.image = image
        self.projectile_image = projectile_image
        self.muzzle_flash_image = muzzle_flash_image

        self.distance = distance

        self.projectile_speed = projectile_speed
        self.projectile_damage = projectile_damage
        self.projectile_scale = projectile_scale

        self.fire_cooldown = fire_cooldown
        self.last_shot = -fire_cooldown

        self.recoil = 0
        self.recoil_amount = recoil_amount
        self.recoil_recovery = recoil_recovery

        self.muzzle_flash_until = 0
        self.muzzle_flash_position = pygame.Vector2()
        self.muzzle_offset = pygame.Vector2(muzzle_offset)

        self.capacity = capacity
        self.ammo = capacity
        self.reserve_ammo = reserve_ammo

        self.reloading = False
        self.reload_time = reload_time
        self.reload_progress = 0

        # Set by the weapon owner every frame (e.g. adrenaline).
        self.reload_speed_multiplier = 1

        self.position = pygame.Vector2()
        self.direction = pygame.Vector2(1, 0)
        self.angle = 0

    @staticmethod
    def load(*parts):
        '''
        Loads one of the weapons' images.
        '''
        return load_image("images", "weapons", *parts)

    def get_muzzle_position(self):
        '''
        Where the shots come out, for the way the weapon points.
        '''
        offset = pygame.Vector2(self.muzzle_offset)

        if self.direction.x < 0:
            offset.y *= -1

        return self.position + offset.rotate(-self.angle)

    def add_ammo(self, amount):
        '''
        Adds to the reserve ammunition.
        '''
        self.reserve_ammo += amount

    def reload(self):
        '''
        Starts reloading, if there is room in the magazine and ammunition to
        fill it.
        '''
        if self.reloading:
            return

        if self.ammo >= self.capacity:
            return

        if self.reserve_ammo <= 0:
            return

        self.reloading = True
        self.reload_progress = 0

    def _update_reload(self, dt):
        # Progress accumulates frame by frame: if the reload speed changes
        # midway (adrenaline drops), the rest of the reload follows it.
        self.reload_progress += dt * 1000 * self.reload_speed_multiplier

        if self.reload_progress < self.reload_time:
            return

        amount = min(self.capacity - self.ammo, self.reserve_ammo)

        self.ammo += amount
        self.reserve_ammo -= amount

        self.reloading = False

    def shoot(self):
        '''
        Fires a shot and returns it, or None if it can't fire now.
        '''
        current_time = clock.now()

        if self.reloading:
            return None

        if self.ammo <= 0:
            return None

        if current_time - self.last_shot < self.fire_cooldown:
            return None

        self.last_shot = current_time
        self.ammo -= 1

        self.recoil = self.recoil_amount

        muzzle_position = self.get_muzzle_position()

        self.muzzle_flash_position = muzzle_position
        self.muzzle_flash_until = current_time + self.MUZZLE_FLASH_DURATION

        return Projectile(
            self.projectile_image,
            muzzle_position,
            self.direction,
            self.projectile_speed,
            self.projectile_damage,
            self.projectile_scale,
        )

    def update(self, owner_center, camera_position, dt):
        '''
        Points at the mouse and goes on reloading for dt seconds.
        '''
        mouse_position = pygame.Vector2(to_units(pygame.mouse.get_pos())) + camera_position

        direction = mouse_position - owner_center

        if direction.length_squared() != 0:
            self.direction = direction.normalize()
            self.angle = self.direction.angle_to(pygame.Vector2(1, 0))

        self.recoil = max(self.recoil - self.recoil_recovery * dt, 0)

        if self.reloading:
            self._update_reload(dt)

        self.position = pygame.Vector2(owner_center) + self.direction * (self.distance - self.recoil)

    def draw(self, screen, camera):
        '''
        Draws the weapon and its muzzle flash.
        '''
        image = self.image

        if self.direction.x < 0:
            image = pygame.transform.flip(image, False, True)

        image = pygame.transform.rotate(image, self.angle)

        rect = image.get_rect(center=self.position)

        screen.blit(image, camera.apply(rect))

        if clock.now() < self.muzzle_flash_until:
            flash = pygame.transform.rotate(self.muzzle_flash_image, self.angle)

            flash_rect = flash.get_rect(center=self.muzzle_flash_position)

            screen.blit(flash, camera.apply(flash_rect))
