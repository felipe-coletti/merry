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


# Real pixels per unit. Set by set_scale whenever the display changes.
_scale = 1.0

# Fonts at their real size, by (size in units, scale).
_fonts = {}


def set_scale(scale):
    global _scale

    _scale = scale


def to_units(position):
    '''A position on the display, such as the mouse's, in units.'''
    return position[0] / _scale, position[1] / _scale


def _real_font(size):
    key = (size, _scale)

    if key not in _fonts:
        _fonts[key] = pygame.font.Font(None, max(1, round(size * _scale)))

    return _fonts[key]


class Text:
    '''A rendered line, sized in units, holding it at its real size.'''

    def __init__(self, surface):
        self.surface = surface


    def get_width(self):
        return self.surface.get_width() / _scale


    def get_height(self):
        return self.surface.get_height() / _scale


    def set_alpha(self, alpha):
        self.surface.set_alpha(alpha)


class Font:
    '''
    A font of a size in units, measured in units, rendered at the real
    size. Stands in for pygame.font.Font in the interface.
    '''

    def __init__(self, size):
        self.size_in_units = size


    def render(self, text, antialias, color):
        return Text(_real_font(self.size_in_units).render(
            text,
            antialias,
            color
        ))


    def size(self, text):
        width, height = _real_font(self.size_in_units).size(text)

        return width / _scale, height / _scale


    def get_height(self):
        return _real_font(self.size_in_units).get_height() / _scale


    def get_linesize(self):
        return _real_font(self.size_in_units).get_linesize() / _scale


class Canvas:
    '''The display, addressed in units.'''

    def __init__(self, surface):
        self.surface = surface


    def get_width(self):
        return self.surface.get_width() / _scale


    def get_height(self):
        return self.surface.get_height() / _scale


    def get_size(self):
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
            max(1, self._real(height)) if height > 0 else 0
        )


    def blit(self, text, position):
        x, y = position[:2]

        self.surface.blit(text.surface, (self._real(x), self._real(y)))


    def fill(self, color, rect=None, alpha=None):
        '''
        Fills the whole screen, or a rect in units; with alpha (0 to 255),
        over what is already there.
        '''
        real = self._real_rect(rect) if rect is not None else (
            self.surface.get_rect()
        )

        if alpha is None:
            self.surface.fill(color, real)
            return

        layer = pygame.Surface(real.size)
        layer.set_alpha(alpha)
        layer.fill(color)
        self.surface.blit(layer, real)
