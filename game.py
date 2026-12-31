from datetime import date

import pygame

from audio.sound import Audio
from dialogue.lines import LINES
from effects.blood_pool import BloodPool
from entities.characters.merry import Merry
from entities.characters.observer import Observer
from graphics.camera import Camera
from maps.map import Map
from settings import (
    CHRISTMAS_TITLE,
    FPS,
    LEVEL_END_COUNTDOWN,
    MAX_FRAME,
    SCREEN_SIZE,
    SCREEN_TITLE,
    SKY_COLOR,
    START_LEVEL,
    STEP,
)
from ui.canvas import Canvas, Font, set_scale, to_units
from ui.dialogue_box import DialogueBox
from ui.hud import HUD
from ui.level_end import LevelEndScreen
from ui.menu import Menu
from ui.overlay import dim, draw_centered_block
from utils import clock
from utils.i18n import LANGUAGES, set_language, tr
from utils.save import (
    WINDOW_SCALES,
    delete_save,
    load_save,
    load_settings,
    observer_unlocked,
    unlock_observer,
    valid_volume,
    write_save,
    write_settings,
)


CONTINUE_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)

# The Volume setting changes by this, in a step.
VOLUME_STEP = 0.1

# Where Settings is in the pause menu, to come back to it.
PAUSE_SETTINGS_INDEX = 1


class Game:
    '''
    The window, the loop, the menus and the level being played.
    '''

    def __init__(self):
        self.settings = load_settings()
        set_language(self.settings["language"])

        self.menu = Menu(SCREEN_TITLE, SCREEN_SIZE)
        pygame.display.set_caption(SCREEN_TITLE)

        # A level paused with Esc: it stays as it was, under the pause
        # menu, until it is resumed.
        self.paused = False

        self.apply_display()

        self.clock = pygame.time.Clock()

        # Seconds that passed and the game has not advanced yet.
        self.pending = 0.0
        self.running = True

        self.hud = HUD()

        self.game_over_font = Font(LevelEndScreen.TITLE_SIZE)
        self.game_over_small_font = Font(LevelEndScreen.TEXT_SIZE)

        self.ammo_pickups = []
        self.projectiles = []
        self.enemies = []
        self.blood = []
        self.dropped_swords = []

        self.observer_unlocked = observer_unlocked()

        self.dialogue = DialogueBox()
        self.audio = Audio()
        self.audio.volume = self.settings["volume"]

        # Ids of the lines Merry already said in this playthrough.
        self.lines_said = set()

        self.open_menu()

    def restart(self):
        '''
        Starts the current level again from the beginning.
        '''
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

        self.observer = None

        if self.observer_unlocked:
            # Starts beside Merry, at the distance it keeps from her.
            feet = self.player.rect.midbottom
            self.observer = Observer((feet[0] - Observer.FOLLOW_DISTANCE, feet[1]))

        self.kills = 0

        self.dialogue.clear()

        self.game_over = False
        self.level_end = None
        self.in_menu = False
        self.end_pause()

    def open_menu(self, selected=0):
        '''
        Leaving a paused level for the main menu ends the attempt; the save
        still holds the level start.
        '''
        self.end_pause()
        self.menu.overlay = False

        options = []

        if self.saved_progress() is not None:
            options.append((tr("Continue"), self.continue_game))

        options.append((tr("New game"), self.new_game))
        options.append((tr("Settings"), self.open_settings))
        options.append((tr("Quit"), self.quit))

        self.menu.title = self.menu_title(date.today())
        self.menu.set_options(options, selected=selected)
        self.in_menu = True
        self.audio.play_music()

    def pause(self):
        '''
        Stops the level and its clock and shows the pause menu.
        '''
        self.paused = True
        clock.pause()
        self.open_pause_menu()

    def open_pause_menu(self, selected=0):
        '''
        Shows the pause menu.
        '''
        options = [
            (tr("Resume"), self.resume),
            (tr("Settings"), self.open_settings),
            (tr("Main menu"), self.open_menu),
        ]

        self.menu.title = tr("Paused")
        self.menu.set_options(options, back=self.resume, selected=selected, centered=True)
        self.menu.overlay = True
        self.in_menu = True

    def resume(self):
        '''
        Goes back to the level.
        '''
        self.in_menu = False
        self.menu.overlay = False
        self.end_pause()

    def end_pause(self):
        '''
        Starts the level's clock again.
        '''
        self.paused = False
        clock.resume()

    def update_music(self, dt):
        '''
        In full in the menu. In a level, as loud as Merry's adrenaline:
        calm, she hears only the shots. It fades out when she dies and at
        the end of a level.
        '''
        if self.paused:
            # It stays as the level left it.
            loudness = self.player.adrenaline / self.player.max_adrenaline
        elif self.in_menu:
            loudness = 1.0
        elif self.game_over or self.level_end:
            loudness = 0.0
        else:
            loudness = self.player.adrenaline / self.player.max_adrenaline

        self.audio.set_music_loudness(loudness)
        self.audio.update(dt)

    def open_settings(self, selected=0):
        '''
        Shows the settings.
        '''
        settings = self.settings
        options = [
            (
                lambda: tr("Screen:  < {value} >", value=tr("Fullscreen" if settings["fullscreen"] else "Window")),
                None,
                self.change_fullscreen,
            )
        ]

        # The window's size means nothing in fullscreen.
        if not settings["fullscreen"]:
            options.append(
                (
                    lambda: tr(
                        "Window size:  < {width} × {height} >",
                        width=self.window_size()[0],
                        height=self.window_size()[1],
                    ),
                    None,
                    self.change_window_scale,
                )
            )

        options.append(
            (lambda: tr("Volume:  < {percent}% >", percent=round(settings["volume"] * 100)), None, self.change_volume)
        )
        options.append(
            (
                # Each language in its own name, so anyone can find theirs.
                lambda: tr("Language:  < {value} >", value=LANGUAGES[settings["language"]]),
                None,
                self.change_language,
            )
        )
        options.append((tr("Back"), self.close_settings))

        self.menu.title = tr("Settings")
        self.menu.set_options(options, back=self.close_settings, selected=selected, centered=True)

    def close_settings(self):
        '''
        Back where Settings was opened from, on Settings.
        '''
        if self.paused:
            self.open_pause_menu(selected=PAUSE_SETTINGS_INDEX)
        else:
            self.open_menu(selected=self.settings_index)

    @property
    def settings_index(self):
        '''
        Where Settings is in the main menu.
        '''
        return 1 if self.saved_progress() is None else 2

    def window_size(self):
        '''
        The window's size for the window size setting.
        '''
        scale = self.settings["window_scale"]

        # A size saved on a bigger screen falls back to the largest that
        # fits this one.
        if scale not in self.window_scales():
            scale = self.window_scales()[-1]

        return round(SCREEN_SIZE[0] * scale), round(SCREEN_SIZE[1] * scale)

    def apply_display(self):
        '''
        Opens the window, or fullscreen at the screen's own resolution, and
        sizes the game to it.

        The world is drawn on self.screen, always SCREEN_HEIGHT tall, and
        enlarged to the display: its pixel art stays pixel art. On a screen
        wider than 4:3 it is wider too, so fullscreen has no bars and shows
        more of the level to the sides, never less. The interface is drawn
        on self.canvas at the display's real resolution, so text is sharp.
        '''
        if self.settings["fullscreen"]:
            self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.display = pygame.display.set_mode(self.window_size())
            pygame.Window.from_display_module().position = pygame.WINDOWPOS_CENTERED

        width, height = self.display.get_size()
        world_size = (round(SCREEN_SIZE[1] * width / height), SCREEN_SIZE[1])

        set_scale(height / SCREEN_SIZE[1])

        self.screen = pygame.Surface(world_size)
        self.canvas = Canvas(self.display)
        self.camera = Camera(world_size)
        self.menu.resize(world_size)

        # A paused level is drawn behind the menu, so the new camera must
        # already be on Merry.
        if self.paused:
            self.camera.update(self.player.rect, self.level.size)

    def change_setting(self, key, value):
        '''
        Changes a setting and writes it.
        '''
        self.settings[key] = value

        # A failed write must not stop the game: the setting only lasts
        # until it closes.
        try:
            write_settings(self.settings)
        except OSError as error:
            print(f"Could not save the settings: {error}")

    def change_fullscreen(self, step, wrap):
        '''
        Switches between fullscreen and a window.
        '''
        self.change_setting("fullscreen", not self.settings["fullscreen"])
        self.apply_display()

        # The Window size option comes and goes with it.
        self.open_settings(selected=0)

    @staticmethod
    def window_scales():
        '''
        The window sizes that fit the player's screen, with some room for
        the taskbar and the window's frame. The smallest is always there.
        '''
        width, height = pygame.display.get_desktop_sizes()[0]

        return [
            scale
            for scale in WINDOW_SCALES
            if scale == WINDOW_SCALES[0]
            or (SCREEN_SIZE[0] * scale <= width * 0.9 and SCREEN_SIZE[1] * scale <= height * 0.9)
        ]

    def change_window_scale(self, step, wrap):
        '''
        Picks the next or previous window size.
        '''
        scales = self.window_scales()
        current = self.settings["window_scale"]
        index = scales.index(current) if current in scales else 0
        index += step

        if wrap:
            index %= len(scales)

        index = min(len(scales) - 1, max(0, index))
        scale = scales[index]

        self.change_setting("window_scale", scale)
        self.apply_display()

    def change_language(self, step, wrap):
        '''
        Picks the next or previous language.
        '''
        codes = list(LANGUAGES)
        index = codes.index(self.settings["language"]) + step

        if wrap:
            index %= len(codes)

        index = min(len(codes) - 1, max(0, index))

        self.change_setting("language", codes[index])
        set_language(codes[index])

        # Rebuilt, so Back and the title change too, on Language.
        self.open_settings(selected=len(self.menu.options) - 2)

    def change_volume(self, step, wrap):
        '''
        Turns the volume up or down by a step.
        '''
        volume = round(self.settings["volume"] + step * VOLUME_STEP, 2)

        # Picked past 100%, it starts again at 0.
        if wrap and volume > 1 + 1e-9:
            volume = 0.0

        volume = valid_volume(volume)

        self.change_setting("volume", volume)
        self.audio.volume = volume

        # Lets the player hear the new volume.
        self.audio.play("shot")

    @staticmethod
    def menu_title(today):
        '''
        The menu's title on that day.
        '''
        if (today.month, today.day) == (12, 25):
            return CHRISTMAS_TITLE

        return SCREEN_TITLE

    def quit(self):
        '''
        Closes the game.
        '''
        self.running = False

    @staticmethod
    def saved_progress():
        '''
        The level and ammunition saved, or None.
        '''
        saved = load_save()

        # A save pointing past the last level (levels were removed) is
        # treated as no save.
        if saved is None or saved[0] >= Map.level_count():
            return None

        return saved

    def continue_game(self):
        '''
        Goes on from the saved level, or starts a new game without one.
        '''
        saved = self.saved_progress()

        if saved is None:
            self.new_game()
            return

        # Ammo Merry has at the start of the current level, as
        # (magazine, reserve). Dying restarts the level with it.
        self.current_level, self.level_start_ammo, self.lines_said = saved

        self.restart()

    def new_game(self):
        '''
        Starts from the first level.
        '''
        self.current_level = START_LEVEL

        # None means a new magnum's default ammo.
        self.level_start_ammo = None

        # A new playthrough: Merry's lines can be said again.
        self.lines_said = set()

        self.restart()

        weapon = self.player.weapon
        self.level_start_ammo = (weapon.ammo, weapon.reserve_ammo)

        self.save_progress()

    @property
    def on_last_level(self):
        '''
        Whether the level being played is the last.
        '''
        return self.current_level + 1 >= Map.level_count()

    def end_level(self):
        '''
        Shows the end of the level.
        '''
        weapon = self.player.weapon

        # Ammo for the next level. The save only changes when that level
        # starts, so leaving to the menu from here continues this level.
        self.exit_ammo = (weapon.ammo, weapon.reserve_ammo)

        if self.on_last_level:
            # No level after this one yet. Next launch starts a new game.
            self.clear_progress()
            self.record_observer_unlock()

            self.level_end = LevelEndScreen(tr("TO BE CONTINUED"), self.kills, tr("R: play again    Esc: menu"))
            return

        self.level_end = LevelEndScreen(
            tr("LEVEL COMPLETE"), self.kills, tr("Enter: continue    Esc: menu"), countdown=LEVEL_END_COUNTDOWN
        )

    def next_level(self):
        '''
        Starts the next level.
        '''
        self.level_start_ammo = self.exit_ammo
        self.current_level += 1

        self.restart()
        self.save_progress()

    def save_progress(self):
        '''
        Saves at the start of each level, and when Merry says a line. A failed
        write must not stop the game: the player only loses the save.
        '''
        try:
            write_save(self.current_level, self.level_start_ammo, self.lines_said)
        except OSError as error:
            print(f"Could not save the game: {error}")

    def record_observer_unlock(self):
        '''
        Finishing the game unlocks the Observer for every later run.
        '''
        self.observer_unlocked = True

        try:
            unlock_observer()
        except OSError as error:
            print(f"Could not save the unlock: {error}")

    def clear_progress(self):
        '''
        Deletes the save.
        '''
        try:
            delete_save()
        except OSError as error:
            print(f"Could not delete the save: {error}")

    def create_level_entities(self):
        '''
        Places the level's enemies and ammunition.
        '''
        for enemy_type, position in self.level.enemies:
            self.enemies.append(enemy_type(position))

        for ammo_type, position in self.level.ammo:
            self.ammo_pickups.append(ammo_type(position))

    def create_blood(self, position):
        '''
        Leaves blood on the floor there.
        '''
        self.blood.append(BloodPool(position))

    def handle_events(self):
        '''
        Takes what the player and the system did since the last frame.
        '''
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.in_menu:
                # The menu is laid out in units, like everything drawn on
                # the canvas.
                if hasattr(event, "pos"):
                    event = pygame.event.Event(event.type, {**event.dict, "pos": to_units(event.pos)})

                action = self.menu.handle_event(event)

                if action:
                    action()

                continue

            # Esc pauses a level being played. On the end screens it goes
            # to the main menu: there is nothing left to pause.
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.level_end or self.game_over:
                    self.open_menu()
                else:
                    self.pause()

                continue

            if self.level_end:
                if event.type == pygame.KEYDOWN:
                    if self.on_last_level:
                        if event.key == pygame.K_r:
                            self.new_game()
                    elif event.key in CONTINUE_KEYS:
                        self.next_level()

                continue

            if self.game_over:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.restart()

                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                weapon = self.player.weapon
                projectile = weapon.shoot()

                if projectile:
                    self.projectiles.append(projectile)
                    self.audio.play("shot")
                elif weapon.ammo <= 0 and not weapon.reloading:
                    self.audio.play("empty")

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                weapon = self.player.weapon
                was_reloading = weapon.reloading

                weapon.reload()

                if weapon.reloading and not was_reloading:
                    self.audio.play("reload")

    def update_ammo_pickups(self):
        '''
        Gives the player the ammunition it walks over.
        '''
        for pickup in self.ammo_pickups[:]:
            if self.player.rect.colliderect(pickup.rect):
                self.player.weapon.add_ammo(pickup.AMMO_AMOUNT)

                self.ammo_pickups.remove(pickup)
                self.audio.play("pickup")

    def update_enemies(self, dt):
        '''
        Wakes, moves and attacks with the enemies for dt seconds.
        '''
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
        '''
        Lets the swords left behind fall and hurt for dt seconds.
        '''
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
                        self.audio.play("block")
                        return True

                if enemy.rect.colliderect(test_rect):
                    enemy.awake = True
                    enemy.take_damage(projectile.damage)

                    # The kill sound comes when it is removed.
                    if not enemy.dead:
                        self.audio.play("hit")

                    return True

        return False

    def say(self, line_id):
        '''
        Merry says a trigger's lines, until they have once been shown in
        full in a playthrough.
        '''
        if line_id in self.lines_said or self.dialogue.pending(line_id):
            return

        # Translated as she says them: the typing follows the text shown.
        self.dialogue.say([(speaker, tr(text), seconds) for speaker, text, seconds in LINES[line_id]], line_id)

    def record_lines_shown(self):
        '''
        A trigger's lines count as said only once the box has shown them
        in full: cut off by dying or leaving, they come again next time.
        '''
        shown = self.dialogue.take_shown()

        if not shown:
            return

        self.lines_said.update(shown)

        # The level and its starting ammo stay the same; only the lines
        # are added, so they are not said again after dying or on
        # Continue.
        self.save_progress()

    def shot_through_observer(self, projectile):
        '''
        Whether the shot went through the Observer since its last update.
        '''
        if not self.observer:
            return False

        body = self.observer.body_rect

        return any(body.colliderect(rect) for rect in projectile.swept_rects())

    def update_projectiles(self, dt):
        '''
        Moves the shots for dt seconds and removes those that hit or left the
        level.
        '''
        for projectile in self.projectiles[:]:
            projectile.update(dt)

            # The bullet goes on through it; it only makes Merry speak.
            if self.shot_through_observer(projectile):
                self.say("observer_shot")

            if self.projectile_hit(projectile) or not self.level.bounds.collidepoint(projectile.position):
                self.projectiles.remove(projectile)

    def remove_dead_enemies(self):
        '''
        Removes the dead enemies, keeping what they left behind.
        '''
        for enemy in self.enemies[:]:
            if not enemy.dead:
                continue

            self.dropped_swords.extend(enemy.pop_released_objects())

            self.enemies.remove(enemy)
            self.kills += 1
            self.audio.play("kill")

            self.player.register_kill(enemy.ADRENALINE_REWARD)

    def update_blood(self, dt):
        '''
        Advances the blood's animations by dt seconds.
        '''
        for blood in self.blood:
            blood.update(dt)

    def update(self, dt):
        '''
        Advances everything in the level by dt seconds.
        '''
        self.update_music(dt)

        if self.in_menu:
            return

        if self.level_end:
            self.level_end.update(dt)

            if self.level_end.time_is_up:
                self.next_level()

            return

        if self.game_over:
            self.update_blood(dt)

            # It stays where it is, still floating, after Merry dies.
            if self.observer:
                self.observer.update(self.player, dt)

            return

        # To hear what changed this frame: a hit on Merry and the end of
        # a reload.
        last_damage = self.player.last_damage
        was_reloading = self.player.weapon.reloading

        keys = pygame.key.get_pressed()

        # The player moves first; the camera follows in the same frame,
        # and only then is the aim computed with the updated camera.
        self.player.update(keys, self.level, dt)
        self.camera.update(self.player.rect, self.level.size)
        self.player.aim(self.camera, dt)

        if self.observer:
            self.observer.update(self.player, dt)

        if self.level.reached_exit(self.player.rect):
            self.end_level()
            return

        self.update_ammo_pickups()
        self.update_enemies(dt)
        self.update_dropped_swords(dt)
        self.update_projectiles(dt)
        self.dialogue.update(dt)
        self.record_lines_shown()
        self.remove_dead_enemies()
        self.update_blood(dt)

        self.player.update_adrenaline()

        if was_reloading and not self.player.weapon.reloading:
            self.audio.play("reload_done")

        if self.player.dead:
            self.create_blood(self.player.rect.midbottom)
            self.audio.play("death")

            self.game_over = True
        elif self.player.last_damage != last_damage:
            # Only impacts: a beam's steady damage would play every frame.
            self.audio.play("hurt")

    def _draw_message(self, title, subtitle):
        # The level end screen's layout, with the title and the keys.
        color = LevelEndScreen.TEXT_COLOR
        dim(self.canvas)

        draw_centered_block(
            self.canvas,
            [
                (self.game_over_font.render(title, True, color), LevelEndScreen.KEYS_GAP),
                (self.game_over_small_font.render(subtitle, True, color), 0),
            ],
        )

    def draw(self):
        '''
        Draws the menu or the level.
        '''
        if self.in_menu and not self.paused:
            self.menu.draw(self.canvas)
            pygame.display.flip()
            return

        self.screen.fill(SKY_COLOR)

        self.level.draw(self.screen, self.camera)

        drawables = (
            self.blood
            + self.ammo_pickups
            + [self.player]
            + self.enemies
            + self.dropped_swords
            # It floats, so it is drawn above everything on the ground.
            + ([self.observer] if self.observer else [])
            + self.projectiles
        )

        for drawable in drawables:
            drawable.draw(self.screen, self.camera)

        # The world, enlarged to the display; the interface goes on top,
        # at the display's own resolution.
        pygame.transform.scale(self.screen, self.display.get_size(), self.display)

        self.hud.draw(self.canvas, self.player)
        self.dialogue.draw(self.canvas)

        # The paused level stays behind the pause menu, as it was.
        if self.in_menu:
            self.menu.draw(self.canvas)
        elif self.level_end:
            self.level_end.draw(self.canvas)
        elif self.game_over:
            self._draw_message(tr("LOVE WINS"), tr("R: try again    Esc: menu"))

        pygame.display.flip()

    def run(self):
        '''
        Plays until the player quits.
        '''
        while self.running:
            elapsed = self.clock.tick(FPS) / 1000

            self.handle_events()
            self.advance(elapsed)
            self.draw()

    def advance(self, elapsed):
        '''
        Advances the game by the time that passed, in whole steps; what is
        left of a step waits for the next frame.
        '''
        self.pending += min(elapsed, MAX_FRAME)

        while self.pending >= STEP:
            self.update(STEP)
            self.pending -= STEP
