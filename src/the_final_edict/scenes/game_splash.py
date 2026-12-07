
import pygame

from the_final_edict.config import colors
from the_final_edict.scenes.base_scene import BaseScene


class GameSplash(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.title_font = pygame.font.Font(None, 80)
        self.prompt_font = pygame.font.Font(None, 36)

        self.title = self.title_font.render(
            "The Final Edict",
            True,
            colors.WHITE,
        )

        self.prompt = self.prompt_font.render(
            "PRESS ANY BUTTON",
            True,
            colors.WHITE,
        )

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        self.title_rect = self.title.get_rect(
            center=(center_x, center_y - 35)
        )

        self.prompt_rect = self.prompt.get_rect(
            center=(center_x, center_y + 45)
        )

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

        self.waiting_for_input = False
        self.fading_in = True
        self.fading_out = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if (
            self.waiting_for_input
            and event.type == pygame.KEYDOWN
        ):
            self.waiting_for_input = False
            self.fading_out = True
            self.elapsed = 0.0

    def update(self, delta_time: float) -> None:
        if self.fading_in:
            self.elapsed += delta_time

            progress = min(self.elapsed / self.fade_duration, 1.0)
            self.alpha = round(progress * 255)

            if progress >= 1.0:
                self.fading_in = False
                self.waiting_for_input = True
                self.elapsed = 0.0

        elif self.fading_out:
            self.elapsed += delta_time

            progress = min(self.elapsed / self.fade_duration, 1.0)
            self.alpha = round((1.0 - progress) * 255)

            if progress >= 1.0:
                self.finished = True

    def render(self) -> None:
        self.screen.fill(colors.BACKGROUND_COLOR)

        self.title.set_alpha(self.alpha)
        self.prompt.set_alpha(self.alpha)

        self.screen.blit(self.title, self.title_rect)
        self.screen.blit(self.prompt, self.prompt_rect)
