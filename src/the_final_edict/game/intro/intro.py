
from pathlib import Path

import pygame

from the_final_edict.config import assets, colors
from the_final_edict.game.dialogue.dialogue_box import DialogueBox
from the_final_edict.game.dialogue.dialogue_manager import (
    DialogueManager,
)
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
        )

        self.poem_title = "The Glories of Our Blood and State"
        self.poem_author = "By James Shirley"

        # Layout
        self.line_height = 43
        self.title_spacing = 55
        self.author_spacing = 35

        # Animation timing
        self.fade_duration = 4.0
        self.hold_duration = 20.0

        self.elapsed = 0.0
        self.music_fading_out = False

        # Animation phases
        self.first_stanza_start = 0.0

        self.title_start = (
            self.first_stanza_start + self.fade_duration
        )

        self.fade_out_start = (
            self.title_start
            + self.fade_duration
            + self.hold_duration
        )

        self.total_duration = (
            self.fade_out_start + self.fade_duration
        )

        # Dialogue system
        dialogue_file = (
            Path(__file__).resolve().parent.parent
            / "dialogue"
            / "dialogues"
            / "intro.json"
        )

        self.dialogue_manager = DialogueManager(
            dialogue_file
        )

        self.dialogue_box = DialogueBox(
            screen,
            self.dialogue_manager,
        )

        self.dialogue_started = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.dialogue_started:
            self.dialogue_box.handle_event(event)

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
        # Dialogue phase
        if self.dialogue_started:
            self.dialogue_box.update(delta_time)

            if self.dialogue_box.finished:
                self.finished = True

            return

        # Poem phase
        self.elapsed += delta_time

        # Start fading out background music
        if (
            self.elapsed >= self.fade_out_start
            and not self.music_fading_out
        ):
            pygame.mixer.music.fadeout(
                int(self.fade_duration * 1000)
            )
            self.music_fading_out = True

        # Start dialogue after poem animation
        if self.elapsed >= self.total_duration:
            self.elapsed = self.total_duration
            self.dialogue_started = True

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)

        if self.dialogue_started:
            self.dialogue_box.render()
            return

        center_x = self.screen.get_width() // 2

        poem_height = (
            len(self.poem_lines) * self.line_height
        )

        total_height = (
            poem_height
            + self.title_spacing
            + self.author_spacing
        )

        start_y = (
            self.screen.get_height() - total_height
        ) // 2

        # Poem
        poem_alpha = self.get_alpha(
            self.first_stanza_start
        )

        for index, line in enumerate(self.poem_lines):
            color = (
                colors.OLD_PARCHMENT
                if index in (0, 3)
                else colors.BONE_WHITE
            )

            self.render_line(
                line,
                color,
                poem_alpha,
                center_x,
                start_y + index * self.line_height,
            )

        # Title and author
        title_alpha = self.get_alpha(
            self.title_start
        )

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
                    start_y
                    + poem_height
                    + self.title_spacing,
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
