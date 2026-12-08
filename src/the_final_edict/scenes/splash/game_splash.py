
import math

import pygame

from the_final_edict.config import assets, colors
from the_final_edict.scenes.splash.base_scene import BaseScene


class GameSplash(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        # Start background music
        pygame.mixer.music.load(str(assets.MAIN_THEME))
        pygame.mixer.music.play(loops=-1)

        # Load selection sound
        self.selection_sound = pygame.mixer.Sound(
            str(assets.MENU_SELECTION)
        )

        background = pygame.image.load(
            assets.MAIN_BACKGROUND
        ).convert()

        self.background = pygame.transform.smoothscale(
            background,
            screen.get_size(),
        )

        self.title_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            80,
        )

        self.prompt_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            24,
        )

        self.title = self.title_font.render(
            "The Final Edict",
            True,
            colors.FADED_SILVER,
        )

        self.prompt = self.prompt_font.render(
            "PRESS ANY BUTTON",
            True,
            colors.OLD_PARCHMENT,
        )

        self.title_shadow = self.title_font.render(
            "The Final Edict",
            True,
            colors.BLACK,
        )

        self.prompt_shadow = self.prompt_font.render(
            "PRESS ANY BUTTON",
            True,
            colors.BLACK,
        )

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        self.title_rect = self.title.get_rect(
            center=(center_x, center_y + 20)
        )

        self.prompt_rect = self.prompt.get_rect(
            center=(center_x, center_y + 250)
        )

        self.shadow_offset = 3

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

        self.background_alpha = 0

        # Breathing animation
        self.breathing_elapsed = 0.0
        self.breathing_speed = 0.9
        self.breathing_min_alpha = 155
        self.breathing_max_alpha = 255

        self.waiting_for_input = False
        self.fading_in = True
        self.fading_out = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if (
            self.waiting_for_input
            and event.type == pygame.KEYDOWN
        ):
            self.selection_sound.play()

            self.waiting_for_input = False
            self.fading_out = True
            self.elapsed = 0.0

    def update(self, delta_time: float) -> None:
        if self.fading_in:
            self.elapsed += delta_time

            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.alpha = round(progress * 255)
            self.background_alpha = self.alpha

            if progress >= 1.0:
                self.fading_in = False
                self.waiting_for_input = True
                self.elapsed = 0.0

        elif self.fading_out:
            self.elapsed += delta_time

            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.alpha = round((1.0 - progress) * 255)

            if progress >= 1.0:
                self.finished = True

        elif self.waiting_for_input:
            self.breathing_elapsed += delta_time

    def render(self) -> None:
        self.screen.fill(colors.BLACK)

        self.background.set_alpha(self.background_alpha)
        self.screen.blit(self.background, (0, 0))

        # Title
        self.title.set_alpha(self.alpha)
        self.title_shadow.set_alpha(self.alpha)

        self.screen.blit(
            self.title_shadow,
            self.title_rect.move(
                self.shadow_offset,
                self.shadow_offset,
            ),
        )

        self.screen.blit(self.title, self.title_rect)

        # Prompt breathing effect
        breathing_progress = (
            math.sin(self.breathing_elapsed * self.breathing_speed)
            + 1.0
        ) / 2.0

        breathing_alpha = round(
            self.breathing_min_alpha
            + breathing_progress
            * (
                self.breathing_max_alpha
                - self.breathing_min_alpha
            )
        )

        prompt_alpha = round(
            self.alpha * breathing_alpha / 255
        )

        self.prompt.set_alpha(prompt_alpha)
        self.prompt_shadow.set_alpha(prompt_alpha)

        self.screen.blit(
            self.prompt_shadow,
            self.prompt_rect.move(
                self.shadow_offset,
                self.shadow_offset,
            ),
        )

        self.screen.blit(self.prompt, self.prompt_rect)
