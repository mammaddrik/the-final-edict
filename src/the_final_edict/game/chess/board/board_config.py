
from typing import Final

from the_final_edict.config import colors


# ==================================================
# BOARD DIMENSIONS
# ==================================================

BOARD_SIZE: Final[int] = 8
BOARD_MAX_SIZE: Final[int] = 960
BOARD_MARGIN: Final[int] = 48


# ==================================================
# PIXEL ART
# ==================================================

PIXEL_SIZE: Final[int] = 4


# ==================================================
# CHESSBOARD TERRAIN
# ==================================================

LIGHT_SQUARE: Final = colors.DUSTY_TAN
DARK_SQUARE: Final = colors.BURNT_UMBER


# ==================================================
# SOIL TEXTURE
# ==================================================

SOIL_VARIATION: Final[int] = 10
SOIL_DENSITY: Final[float] = 0.12


# ==================================================
# GRAVEL
# ==================================================

GRAVEL_DENSITY: Final[float] = 0.025

GRAVEL_COLORS: Final = (
    colors.BURNT_ASH,
    colors.DUSTY_TAN,
    colors.OLD_PARCHMENT,
)


# ==================================================
# ASH PARTICLES
# ==================================================

ASH_DENSITY: Final[float] = 0.008

ASH_COLORS: Final = (
    colors.GRAVE_MIST,
    colors.ASHEN_SLATE,
)


# ==================================================
# NATURAL CRACKS
# ==================================================

CRACK_COUNT: Final[int] = 18
CRACK_COLOR: Final = colors.DARK_SLATE
CRACK_WIDTH: Final[int] = 1


# ==================================================
# DETERMINISTIC TERRAIN GENERATION
# ==================================================

TERRAIN_SEED: Final[int] = 7319
