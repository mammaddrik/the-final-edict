
import webbrowser
from importlib.metadata import PackageNotFoundError, version

import pygame

from the_final_edict.config import assets, colors
from the_final_edict.core.scene_manager import SceneManager
from the_final_edict.scenes.main_menu.new_game import NewGame
from the_final_edict.scenes.splash.base_scene import BaseScene


class MainMenu(BaseScene):
    def __init__(
        self,
        screen: pygame.Surface,
        background: pygame.Surface,
        scene_manager: SceneManager,
    ) -> None:
        super().__init__(screen)

        self.background = background
        self.scene_manager = scene_manager

        self.options = [
            "New Game",
            "Achievements",
            "Settings",
            "Quit Game",
        ]

        self.selected_option = 0

        self.selection_sound = pygame.mixer.Sound(
            str(assets.MENU_SELECTION)
        )

        self.title_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            64,
        )

        self.normal_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            32,
        )

        self.selected_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            36,
        )

        self.version_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            18,
        )

        self.shadow_offset = 3
        self.option_spacing = 65

        self.fade_duration = 1.5
        self.elapsed = 0.0
        self.alpha = 0

        self.fading_in = True
        self.fading_out = False
        self.selected_action: str | None = None

        self.github_url = (
            "https://github.com/mammaddrik/the-final-edict"
        )

        try:
            self.game_version = f"v{version('the-final-edict')}"
        except PackageNotFoundError:
            self.game_version = "v0.0.0"

        center_x = screen.get_width() // 2

        # Game title
        self.title = self.title_font.render(
            "The Final Edict",
            True,
            colors.BONE_WHITE,
        )

        self.title_shadow = self.title_font.render(
            "The Final Edict",
            True,
            colors.ABYSS,
        )

        self.title_rect = self.title.get_rect(
            center=(center_x, 270)
        )

        # Menu options
        self.option_rects: list[pygame.Rect] = []

        center_y = screen.get_height() // 2 + 150

        total_height = (
            len(self.options) - 1
        ) * self.option_spacing

        start_y = center_y - total_height // 2

        for index in range(len(self.options)):
            rect = pygame.Rect(0, 0, 0, 0)

            rect.center = (
                center_x,
                start_y + index * self.option_spacing,
            )

            self.option_rects.append(rect)

        # Game version
        self.version_text = self.version_font.render(
            self.game_version,
            True,
            colors.GRAVE_MIST,
        )

        self.version_shadow = self.version_font.render(
            self.game_version,
            True,
            colors.ABYSS,
        )

        self.version_rect = self.version_text.get_rect(
            bottomleft=(
                20,
                screen.get_height() - 20,
            )
        )

        self.version_hovered = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.fading_out:
            return

        if event.type == pygame.KEYDOWN:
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

        elif event.type == pygame.MOUSEMOTION:
            self.version_hovered = self.version_rect.collidepoint(
                event.pos
            )

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.version_rect.collidepoint(event.pos)
        ):
            webbrowser.open(self.github_url)

    def select_option(self) -> None:
        selected = self.options[self.selected_option]

        if selected == "Quit Game":
            pygame.event.post(
                pygame.event.Event(pygame.QUIT)
            )
            return

        self.selection_sound.play()

        if selected == "New Game":
            self.selected_action = selected
            self.fading_in = False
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

            if progress >= 1.0:
                self.fading_in = False

        elif self.fading_out:
            self.elapsed += delta_time

            progress = min(
                self.elapsed / self.fade_duration,
                1.0,
            )

            self.alpha = round((1.0 - progress) * 255)

            if (
                progress >= 1.0
                and self.selected_action == "New Game"
            ):
                new_game = NewGame(self.screen)

                self.scene_manager.change_scene(
                    new_game.start()
                )

    def render(self) -> None:
        self.screen.blit(self.background, (0, 0))

        # Render game title
        self.title.set_alpha(self.alpha)
        self.title_shadow.set_alpha(self.alpha)

        self.screen.blit(
            self.title_shadow,
            self.title_rect.move(
                self.shadow_offset,
                self.shadow_offset,
            ),
        )

        self.screen.blit(
            self.title,
            self.title_rect,
        )

        # Render menu options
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
                colors.ABYSS,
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

        # Render game version
        version_color = (
            colors.MUTED_ROSE
            if self.version_hovered
            else colors.GRAVE_MIST
        )

        version_text = self.version_font.render(
            self.game_version,
            True,
            version_color,
        )

        version_shadow = self.version_font.render(
            self.game_version,
            True,
            colors.ABYSS,
        )

        version_text.set_alpha(self.alpha)
        version_shadow.set_alpha(self.alpha)

        self.screen.blit(
            version_shadow,
            self.version_rect.move(
                self.shadow_offset,
                self.shadow_offset,
            ),
        )

        self.screen.blit(
            version_text,
            self.version_rect,
        )
