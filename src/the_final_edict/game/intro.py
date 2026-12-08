
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.scenes.splash.base_scene import BaseScene


class Intro(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        # Fonts
        self.poem_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            27,
        )

        self.title_font = pygame.font.Font(
            assets.INTRO_TITLE_FONT,
            30,
        )

        self.author_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            19,
        )
        self.author_font.set_italic(True)

        # Poem
        self.poem_lines: tuple[str, ...] = (
            "The glories of our blood and state",
            "Are shadows, not substantial things",
            "There is no armour against Fate",
            "Death lays his icy hand on kings",
            "Only the actions of the just",
            "Smell sweet and blossom in their dust",
        )

        self.poem_title = "The Glories of Our Blood and State"
        self.poem_author = "By James Shirley"

        # Layout
        self.line_height = 43
        self.stanza_spacing = 25
        self.title_spacing = 55
        self.author_spacing = 35

        # Animation timing
        self.fade_duration = 4.0
        self.hold_duration = 20.0

        self.elapsed = 0.0

        # Animation phases
        self.first_stanza_start = 0.0

        self.second_stanza_start = (
            self.first_stanza_start + self.fade_duration
        )

        self.title_start = (
            self.second_stanza_start + self.fade_duration
        )

        self.fade_out_start = (
            self.title_start
            + self.fade_duration
            + self.hold_duration
        )

        self.total_duration = (
            self.fade_out_start + self.fade_duration
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def get_alpha(self, start_time: float) -> int:
        phase_elapsed = self.elapsed - start_time

        if phase_elapsed <= 0:
            return 0

        if phase_elapsed < self.fade_duration:
            progress = phase_elapsed / self.fade_duration
            return round(progress * 255)

        if self.elapsed < self.fade_out_start:
            return 255

        fade_progress = (
            self.elapsed - self.fade_out_start
        ) / self.fade_duration

        return round((1.0 - fade_progress) * 255)

    def update(self, delta_time: float) -> None:
        self.elapsed += delta_time

        # Start fading out background music
        if (
            self.elapsed >= self.fade_out_start
            and pygame.mixer.music.get_busy()
        ):
            pygame.mixer.music.fadeout(
                int(self.fade_duration * 1000)
            )

        if self.elapsed >= self.total_duration:
            self.elapsed = self.total_duration
            self.finished = True

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)

        center_x = self.screen.get_width() // 2

        poem_height = (
            len(self.poem_lines) * self.line_height
            + self.stanza_spacing
        )

        total_height = (
            poem_height
            + self.title_spacing
            + self.author_spacing
        )

        start_y = (
            self.screen.get_height() - total_height
        ) // 2

        # First stanza
        first_stanza_alpha = self.get_alpha(
            self.first_stanza_start
        )

        for index in range(4):
            color = (
                colors.OLD_PARCHMENT
                if index in (0, 3)
                else colors.BONE_WHITE
            )

            self.render_line(
                self.poem_lines[index],
                color,
                first_stanza_alpha,
                center_x,
                start_y + index * self.line_height,
            )

        # Second stanza
        second_stanza_alpha = self.get_alpha(
            self.second_stanza_start
        )

        for index in range(4, 6):
            self.render_line(
                self.poem_lines[index],
                colors.OLD_PARCHMENT,
                second_stanza_alpha,
                center_x,
                (
                    start_y
                    + index * self.line_height
                    + self.stanza_spacing
                ),
            )

        # Title and author
        title_alpha = self.get_alpha(self.title_start)

        if title_alpha > 0:
            title = self.title_font.render(
                self.poem_title,
                True,
                colors.DRIED_BLOOD,
            )
            title.set_alpha(title_alpha)

            title_rect = title.get_rect(
                center=(
                    center_x,
                    start_y + poem_height + self.title_spacing,
                )
            )

            self.screen.blit(title, title_rect)

            author = self.author_font.render(
                self.poem_author,
                True,
                colors.GRAVE_MIST,
            )
            author.set_alpha(title_alpha)

            author_rect = author.get_rect(
                center=(
                    center_x,
                    start_y
                    + poem_height
                    + self.title_spacing
                    + self.author_spacing,
                )
            )

            self.screen.blit(author, author_rect)

    def render_line(
        self,
        line: str,
        color: tuple[int, int, int],
        alpha: int,
        center_x: int,
        center_y: int,
    ) -> None:
        if alpha == 0:
            return

        text = self.poem_font.render(
            line,
            True,
            color,
        )
        text.set_alpha(alpha)

        text_rect = text.get_rect(
            center=(center_x, center_y)
        )

        self.screen.blit(text, text_rect)
