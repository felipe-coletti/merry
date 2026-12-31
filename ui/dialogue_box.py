import pygame

from ui.canvas import Font


class DialogueBox:
    '''
    Lines, one at a time, in a box along the bottom of the screen, with the
    name of who speaks above the text.

    The text is typed in, a letter at a time, with short pauses after
    punctuation, so "..." comes one dot at a time. A line's time on screen
    only starts once it is fully typed, so typing never cuts into reading.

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

    # Typing speed, in letters per second.
    LETTERS_PER_SECOND = 40

    # Extra seconds after a letter, to read like a voice pausing.
    PAUSES = {".": 0.3, "!": 0.3, "?": 0.3, ",": 0.15}

    def __init__(self):
        self.name_font = Font(self.NAME_SIZE)
        self.text_font = Font(self.TEXT_SIZE)

        # Lines still to show, as (speaker, text, seconds); the first is
        # on screen. ids holds, for each, the id of the lines it belongs
        # to, if any.
        self.queue = []
        self.ids = []

        # Ids whose lines were all fully shown, not yet taken by the game.
        self.shown = []
        self.reported = False

        # Seconds since the line on screen started, and when each of its
        # letters appears.
        self.elapsed = 0
        self.letter_times = []

    @property
    def active(self):
        '''
        Whether a line is being shown.
        '''
        return bool(self.queue)

    def say(self, lines, line_id=None):
        '''
        Queues the lines. With a line_id, it is reported by take_shown once
        the last of them has been fully typed.
        '''
        was_idle = not self.queue

        self.queue.extend(lines)
        self.ids.extend([line_id] * len(lines))

        if was_idle:
            self._start_line()

    def pending(self, line_id):
        '''Whether the lines of this id are queued or on screen.'''
        return line_id in self.ids

    def take_shown(self):
        '''The ids fully shown since the last call.'''
        shown = self.shown
        self.shown = []

        return shown

    def clear(self):
        '''
        Lines cut off this way were never fully shown, so their ids are not
        reported.
        '''
        self.queue.clear()
        self.ids.clear()

    def _start_line(self):
        self.elapsed = 0
        self.letter_times = []
        self.reported = False

        time = 0

        for letter in self.queue[0][1]:
            time += 1 / self.LETTERS_PER_SECOND
            self.letter_times.append(time)
            time += self.PAUSES.get(letter, 0)

    @property
    def typed_time(self):
        '''
        When the last letter appears; the line's own time starts then.
        '''
        return self.letter_times[-1] if self.letter_times else 0

    @property
    def visible_letters(self):
        '''
        How many letters of the line have appeared.
        '''
        return sum(1 for time in self.letter_times if time <= self.elapsed)

    def update(self, dt):
        '''
        Types the line for dt seconds and moves to the next once it is read.
        '''
        if not self.queue:
            return

        self.elapsed += dt

        # The last line of an id, fully typed: the player has seen it all.
        if not self.reported and self.elapsed >= self.typed_time:
            self.reported = True
            line_id = self.ids[0]

            if line_id is not None and line_id not in self.ids[1:]:
                self.shown.append(line_id)

        if self.elapsed >= self.typed_time + self.queue[0][2]:
            self.queue.pop(0)
            self.ids.pop(0)

            if self.queue:
                self._start_line()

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
        '''
        Draws the box with who speaks and the line so far.
        '''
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
            self.PADDING + self.name_font.get_height() + self.NAME_GAP + text_height + self.PADDING,
        )
        box.bottom = screen.get_height() - self.MARGIN

        screen.fill(self.BOX_COLOR, box, alpha=self.BOX_ALPHA)

        x = box.left + self.PADDING
        y = box.top + self.PADDING

        name = self.name_font.render(speaker, True, self.TEXT_COLOR)
        name.set_alpha(self.NAME_ALPHA)
        screen.blit(name, (x, y))
        y += name.get_height() + self.NAME_GAP

        # The whole text is wrapped first, so a word being typed never
        # jumps to the next line.
        letters_left = self.visible_letters

        for line in text_lines:
            shown = line[:letters_left]

            if shown:
                screen.blit(self.text_font.render(shown, True, self.TEXT_COLOR), (x, y))

            # The space the wrap removed between lines was also typed.
            letters_left = max(0, letters_left - len(line) - 1)
            y += line_height
