'''
What the screens drawn over a level share: the level dimmed behind them,
and their text as one block centered on the screen. The death screen,
the level end screen and the pause menu use it, so they look alike.
'''

OVERLAY_COLOR = (0, 0, 0)
OVERLAY_ALPHA = 180


def dim(screen):
    '''Darkens what is already drawn, leaving it visible behind.'''
    screen.fill(OVERLAY_COLOR, alpha=OVERLAY_ALPHA)


def draw_centered_block(screen, lines):
    '''
    Draws rendered lines as one block centered on the screen, each line
    centered across it. lines is a list of (text, gap after it) pairs,
    the gap in the screen's units.
    '''
    height = sum(text.get_height() + gap for text, gap in lines)
    height -= lines[-1][1]

    y = (screen.get_height() - height) // 2

    for text, gap in lines:
        x = (screen.get_width() - text.get_width()) // 2
        screen.blit(text, (x, y))
        y += text.get_height() + gap
