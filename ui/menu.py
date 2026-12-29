import pygame

from ui.canvas import Font


class Menu:
    '''
    The menu's pages: black background, with the title and the options
    on the left (the main menu, leaving room for Merry's image on the
    right) or centered (the settings).

    The selected option is white, like the title; the others are dimmed.
    Arrow keys or W/S move the selection, Enter or Space picks it. The
    mouse selects by hovering and picks by clicking.

    A setting is an option with a value, shown as "Volume:  < 80% >": the
    left and right arrows (or A/D) change it, and picking it moves it one
    step forward. Esc goes back, on pages that have somewhere to go back
    to.
    '''
    BACKGROUND_COLOR = (0, 0, 0)
    TEXT_COLOR = (255, 255, 255)

    # Over a paused level the background lets the level show through, as
    # on the level end screen.
    OVERLAY_ALPHA = 180

    # Opacity of unselected options (0 to 255).
    DIM_ALPHA = 110

    # Same size as the death screen title, so the screens match.
    TITLE_SIZE = 72
    OPTION_SIZE = 40

    # Distance from the left edge, on left-aligned pages.
    MARGIN = 80

    # Space between the title and the first option.
    TITLE_GAP = 56

    # Distance between the tops of two options, relative to the font's
    # line height.
    OPTION_LINE_SPACING = 1.8

    UP_KEYS = (pygame.K_UP, pygame.K_w)
    DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
    CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
    LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)
    RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)


    def __init__(self, title, screen_size):
        self.title = title
        self.screen_width, self.screen_height = screen_size

        self.title_font = Font(self.TITLE_SIZE)
        self.option_font = Font(self.OPTION_SIZE)

        self.options = []
        self.selected = 0
        self.back = None
        self.centered = False

        # Drawn over the paused level instead of a black screen.
        self.overlay = False


    def resize(self, screen_size):
        '''The screen's size in units, when the display changes.'''
        self.screen_width, self.screen_height = screen_size


    @property
    def option_step(self):
        return round(
            self.option_font.get_linesize() * self.OPTION_LINE_SPACING
        )


    def set_options(self, options, back=None, selected=0, centered=False):
        '''
        options: list of (label, action) or (label, action, change).

        The label is text, or a function that gives it, for a value that
        changes. The action is what `handle_event` returns when the option
        is picked. change(step, wrap), with step -1 or 1, changes a
        setting and makes it one; its action may be None. wrap is True
        when the option was picked: past the last value, it starts over.
        The arrows stop at the ends instead.

        back is what `handle_event` returns on Esc, if anything. centered
        puts the title and the options in the middle of the screen;
        otherwise they are on the left.
        '''
        self.options = options
        self.selected = selected
        self.back = back
        self.centered = centered


    def _left(self, width):
        # Where a line of text of this width starts.
        if self.centered:
            return (self.screen_width - width) // 2

        return self.MARGIN


    def _label(self, index):
        label = self.options[index][0]

        return label() if callable(label) else label


    def _change(self, index):
        option = self.options[index]

        return option[2] if len(option) > 2 else None


    def _pick(self, index):
        change = self._change(index)
        action = self.options[index][1]

        if action is None and change is not None:
            change(1, wrap=True)

        return action


    def _title_top(self):
        # The title and the options form one block, centered vertically.
        block_height = (
            self.title_font.get_height()
            + self.TITLE_GAP
            + self.option_step * (len(self.options) - 1)
            + self.option_font.get_height()
        )

        return (self.screen_height - block_height) // 2


    def _option_rect(self, index):
        # One row per option, as tall as the step between options, so the
        # mouse never falls in a gap between two of them.
        top = (
            self._title_top()
            + self.title_font.get_height()
            + self.TITLE_GAP
            + index * self.option_step
        )

        text_height = self.option_font.get_height()
        width = self.option_font.size(self._label(index))[0]

        return pygame.Rect(
            self._left(width),
            top - (self.option_step - text_height) // 2,
            width,
            self.option_step
        )


    def _option_at(self, position):
        for index in range(len(self.options)):
            if self._option_rect(index).collidepoint(position):
                return index

        return None


    def handle_event(self, event):
        '''Returns the picked option's action, or None.'''
        if event.type == pygame.KEYDOWN:
            if event.key in self.UP_KEYS:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in self.DOWN_KEYS:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in self.CONFIRM_KEYS:
                return self._pick(self.selected)
            elif event.key in self.LEFT_KEYS + self.RIGHT_KEYS:
                change = self._change(self.selected)

                if change is not None:
                    change(
                        -1 if event.key in self.LEFT_KEYS else 1,
                        wrap=False
                    )
            elif event.key == pygame.K_ESCAPE:
                return self.back

        if event.type == pygame.MOUSEMOTION:
            index = self._option_at(event.pos)

            if index is not None:
                self.selected = index

        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == pygame.BUTTON_LEFT
        ):
            index = self._option_at(event.pos)

            if index is not None:
                return self._pick(index)

        return None


    def draw(self, screen):
        if self.overlay:
            screen.fill(self.BACKGROUND_COLOR, alpha=self.OVERLAY_ALPHA)
        else:
            screen.fill(self.BACKGROUND_COLOR)

        title = self.title_font.render(self.title, True, self.TEXT_COLOR)
        screen.blit(
            title,
            (self._left(title.get_width()), self._title_top())
        )

        for index in range(len(self.options)):
            surface = self.option_font.render(
                self._label(index),
                True,
                self.TEXT_COLOR
            )

            if index != self.selected:
                surface.set_alpha(self.DIM_ALPHA)

            rect = self._option_rect(index)
            text_top = rect.centery - surface.get_height() // 2

            screen.blit(surface, (rect.left, text_top))
