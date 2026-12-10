
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.scenes.splash.base_scene import BaseScene


class DeveloperSplash(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        original_image = pygame.image.load(
            assets.GITHUB_LOGO
        ).convert_alpha()

        max_width = int(screen.get_width() * 0.45)
        scale_ratio = max_width / original_image.get_width()

        image_size = (
            max_width,
            int(original_image.get_height() * scale_ratio),
        )

        self.logo = pygame.transform.smoothscale(
            original_image,
            image_size,
        )

        self.logo_rect = self.logo.get_rect(
            center=screen.get_rect().center
        )

        self.fade_duration = 1.5
        self.hold_duration = 2.0

        self.elapsed = 0.0
        self.phase = "fade_in"

        self.logo.set_alpha(0)

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, delta_time: float) -> None:
        if self.finished:
            return

        self.elapsed += delta_time

        if self.phase == "fade_in":
            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.logo.set_alpha(round(progress * 255))

            if progress >= 1.0:
                self.phase = "hold"
                self.elapsed = 0.0

        elif self.phase == "hold":
            if self.elapsed >= self.hold_duration:
                self.phase = "fade_out"
                self.elapsed = 0.0

        elif self.phase == "fade_out":
            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.logo.set_alpha(round((1.0 - progress) * 255))

            if progress >= 1.0:
                self.finished = True

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)
        self.screen.blit(self.logo, self.logo_rect)
