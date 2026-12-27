import pygame


class Menu:
    '''
    Main menu: black background, title and options on the left.

    The selected option is white, like the title; the others are dimmed.
    Arrow keys or W/S move the selection, Enter or Space picks it. The
    mouse selects by hovering and picks by clicking.
    '''
    BACKGROUND_COLOR = (0, 0, 0)
    TEXT_COLOR = (255, 255, 255)

    # Opacity of unselected options (0 to 255).
    DIM_ALPHA = 110

    # Same size as the death screen title, so the screens match.
    TITLE_SIZE = 72
    OPTION_SIZE = 40

    MARGIN = 80

    # Space between the title and the first option.
    TITLE_GAP = 56

    # Distance between the tops of two options, relative to the font's
    # line height.
    OPTION_LINE_SPACING = 1.8

    UP_KEYS = (pygame.K_UP, pygame.K_w)
    DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
    CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


    def __init__(self, title, screen_height):
        self.title = title
        self.screen_height = screen_height

        self.title_font = pygame.font.Font(None, self.TITLE_SIZE)
        self.option_font = pygame.font.Font(None, self.OPTION_SIZE)

        self.option_step = round(
            self.option_font.get_linesize() * self.OPTION_LINE_SPACING
        )

        self.options = []
        self.selected = 0


    def set_options(self, options):
        '''
        options: list of (label, action). The action is what
        `handle_event` returns when the option is picked.
        '''
        self.options = options
        self.selected = 0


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
        width = self.option_font.size(self.options[index][0])[0]

        return pygame.Rect(
            self.MARGIN,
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
                return self.options[self.selected][1]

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
                return self.options[index][1]

        return None


    def draw(self, screen):
        screen.fill(self.BACKGROUND_COLOR)

        title = self.title_font.render(self.title, True, self.TEXT_COLOR)
        screen.blit(title, (self.MARGIN, self._title_top()))

        for index, (label, _) in enumerate(self.options):
            surface = self.option_font.render(label, True, self.TEXT_COLOR)

            if index != self.selected:
                surface.set_alpha(self.DIM_ALPHA)

            rect = self._option_rect(index)
            text_top = rect.centery - surface.get_height() // 2

            screen.blit(surface, (rect.left, text_top))
