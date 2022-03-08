"""
Graphics-related constants (mostly colors) to be imported and used by anyone
who needs them.
"""

WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (252, 116, 5)
LIGHT_GRAY = (150, 150, 150)
DARK_GRAY = (60, 60, 60)

PLAYER_COLOR_NAMES = ('RED', 'GREEN', 'BLUE', 'BLACK')

PLAYER_COLORS = (
    RED,
    (11, 102, 35),  # darker green
    BLUE,
    BLACK
)

DARK_PLAYER_COLORS = (
    (120, 0, 0),
    (5, 51, 17),
    (0, 0, 120),
    (40, 40, 40)
)

# LIGHT_PLAYER_COLORS = (
#     (255, 175, 175),
#     (193, 255, 196),
#     (178, 193, 255),
#     (150, 150, 150)
# )

LIGHT_PLAYER_COLORS = (
    LIGHT_GRAY,
    LIGHT_GRAY,
    LIGHT_GRAY,
    LIGHT_GRAY
)

DICE_COLORS = {
    'WHITE': WHITE,
    'BLUE': (0, 25, 255),
    'RED': (255, 0, 25),
    'YELLOW': YELLOW,
    'GREEN': (0, 169, 51),
    'PINK': (255, 135, 217)
}

RANGE_COLORS = (
    CYAN,
    MAGENTA,
    RED,
    YELLOW
)

SCREEN_SIZE_PX = (1600, 863)