'''
Where the interface is drawn: at the screen's real resolution, so text is
sharp at any window size or in fullscreen, while the world's pixel art is
drawn small and enlarged.

The interface keeps working in the game's own units, where the screen is
always 600 tall (and 800 wide in a window; wider on a wide screen in
fullscreen). The canvas turns those units into real pixels: text is
rendered at the real size, never enlarged from a small one.
'''

import pygame

from utils.assets import asset_path


# The game's font, bundled so it looks the same on every computer.
FONT_PATH = asset_path("fonts", "DejaVuSans-Bold.ttf")

# Sizes in the code were set for pygame's own font, which is smaller at
# the same size: this gives DejaVu the same height of capitals, so every
# layout keeps its proportions.
FONT_SIZE_FACTOR = 0.69

# Real pixels per unit. Set by set_scale whenever the display changes.
_scale = 1.0

# Fonts at their real size, by (size in units, scale).
_fonts = {}


def set_scale(scale):
    '''
    Sets how many real pixels a unit takes.
    '''
    global _scale

    _scale = scale


def to_units(position):
    '''A position on the display, such as the mouse's, in units.'''
    return position[0] / _scale, position[1] / _scale


def _real_font(size):
    key = (size, _scale)

    if key not in _fonts:
        _fonts[key] = pygame.font.Font(FONT_PATH, max(1, round(size * FONT_SIZE_FACTOR * _scale)))

    return _fonts[key]


class Text:
    '''A rendered line, sized in units, holding it at its real size.'''

    def __init__(self, surface):
        self.surface = surface

    def get_width(self):
        '''
        Its width in units.
        '''
        return self.surface.get_width() / _scale

    def get_height(self):
        '''
        Its height in units.
        '''
        return self.surface.get_height() / _scale

    def set_alpha(self, alpha):
        '''
        Sets its transparency.
        '''
        self.surface.set_alpha(alpha)


class Font:
    '''
    A font of a size in units, measured in units, rendered at the real
    size. Stands in for pygame.font.Font in the interface.
    '''

    def __init__(self, size):
        self.size_in_units = size

    def render(self, text, antialias, color):
        '''
        The text drawn in this font.
        '''
        return Text(_real_font(self.size_in_units).render(text, antialias, color))

    def size(self, text):
        '''
        The size of the text in this font, in units.
        '''
        width, height = _real_font(self.size_in_units).size(text)

        return width / _scale, height / _scale

    def get_height(self):
        '''
        The font's height in units.
        '''
        return _real_font(self.size_in_units).get_height() / _scale

    def get_linesize(self):
        '''
        The space between lines, in units.
        '''
        return _real_font(self.size_in_units).get_linesize() / _scale


class Canvas:
    '''The display, addressed in units.'''

    def __init__(self, surface):
        self.surface = surface

    def get_width(self):
        '''
        Its width in units.
        '''
        return self.surface.get_width() / _scale

    def get_height(self):
        '''
        Its height in units.
        '''
        return self.surface.get_height() / _scale

    def get_size(self):
        '''
        Its width and height in units.
        '''
        return self.get_width(), self.get_height()

    def _real(self, value):
        return round(value * _scale)

    def _real_rect(self, rect):
        left, top, width, height = rect

        return pygame.Rect(
            self._real(left),
            self._real(top),
            # At least a pixel, so thin bars never vanish.
            max(1, self._real(width)) if width > 0 else 0,
            max(1, self._real(height)) if height > 0 else 0,
        )

    def blit(self, text, position):
        '''
        Draws a text at a position in units.
        '''
        x, y = position[:2]

        self.surface.blit(text.surface, (self._real(x), self._real(y)))

    def fill(self, color, rect=None, alpha=None):
        '''
        Fills the whole screen, or a rect in units; with alpha (0 to 255),
        over what is already there.
        '''
        real = self._real_rect(rect) if rect is not None else (self.surface.get_rect())

        if alpha is None:
            self.surface.fill(color, real)
            return

        layer = pygame.Surface(real.size)
        layer.set_alpha(alpha)
        layer.fill(color)
        self.surface.blit(layer, real)
