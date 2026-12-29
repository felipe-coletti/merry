import math

from ui.canvas import Font
from utils.i18n import tr


class HUD:
    MARGIN = 20

    BAR_WIDTH = 200
    BAR_HEIGHT = 20

    TEXT_COLOR = (255, 255, 255)
    OUTLINE_COLOR = (0, 0, 0)
    OUTLINE_WIDTH = 2


    def __init__(self):
        self.font = Font(28)
        self.small_font = Font(22)


    def draw(self, screen, player):
        self._draw_health(screen, player)
        self._draw_adrenaline(screen, player)
        self._draw_ammo(screen, player)


    def _draw_text(self, screen, text, position, font):
        outline = font.render(text, True, self.OUTLINE_COLOR)

        width = self.OUTLINE_WIDTH

        for x in range(-width, width + 1):
            for y in range(-width, width + 1):
                if x or y:
                    screen.blit(outline, (position[0] + x, position[1] + y))

        screen.blit(font.render(text, True, self.TEXT_COLOR), position)


    def _draw_right_aligned_text(self, screen, text, y, font):
        x = screen.get_width() - font.size(text)[0] - self.MARGIN

        self._draw_text(screen, text, (x, y), font)


    def _draw_health(self, screen, player):
        position = (self.MARGIN, self.MARGIN)

        self._draw_bar(
            screen,
            position,
            player.health,
            player.max_health,
            (120, 30, 30),
            (220, 60, 60)
        )

        # Round up: the player only sees 0 when they are actually dead.
        self._draw_text(
            screen,
            tr("HP: {hp}", hp=math.ceil(player.health)),
            (position[0] + 8, position[1] - 2),
            self.font
        )


    def _draw_adrenaline(self, screen, player):
        position = (self.MARGIN, self.MARGIN + 35)

        self._draw_bar(
            screen,
            position,
            player.adrenaline,
            player.max_adrenaline,
            (80, 50, 20),
            (255, 180, 50)
        )

        self._draw_text(
            screen,
            tr("Adrenaline: {value}", value=int(player.adrenaline)),
            (position[0] + 8, position[1] - 2),
            self.font
        )

        # The streak, beside the bar, from the second kill in a row.
        streak = player.current_streak

        if streak >= 2:
            self._draw_text(
                screen,
                f"x{streak}",
                (position[0] + self.BAR_WIDTH + 10, position[1] - 2),
                self.font
            )


    def _draw_ammo(self, screen, player):
        weapon = player.weapon

        y = self.MARGIN

        self._draw_right_aligned_text(
            screen,
            f"{weapon.ammo} / {weapon.capacity}",
            y,
            self.font
        )

        y += 30

        self._draw_right_aligned_text(
            screen,
            tr("Reserve: {count}", count=weapon.reserve_ammo),
            y,
            self.small_font
        )

        if weapon.reloading:
            self._draw_right_aligned_text(
                screen,
                tr("Reloading..."),
                y + 25,
                self.small_font
            )


    def _draw_bar(
        self,
        screen,
        position,
        value,
        maximum,
        background_color,
        fill_color
    ):
        x, y = position

        screen.fill(background_color, (x, y, self.BAR_WIDTH, self.BAR_HEIGHT))

        if maximum <= 0:
            return

        ratio = max(0, min(value / maximum, 1))

        screen.fill(
            fill_color,
            (x, y, self.BAR_WIDTH * ratio, self.BAR_HEIGHT)
        )
