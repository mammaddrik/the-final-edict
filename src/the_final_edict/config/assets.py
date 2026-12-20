
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

ASSETS_DIR = PROJECT_ROOT / "assets"

FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"
SPLASH_IMAGES_DIR = IMAGES_DIR / "splash"

PIECES_IMAGES_DIR = IMAGES_DIR / "pieces"
BLACK_PIECES_DIR = PIECES_IMAGES_DIR / "Black"
WHITE_PIECES_DIR = PIECES_IMAGES_DIR / "White"

LICENSE_FILE = PROJECT_ROOT / "LICENSE"

# Fonts
PIXELWARDEN_FONT = FONTS_DIR / "pixelwarden.medium.ttf"
INTRO_TITLE_FONT = PIXELWARDEN_FONT

# Splash images
GITHUB_LOGO = SPLASH_IMAGES_DIR / "GitHub-Logo.png"
PYGAME_LOGO = SPLASH_IMAGES_DIR / "Pygame_logo.png"

# Chess pieces
BLACK_PAWN = BLACK_PIECES_DIR / "pawn.png"
BLACK_ROOK = BLACK_PIECES_DIR / "rook.png"

WHITE_PAWN = WHITE_PIECES_DIR / "pawn.png"
WHITE_ROOK = WHITE_PIECES_DIR / "rook.png"

# Music
MUSIC_DIR = ASSETS_DIR / "music"

MAIN_THEME = MUSIC_DIR / "main_theme.mp3"
MENU_SELECTION = MUSIC_DIR / "menu_selection.mp3"
