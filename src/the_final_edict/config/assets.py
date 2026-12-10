
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

ASSETS_DIR = PROJECT_ROOT / "assets"

FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"
SPLASH_IMAGES_DIR = IMAGES_DIR / "splash"
LICENSE_FILE = PROJECT_ROOT / "LICENSE"

# Fonts
PIXELWARDEN_FONT = FONTS_DIR / "pixelwarden.medium.ttf"
INTRO_TITLE_FONT = PIXELWARDEN_FONT

# Images
MAIN_BACKGROUND = IMAGES_DIR / "Moonlit Battlefield Valley.png"

GITHUB_LOGO = SPLASH_IMAGES_DIR / "GitHub-Logo.png"
PYGAME_LOGO = SPLASH_IMAGES_DIR / "Pygame_logo.png"

# Music
MUSIC_DIR = ASSETS_DIR / "music"

MAIN_THEME = MUSIC_DIR / "main_theme.mp3"
MENU_SELECTION = MUSIC_DIR / "menu_selection.mp3"
