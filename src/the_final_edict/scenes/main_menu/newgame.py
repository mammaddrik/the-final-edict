
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.scenes.splash.base_scene import BaseScene


class Game(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.title_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            32,
        )

        self.title = self.title_font.render(
            "Preparing New Game...",
            True,
            colors.FADED_SILVER,
        )

        self.title_rect = self.title.get_rect(
            center=(
                screen.get_width() // 2,
                screen.get_height() // 2,
            )
        )

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, delta_time: float) -> None:
        self.elapsed += delta_time

        progress = min(
            self.elapsed / self.fade_duration,
            1.0,
        )

        self.alpha = round(progress * 255)

    def render(self) -> None:
        self.screen.fill(colors.BLACK)

        self.title.set_alpha(self.alpha)

        self.screen.blit(
            self.title,
            self.title_rect,
        )
