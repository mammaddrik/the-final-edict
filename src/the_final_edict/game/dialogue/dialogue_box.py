
import pygame

from the_final_edict.config import assets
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

        self.elapsed = 0.0
        self.alpha = 0
        self.finished = False
        self.closing = False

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

    def update(self, delta_time: float) -> None:
        if self.finished:
            return

        self.elapsed += delta_time

        progress = min(
            self.elapsed / config.FADE_DURATION,
            1.0,
        )

        if self.closing:
            self.alpha = round(
                (1.0 - progress) * 255
            )

            if progress >= 1.0:
                self.alpha = 0
                self.finished = True

            return

        self.alpha = round(progress * 255)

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

        self.manager.next_dialogue()

        if self.manager.finished:
            self.closing = True
            self.elapsed = 0.0

    def _wrap_text(
        self,
        text: str,
        max_width: int,
    ) -> list[pygame.Surface]:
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

        return [
            self.text_font.render(
                line,
                True,
                config.TEXT_COLOR,
            )
            for line in lines
        ]

    def render(self) -> None:
        if self.finished:
            return

        panel = pygame.Surface(
            self.panel_rect.size,
            pygame.SRCALPHA,
        )

        panel.fill(
            (*config.PANEL_BACKGROUND, self.alpha)
        )

        # Outer pixel border
        pygame.draw.rect(
            panel,
            (*config.PANEL_BORDER, self.alpha),
            panel.get_rect(),
            width=3,
        )

        # Inner border
        inner_rect = panel.get_rect().inflate(
            -12,
            -12,
        )

        pygame.draw.rect(
            panel,
            (*config.PANEL_INNER_BORDER, self.alpha),
            inner_rect,
            width=1,
        )

        # Character name
        character_name = self.manager.current_character

        if character_name:
            name_surface = self.name_font.render(
                character_name,
                True,
                config.NAME_COLOR,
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
            if character_name
            else 30
        )

        max_text_width = (
            self.panel_rect.width
            - config.PANEL_PADDING * 2
        )

        text_lines = self._wrap_text(
            self.manager.current_text,
            max_text_width,
        )

        for index, line_surface in enumerate(text_lines):
            line_surface.set_alpha(self.alpha)

            panel.blit(
                line_surface,
                (
                    config.PANEL_PADDING,
                    text_top
                    + index * (
                        line_surface.get_height()
                        + config.TEXT_LINE_SPACING
                    ),
                ),
            )

        # Continue key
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
                (*config.PANEL_BORDER, self.alpha),
                key_rect,
                width=2,
            )

            key_surface = self.prompt_font.render(
                "E",
                True,
                config.PROMPT_COLOR,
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
