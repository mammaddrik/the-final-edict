from typing import Final

from the_final_edict.config import colors


# Board dimensions
BOARD_SIZE: Final = 8
BOARD_MAX_SIZE: Final = 960
BOARD_MARGIN: Final = 48

# Pixel art
PIXEL_SIZE: Final = 4

# Chessboard terrain
LIGHT_SQUARE: Final = colors.DUSTY_TAN
DARK_SQUARE: Final = colors.BURNT_UMBER

# Soil texture
SOIL_VARIATION: Final = 10
SOIL_DENSITY: Final = 0.12

# Gravel
GRAVEL_DENSITY: Final = 0.025

GRAVEL_COLORS: Final = (
    colors.BURNT_ASH,
    colors.DUSTY_TAN,
    colors.OLD_PARCHMENT,
)

# Ash particles
ASH_DENSITY: Final = 0.008

ASH_COLORS: Final = (
    colors.GRAVE_MIST,
    colors.ASHEN_SLATE,
)

# Natural cracks
CRACK_COUNT: Final = 18
CRACK_COLOR: Final = colors.DARK_SLATE
CRACK_WIDTH: Final = 1

# Deterministic terrain generation
TERRAIN_SEED: Final = 7319