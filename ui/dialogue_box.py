import pygame


class DialogueBox:
    '''
    Lines, one at a time, in a box along the bottom of the screen, with the
    name of who speaks above the text.

    The box always has room for at least two lines of text and grows when
    a line wraps into more. It never pauses the game: each line stays for
    its time and then the next one comes, while the level goes on.
    '''
    TEXT_COLOR = (255, 255, 255)
    BOX_COLOR = (0, 0, 0)
    BOX_ALPHA = 200

    # Opacity of the speaker's name (0 to 255), so the line reads first.
    NAME_ALPHA = 160

    NAME_SIZE = 26
    TEXT_SIZE = 32

    MIN_TEXT_LINES = 2

    MARGIN = 20
    PADDING = 16
    NAME_GAP = 6


    def __init__(self):
        self.name_font = pygame.font.Font(None, self.NAME_SIZE)
        self.text_font = pygame.font.Font(None, self.TEXT_SIZE)

        # Lines still to show, as (speaker, text, seconds); the first is
        # on screen.
        self.queue = []
        self.time_left = 0


    @property
    def active(self):
        return bool(self.queue)


    def say(self, lines):
        was_idle = not self.queue

        self.queue.extend(lines)

        if was_idle:
            self.time_left = self.queue[0][2]


    def clear(self):
        self.queue.clear()


    def update(self, dt):
        if not self.queue:
            return

        self.time_left -= dt

        if self.time_left <= 0:
            self.queue.pop(0)

            if self.queue:
                self.time_left = self.queue[0][2]


    def _wrap(self, text, width):
        # Breaks the text into lines that fit, at spaces.
        lines = []
        current = ""

        for word in text.split():
            candidate = f"{current} {word}" if current else word

            if current and self.text_font.size(candidate)[0] > width:
                lines.append(current)
                current = word
            else:
                current = candidate

        lines.append(current)

        return lines


    def draw(self, screen):
        if not self.queue:
            return

        speaker, text, _ = self.queue[0]

        box_width = screen.get_width() - 2 * self.MARGIN
        text_lines = self._wrap(text, box_width - 2 * self.PADDING)

        line_height = self.text_font.get_linesize()
        text_height = line_height * max(len(text_lines), self.MIN_TEXT_LINES)

        box = pygame.Rect(
            self.MARGIN,
            0,
            box_width,
            self.PADDING
            + self.name_font.get_height()
            + self.NAME_GAP
            + text_height
            + self.PADDING
        )
        box.bottom = screen.get_height() - self.MARGIN

        background = pygame.Surface(box.size)
        background.set_alpha(self.BOX_ALPHA)
        background.fill(self.BOX_COLOR)
        screen.blit(background, box)

        x = box.left + self.PADDING
        y = box.top + self.PADDING

        name = self.name_font.render(speaker, True, self.TEXT_COLOR)
        name.set_alpha(self.NAME_ALPHA)
        screen.blit(name, (x, y))
        y += name.get_height() + self.NAME_GAP

        for line in text_lines:
            screen.blit(
                self.text_font.render(line, True, self.TEXT_COLOR),
                (x, y)
            )
            y += line_height
