SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
SCREEN_TITLE = 'Merry'

# Menu title on December 25, by the player's computer clock. The window
# title stays SCREEN_TITLE.
CHRISTMAS_TITLE = 'Merry Christmas'

SKY_COLOR = (163, 212, 255)
OBSTACLE_COLOR = (240, 240, 240)
EXIT_COLOR = (255, 200, 60)
TEXT_COLOR = (0, 0, 0)

FPS = 60

# Index in `Map.LEVELS` of the level the game starts on.
START_LEVEL = 1

# Seconds the level end screen waits before starting the next level.
LEVEL_END_COUNTDOWN = 5

# Seconds the game advances at a time, however long a frame takes.
STEP = 1 / 60

# Most seconds of one frame that are caught up with, so a stall (e.g. the
# window being dragged) is not followed by a rush of steps.
MAX_FRAME = 0.05
