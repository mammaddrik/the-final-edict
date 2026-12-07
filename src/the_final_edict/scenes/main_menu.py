
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.scenes.base_scene import BaseScene


class MainMenu(BaseScene):
    def __init__(
        self,
        screen: pygame.Surface,
        background: pygame.Surface,
    ) -> None:
        super().__init__(screen)

        self.background = background

        self.font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            72,
        )

        self.title = self.font.render(
            "Main Menu",
            True,
            colors.WHITE,
        )

        self.title_rect = self.title.get_rect(
            center=screen.get_rect().center
        )

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, delta_time: float) -> None:
        if self.alpha < 255:
            self.elapsed += delta_time

            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.alpha = round(progress * 255)

    def render(self) -> None:
        self.screen.blit(self.background, (0, 0))

        self.title.set_alpha(self.alpha)
        self.screen.blit(self.title, self.title_rect)
