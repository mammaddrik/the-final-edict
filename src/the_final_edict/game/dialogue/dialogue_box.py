
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.game.dialogue import dialogue_config as config
from the_final_edict.game.dialogue.dialogue_manager import (
    DialogueManager,
)


class DialogueBox:
    def __init__(
        self,
        screen: pygame.Surface,
        manager: DialogueManager,
    ) -> None:
        self.screen = screen
        self.manager = manager

        self.name_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            config.NAME_FONT_SIZE,
        )

        self.text_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            config.TEXT_FONT_SIZE,
        )

        self.prompt_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            config.PROMPT_FONT_SIZE,
        )

        self.continue_sound = pygame.mixer.Sound(
            str(assets.MENU_SELECTION)
        )
        self.continue_sound.set_volume(0.45)

        # Animation
        self.elapsed = 0.0
        self.alpha = 0
        self.finished = False
        self.closing = False

        # Typewriter
        self.typewriter_speed = 35.0
        self.typewriter_timer = 0.0
        self.visible_characters = 0

        # Keep dialogue content independent of manager.
        self.current_dialogue_text = manager.current_text
        self.current_character_name = manager.current_character

        self.panel_rect = self._create_panel_rect()

    def _create_panel_rect(self) -> pygame.Rect:
        width = int(
            self.screen.get_width()
            * config.PANEL_WIDTH_RATIO
        )

        height = config.PANEL_HEIGHT

        return pygame.Rect(
            (self.screen.get_width() - width) // 2,
            self.screen.get_height()
            - height
            - config.PANEL_BOTTOM_MARGIN,
            width,
            height,
        )

    # ==================================================
    # TYPEWRITER
    # ==================================================

    def _reset_typewriter(self) -> None:
        self.current_dialogue_text = (
            self.manager.current_text
        )

        self.current_character_name = (
            self.manager.current_character
        )

        self.visible_characters = 0
        self.typewriter_timer = 0.0

    def _update_typewriter(
        self,
        delta_time: float,
    ) -> None:
        if self.closing or self.finished:
            return

        total_characters = len(
            self.current_dialogue_text
        )

        if self.visible_characters >= total_characters:
            return

        self.typewriter_timer += (
            delta_time * self.typewriter_speed
        )

        characters_to_show = int(
            self.typewriter_timer
        )

        if characters_to_show > 0:
            self.visible_characters = min(
                self.visible_characters + characters_to_show,
                total_characters,
            )

            self.typewriter_timer -= characters_to_show

    # ==================================================
    # UPDATE
    # ==================================================

    def update(self, delta_time: float) -> None:
        if self.finished:
            return

        self.elapsed += delta_time

        if self.closing:
            progress = min(
                self.elapsed / config.CLOSE_FADE_DURATION,
                1.0,
            )

            self.alpha = round((1.0 - progress) * 255)

            if progress >= 1.0:
                self.alpha = 0
                self.finished = True

            return

        progress = min(
            self.elapsed / config.FADE_DURATION,
            1.0,
        )

        self.alpha = round(progress * 255)

        self._update_typewriter(delta_time)

    # ==================================================
    # EVENTS
    # ==================================================

    def handle_event(
        self,
        event: pygame.event.Event,
    ) -> None:
        if (
            event.type != pygame.KEYDOWN
            or event.key != pygame.K_e
            or self.alpha < 255
            or self.closing
            or self.finished
        ):
            return

        # Wait until the typewriter finishes.
        if (
            self.visible_characters
            < len(self.current_dialogue_text)
        ):
            return

        self.continue_sound.play()

        # Start closing when the last dialogue is reached.
        if (
            self.manager.current_index
            >= len(self.manager.dialogues) - 1
        ):
            self.closing = True
            self.elapsed = 0.0
            return

        self.manager.next_dialogue()
        self._reset_typewriter()

    # ==================================================
    # TEXT WRAPPING
    # ==================================================

    def _wrap_text(
        self,
        text: str,
        max_width: int,
    ) -> list[str]:
        words = text.split()
        lines: list[str] = []
        current_line = ""

        for word in words:
            candidate = (
                f"{current_line} {word}"
                if current_line
                else word
            )

            if (
                self.text_font.size(candidate)[0]
                <= max_width
            ):
                current_line = candidate
            else:
                if current_line:
                    lines.append(current_line)

                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    # ==================================================
    # RENDER
    # ==================================================

    def render(self) -> None:
        if self.finished:
            return

        panel = pygame.Surface(
            self.panel_rect.size,
            pygame.SRCALPHA,
        )

        # Panel background
        panel.fill(
            (*colors.MIDNIGHT, int(self.alpha * 0.92))
        )

        # Main border
        pygame.draw.rect(
            panel,
            (*colors.BURNT_ASH, self.alpha),
            panel.get_rect(),
            width=3,
        )

        # Character name
        if self.current_character_name:
            name_surface = self.name_font.render(
                self.current_character_name,
                True,
                colors.OLD_PARCHMENT,
            )

            name_surface.set_alpha(self.alpha)

            panel.blit(
                name_surface,
                (
                    config.PANEL_PADDING,
                    16,
                ),
            )

        # Dialogue text
        text_top = (
            config.TEXT_TOP_OFFSET
            if self.current_character_name
            else 30
        )

        max_text_width = (
            self.panel_rect.width
            - config.PANEL_PADDING * 2
        )

        text_lines = self._wrap_text(
            self.current_dialogue_text,
            max_text_width,
        )

        remaining_characters = self.visible_characters

        for index, line in enumerate(text_lines):
            if remaining_characters <= 0:
                break

            visible_line = line[:remaining_characters]

            line_surface = self.text_font.render(
                visible_line,
                True,
                colors.WHITE,
            )

            line_surface.set_alpha(self.alpha)

            panel.blit(
                line_surface,
                (
                    config.PANEL_PADDING,
                    text_top
                    + index * (
                        self.text_font.get_linesize()
                        + config.TEXT_LINE_SPACING
                    ),
                ),
            )

            remaining_characters -= len(line)

        # Continue button
        if not self.closing:
            key_size = 30

            key_rect = pygame.Rect(
                0,
                0,
                key_size,
                key_size,
            )

            key_rect.bottomright = (
                self.panel_rect.width
                - config.PANEL_PADDING,
                self.panel_rect.height - 16,
            )

            pygame.draw.rect(
                panel,
                (*colors.BURNT_ASH, self.alpha),
                key_rect,
                width=2,
            )

            key_surface = self.prompt_font.render(
                "E",
                True,
                colors.WHITE,
            )

            key_surface.set_alpha(self.alpha)

            key_text_rect = key_surface.get_rect(
                center=key_rect.center,
            )

            panel.blit(
                key_surface,
                key_text_rect,
            )

        self.screen.blit(
            panel,
            self.panel_rect,
        )
