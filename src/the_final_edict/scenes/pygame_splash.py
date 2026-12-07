
from pathlib import Path

import pygame

from the_final_edict.config import colors

PROJECT_ROOT = Path(__file__).resolve().parents[3]

LOGO_PATH = PROJECT_ROOT / "assets" / "images" / "splash" / "pygame_logo.png"


class PygameSplash:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen

        original_logo = pygame.image.load(LOGO_PATH).convert_alpha()

        max_width = int(screen.get_width() * 0.6)
        scale_ratio = max_width / original_logo.get_width()

        new_size = (
            max_width,
            int(original_logo.get_height() * scale_ratio),
        )

        self.logo = pygame.transform.smoothscale(original_logo, new_size)
        self.logo_rect = self.logo.get_rect(center=screen.get_rect().center)

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, delta_time: float) -> None:
        pass

    def render(self) -> None:
        self.screen.fill(colors.BACKGROUND_COLOR)
        self.screen.blit(self.logo, self.logo_rect)
