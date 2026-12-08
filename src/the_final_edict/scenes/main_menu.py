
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

        self.options = [
            "New Game",
            "Achievements",
            "Settings",
            "Quit Game",
        ]

        self.selected_option = 0

        self.normal_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            32,
        )

        self.selected_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            36,
        )

        self.shadow_offset = 3
        self.option_spacing = 65

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

        self.option_rects: list[pygame.Rect] = []

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        total_height = (
            len(self.options) - 1
        ) * self.option_spacing

        start_y = center_y - total_height // 2

        for index in range(len(self.options)):
            rect = pygame.Rect(
                0,
                0,
                0,
                0,
            )

            rect.center = (
                center_x,
                start_y + index * self.option_spacing,
            )

            self.option_rects.append(rect)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_UP:
            self.selected_option = max(
                0,
                self.selected_option - 1,
            )

        elif event.key == pygame.K_DOWN:
            self.selected_option = min(
                len(self.options) - 1,
                self.selected_option + 1,
            )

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

        center_x = self.screen.get_width() // 2

        for index, option in enumerate(self.options):
            is_selected = index == self.selected_option

            font = (
                self.selected_font
                if is_selected
                else self.normal_font
            )

            text_color = (
                colors.OLD_PARCHMENT
                if is_selected
                else colors.FADED_SILVER
            )

            text_surface = font.render(
                option,
                True,
                text_color,
            )

            shadow_surface = font.render(
                option,
                True,
                colors.BLACK,
            )

            text_rect = text_surface.get_rect(
                center=self.option_rects[index].center
            )

            text_surface.set_alpha(self.alpha)
            shadow_surface.set_alpha(self.alpha)

            self.screen.blit(
                shadow_surface,
                text_rect.move(
                    self.shadow_offset,
                    self.shadow_offset,
                ),
            )

            self.screen.blit(
                text_surface,
                text_rect,
            )
