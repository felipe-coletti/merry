import pygame

from utils.i18n import tr


class LevelEndScreen:
    '''
    Shown when Merry reaches the exit, in the same style as the death
    screen: the level dimmed behind centered text, with the title, how many
    creatures she killed and the keys.

    With a countdown, a white bar along the bottom shrinks and the next
    level starts when it runs out. Nothing pauses it (pillar 3).
    '''
    TEXT_COLOR = (255, 255, 255)
    OVERLAY_COLOR = (0, 0, 0)
    OVERLAY_ALPHA = 180

    TITLE_SIZE = 72
    TEXT_SIZE = 32

    # The kill count sits close to the title, as part of the result; the
    # keys are set further apart, as instructions.
    TITLE_GAP = 16
    KEYS_GAP = 40

    BAR_HEIGHT = 8


    def __init__(self, title, kills, keys, countdown=None):
        '''
        keys: the line telling which key does what.
        countdown: seconds until the next level starts, or None for no
        countdown (the last level).
        '''
        self.title = title
        self.kills = kills
        self.keys = keys

        self.countdown = countdown
        self.time_left = countdown

        self.title_font = pygame.font.Font(None, self.TITLE_SIZE)
        self.text_font = pygame.font.Font(None, self.TEXT_SIZE)


    @property
    def kill_text(self):
        if self.kills == 1:
            return tr("You killed {count} creature", count=self.kills)

        return tr("You killed {count} creatures", count=self.kills)


    @property
    def time_is_up(self):
        return self.countdown is not None and self.time_left <= 0


    def update(self, dt):
        if self.countdown is not None:
            self.time_left = max(0, self.time_left - dt)


    def draw(self, screen):
        overlay = pygame.Surface(screen.get_size())
        overlay.set_alpha(self.OVERLAY_ALPHA)
        overlay.fill(self.OVERLAY_COLOR)

        screen.blit(overlay, (0, 0))

        title = self.title_font.render(self.title, True, self.TEXT_COLOR)
        kills = self.text_font.render(self.kill_text, True, self.TEXT_COLOR)
        keys = self.text_font.render(self.keys, True, self.TEXT_COLOR)

        # The three lines form one block, centered on the screen.
        block_height = (
            title.get_height()
            + self.TITLE_GAP
            + kills.get_height()
            + self.KEYS_GAP
            + keys.get_height()
        )

        y = (screen.get_height() - block_height) // 2

        for surface, gap in (
            (title, self.TITLE_GAP),
            (kills, self.KEYS_GAP),
            (keys, 0)
        ):
            x = (screen.get_width() - surface.get_width()) // 2
            screen.blit(surface, (x, y))
            y += surface.get_height() + gap

        if self.countdown is not None:
            width = round(screen.get_width() * self.time_left / self.countdown)

            bar = pygame.Rect(0, 0, width, self.BAR_HEIGHT)
            bar.bottom = screen.get_height()

            pygame.draw.rect(screen, self.TEXT_COLOR, bar)

