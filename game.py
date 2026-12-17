import pygame

from effects.blood_pool import BloodPool
from entities.characters.merry import Merry
from graphics.camera import Camera
from maps.map import Map
from settings import (
    FPS,
    MAX_DT,
    SCREEN_SIZE,
    SCREEN_TITLE,
    SKY_COLOR,
    START_LEVEL
)
from ui.hud import HUD
from utils.save import delete_save, load_save, write_save


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption(SCREEN_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        self.camera = Camera(self.screen.get_size())
        self.hud = HUD()

        self.game_over_font = pygame.font.Font(None, 72)
        self.game_over_small_font = pygame.font.Font(None, 32)

        self.ammo_pickups = []
        self.projectiles = []
        self.enemies = []
        self.blood = []
        self.dropped_swords = []

        # Until there is a menu, the game always continues from the save.
        self.continue_game()


    def restart(self):
        self.level = Map.get_level(self.current_level)

        self.ammo_pickups.clear()
        self.projectiles.clear()
        self.enemies.clear()
        self.blood.clear()
        self.dropped_swords.clear()

        self.player = Merry(self.level.player_spawn)

        if self.level_start_ammo is not None:
            weapon = self.player.weapon
            weapon.ammo, weapon.reserve_ammo = self.level_start_ammo

        self.create_level_entities()

        self.game_over = False
        self.finished = False


    def continue_game(self):
        saved = load_save()

        if saved is None or saved[0] >= Map.level_count():
            self.new_game()
            return

        # Ammo Merry has at the start of the current level, as
        # (magazine, reserve). Dying restarts the level with it.
        self.current_level, self.level_start_ammo = saved

        self.restart()


    def new_game(self):
        self.current_level = START_LEVEL

        # None means a new magnum's default ammo.
        self.level_start_ammo = None

        self.restart()

        weapon = self.player.weapon
        self.level_start_ammo = (weapon.ammo, weapon.reserve_ammo)

        self.save_progress()


    def next_level(self):
        weapon = self.player.weapon
        self.level_start_ammo = (weapon.ammo, weapon.reserve_ammo)

        self.current_level += 1

        if self.current_level >= Map.level_count():
            # No level after this one yet. Next launch starts a new game.
            self.finished = True
            self.clear_progress()
            return

        self.restart()
        self.save_progress()


    def save_progress(self):
        # Saves at the start of each level. A failed write must not stop
        # the game: the player only loses the save.
        try:
            write_save(self.current_level, self.level_start_ammo)
        except OSError as error:
            print(f"Could not save the game: {error}")


    def clear_progress(self):
        try:
            delete_save()
        except OSError as error:
            print(f"Could not delete the save: {error}")


    def create_level_entities(self):
        for enemy_type, position in self.level.enemies:
            self.enemies.append(enemy_type(position))

        for ammo_type, position in self.level.ammo:
            self.ammo_pickups.append(ammo_type(position))


    def create_blood(self, position):
        self.blood.append(BloodPool(position))


    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.finished:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.new_game()

                continue

            if self.game_over:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.restart()

                continue

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == pygame.BUTTON_LEFT
            ):
                projectile = self.player.weapon.shoot()

                if projectile:
                    self.projectiles.append(projectile)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.player.weapon.reload()


    def update_ammo_pickups(self):
        for pickup in self.ammo_pickups[:]:
            if self.player.rect.colliderect(pickup.rect):
                self.player.weapon.add_ammo(pickup.AMMO_AMOUNT)

                self.ammo_pickups.remove(pickup)


    def update_enemies(self, dt):
        for enemy in self.enemies:
            if not enemy.awake:
                enemy.awake = enemy.notices(self.player)

            if not enemy.awake:
                enemy.idle(dt)
                continue

            enemy.update(self.player, dt, self.level)
            enemy.attack(self.player, dt)

            self.dropped_swords.extend(enemy.pop_released_objects())


    def update_dropped_swords(self, dt):
        for sword in self.dropped_swords:
            sword.update(dt)

            if sword.damages_player(self.player):
                self.player.take_damage(sword.DAMAGE)


    def projectile_hit(self, projectile):
        '''
        Applies the first impact along the projectile's path.

        Returns True if the projectile hit something and must be removed.
        '''
        for test_rect in projectile.swept_rects():
            for enemy in self.enemies:
                if enemy.dead:
                    continue

                for blocker in enemy.projectile_blockers:
                    if blocker.collides_with(test_rect, projectile.mask):
                        return True

                if enemy.rect.colliderect(test_rect):
                    enemy.awake = True
                    enemy.take_damage(projectile.damage)
                    return True

        return False


    def update_projectiles(self, dt):
        for projectile in self.projectiles[:]:
            projectile.update(dt)

            if (
                self.projectile_hit(projectile)
                or not self.level.bounds.collidepoint(projectile.position)
            ):
                self.projectiles.remove(projectile)


    def remove_dead_enemies(self):
        for enemy in self.enemies[:]:
            if not enemy.dead:
                continue

            self.dropped_swords.extend(enemy.pop_released_objects())

            self.enemies.remove(enemy)

            self.player.add_adrenaline(enemy.ADRENALINE_REWARD)


    def update_blood(self, dt):
        for blood in self.blood:
            blood.update(dt)


    def update(self, dt):
        if self.finished:
            return

        if self.game_over:
            self.update_blood(dt)
            return

        keys = pygame.key.get_pressed()

        # The player moves first; the camera follows in the same frame,
        # and only then is the aim computed with the updated camera.
        self.player.update(keys, self.level, dt)
        self.camera.update(self.player.rect, self.level.size)
        self.player.aim(self.camera, dt)

        if self.level.reached_exit(self.player.rect):
            self.next_level()
            return

        self.update_ammo_pickups()
        self.update_enemies(dt)
        self.update_dropped_swords(dt)
        self.update_projectiles(dt)
        self.remove_dead_enemies()
        self.update_blood(dt)

        self.player.update_adrenaline()

        if self.player.dead:
            self.create_blood(self.player.rect.midbottom)

            self.game_over = True


    def _draw_centered_text(self, text, font, offset_y):
        surface = font.render(text, True, (255, 255, 255))

        rect = surface.get_rect(
            center=(
                self.screen.get_width() // 2,
                self.screen.get_height() // 2 + offset_y
            )
        )

        self.screen.blit(surface, rect)


    def _draw_message(self, title, subtitle):
        overlay = pygame.Surface(self.screen.get_size())
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))

        self.screen.blit(overlay, (0, 0))

        self._draw_centered_text(title, self.game_over_font, -30)
        self._draw_centered_text(subtitle, self.game_over_small_font, 40)


    def draw(self):
        self.screen.fill(SKY_COLOR)

        self.level.draw(self.screen, self.camera)

        drawables = (
            self.blood
            + self.ammo_pickups
            + [self.player]
            + self.enemies
            + self.dropped_swords
            + self.projectiles
        )

        for drawable in drawables:
            drawable.draw(self.screen, self.camera)

        self.hud.draw(self.screen, self.player)

        if self.finished:
            self._draw_message("TO BE CONTINUED", "Press R to play again")
        elif self.game_over:
            self._draw_message("LOVE WINS", "Press R to try again")

        pygame.display.flip()


    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

            self.handle_events()
            self.update(dt)
            self.draw()
