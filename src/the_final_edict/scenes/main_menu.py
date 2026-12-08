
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
            32,
        )

        self.options = [
            "New Game",
            "Achievements",
            "Settings",
            "Quit Game",
        ]

        self.selected_option = 0

        self.shadow_offset = 3
        self.option_spacing = 65

        self.option_surfaces: list[pygame.Surface] = []
        self.shadow_surfaces: list[pygame.Surface] = []
        self.option_rects: list[pygame.Rect] = []

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        total_height = (
            len(self.options) - 1
        ) * self.option_spacing

        start_y = center_y - total_height // 2

        for index, option in enumerate(self.options):
            text_surface = self.font.render(
                option,
                True,
                colors.FADED_SILVER,
            )

            shadow_surface = self.font.render(
                option,
                True,
                colors.BLACK,
            )

            text_rect = text_surface.get_rect(
                center=(
                    center_x,
                    start_y + index * self.option_spacing,
                )
            )

            self.option_surfaces.append(text_surface)
            self.shadow_surfaces.append(shadow_surface)
            self.option_rects.append(text_rect)

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_UP:
            self.selected_option = (
                self.selected_option - 1
            ) % len(self.options)

        elif event.key == pygame.K_DOWN:
            self.selected_option = (
                self.selected_option + 1
            ) % len(self.options)

        elif event.key == pygame.K_RETURN:
            self.select_option()

    def select_option(self) -> None:
        selected = self.options[self.selected_option]

        if selected == "Quit Game":
            pygame.event.post(
                pygame.event.Event(pygame.QUIT)
            )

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

        for index, (
            text_surface,
            shadow_surface,
            text_rect,
        ) in enumerate(
            zip(
                self.option_surfaces,
                self.shadow_surfaces,
                self.option_rects,
                strict=True,
            )
        ):
            text_color = (
                colors.OLD_PARCHMENT
                if index == self.selected_option
                else colors.FADED_SILVER
            )

            text_surface.fill(
                text_color,
                special_flags=pygame.BLEND_RGB_ADD,
            ) if False else None

            shadow_surface.set_alpha(self.alpha)
            text_surface.set_alpha(self.alpha)

            self.screen.blit(
                shadow_surface,
                text_rect.move(
                    self.shadow_offset,
                    self.shadow_offset,
                ),
            )

            self.screen.blit(text_surface, text_rect)
