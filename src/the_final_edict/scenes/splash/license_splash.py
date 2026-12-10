
import pygame

from the_final_edict.config import assets, colors
from the_final_edict.database import accept_license
from the_final_edict.scenes.splash.base_scene import BaseScene


class LicenseSplash(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        # Fonts
        self.title_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            28,
        )

        self.license_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            17,
        )

        self.checkbox_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            15,
        )

        self.button_font = pygame.font.Font(
            assets.PIXELWARDEN_FONT,
            17,
        )

        # Layout
        self.margin = 75
        self.title_y = 75

        self.text_rect = pygame.Rect(
            self.margin,
            140,
            screen.get_width() - self.margin * 2,
            screen.get_height() - 335,
        )

        self.line_height = 29

        # License text
        self.license_text = assets.LICENSE_FILE.read_text(
            encoding="utf-8"
        )

        self.license_lines = self.wrap_license_text(
            self.license_text
        )

        # Scrolling
        self.scroll_offset = 0.0
        self.scroll_speed = 35
        self.has_reached_bottom = self.max_scroll == 0

        # Checkbox
        self.accepted = False
        self.checkbox_size = 24

        self.checkbox_rect = pygame.Rect(
            self.margin,
            screen.get_height() - 112,
            self.checkbox_size,
            self.checkbox_size,
        )

        # Buttons
        button_width = 145
        button_height = 45
        button_gap = 15

        buttons_right = screen.get_width() - self.margin
        button_y = screen.get_height() - 120

        self.continue_rect = pygame.Rect(
            buttons_right - button_width,
            button_y,
            button_width,
            button_height,
        )

        self.cancel_rect = pygame.Rect(
            self.continue_rect.x - button_width - button_gap,
            button_y,
            button_width,
            button_height,
        )

        # Fade animation
        self.fade_duration = 1.5
        self.elapsed = 0.0

        self.fading_out = False
        self.fade_out_elapsed = 0.0

    def wrap_license_text(
        self,
        text: str,
    ) -> tuple[str, ...]:
        max_width = self.text_rect.width
        wrapped_lines: list[str] = []

        for original_line in text.splitlines():
            if not original_line:
                wrapped_lines.append("")
                continue

            words = original_line.split()
            current_line = ""

            for word in words:
                candidate = (
                    f"{current_line} {word}"
                    if current_line
                    else word
                )

                if self.license_font.size(candidate)[0] <= max_width:
                    current_line = candidate
                else:
                    if current_line:
                        wrapped_lines.append(current_line)

                    current_line = word

            if current_line:
                wrapped_lines.append(current_line)

        return tuple(wrapped_lines)

    @property
    def max_scroll(self) -> float:
        content_height = (
            len(self.license_lines) * self.line_height
        )

        return max(
            0.0,
            content_height - self.text_rect.height,
        )

    def update_scroll_progress(self) -> None:
        if self.scroll_offset >= self.max_scroll:
            self.has_reached_bottom = True

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.fading_out:
            return

        if event.type == pygame.MOUSEWHEEL:
            self.scroll_offset = max(
                0.0,
                min(
                    self.max_scroll,
                    self.scroll_offset - event.y * self.scroll_speed,
                ),
            )

            self.update_scroll_progress()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:
                self.scroll_offset = max(
                    0.0,
                    self.scroll_offset - self.scroll_speed,
                )

                self.update_scroll_progress()

            elif event.button == 5:
                self.scroll_offset = min(
                    self.max_scroll,
                    self.scroll_offset + self.scroll_speed,
                )

                self.update_scroll_progress()

            elif event.button == 1:
                if (
                    self.checkbox_rect.collidepoint(event.pos)
                    and self.has_reached_bottom
                ):
                    self.accepted = not self.accepted

                elif (
                    self.continue_rect.collidepoint(event.pos)
                    and self.accepted
                    and self.has_reached_bottom
                ):
                    accept_license()
                    self.fading_out = True
                    self.fade_out_elapsed = 0.0

                elif (
                    self.cancel_rect.collidepoint(event.pos)
                    and not self.accepted
                ):
                    pygame.event.post(
                        pygame.event.Event(pygame.QUIT)
                    )

    def update(self, delta_time: float) -> None:
        if self.fading_out:
            self.fade_out_elapsed += delta_time

            if self.fade_out_elapsed >= self.fade_duration:
                self.finished = True

        else:
            self.elapsed += delta_time

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)

        # Calculate global alpha
        fade_in_alpha = min(
            self.elapsed / self.fade_duration,
            1.0,
        )

        fade_out_alpha = 1.0

        if self.fading_out:
            fade_out_alpha = max(
                0.0,
                1.0 - self.fade_out_elapsed / self.fade_duration,
            )

        alpha = round(
            fade_in_alpha * fade_out_alpha * 255
        )

        # Render everything on a transparent surface
        content = pygame.Surface(
            self.screen.get_size(),
            pygame.SRCALPHA,
        )

        # Title
        title = self.title_font.render(
            "USER LICENSE AGREEMENT",
            True,
            colors.BONE_WHITE,
        )

        title_rect = title.get_rect(
            center=(
                self.screen.get_width() // 2,
                self.title_y,
            )
        )

        content.blit(title, title_rect)

        # License text
        content.set_clip(self.text_rect)

        for index, line in enumerate(self.license_lines):
            text = self.license_font.render(
                line,
                True,
                colors.FADED_SILVER,
            )

            content.blit(
                text,
                (
                    self.text_rect.x,
                    self.text_rect.y
                    + index * self.line_height
                    - self.scroll_offset,
                ),
            )

        content.set_clip(None)

        # Checkbox
        checkbox_color = (
            colors.OLD_PARCHMENT
            if self.has_reached_bottom
            else colors.DARK_SLATE
        )

        pygame.draw.rect(
            content,
            checkbox_color,
            self.checkbox_rect,
            width=3,
        )

        if self.accepted:
            # Smaller red pixel-style cross
            cross_color = colors.DRIED_BLOOD
            x = self.checkbox_rect.x
            y = self.checkbox_rect.y
            pygame.draw.line(
                content,
                cross_color,
                (x + 4, y + 5),
                (x + 19, y + 18),
                width=3,
            )

            pygame.draw.line(
                content,
                cross_color,
                (x + 19, y + 5),
                (x + 4, y + 18),
                width=3,
            )

        checkbox_text = self.checkbox_font.render(
            "I HAVE READ AND ACCEPT THE USER LICENSE AGREEMENT",
            True,
            (
                colors.BONE_WHITE
                if self.has_reached_bottom
                else colors.GRAVE_MIST
            ),
        )

        content.blit(
            checkbox_text,
            (
                self.checkbox_rect.right + 12,
                self.checkbox_rect.y + 4,
            ),
        )

        # Continue button
        continue_enabled = (
            self.accepted and self.has_reached_bottom
        )

        continue_color = (
            colors.OLD_PARCHMENT
            if continue_enabled
            else colors.DARK_SLATE
        )

        pygame.draw.rect(
            content,
            continue_color,
            self.continue_rect,
        )

        continue_text = self.button_font.render(
            "CONTINUE",
            True,
            (
                colors.ABYSS
                if continue_enabled
                else colors.GRAVE_MIST
            ),
        )

        content.blit(
            continue_text,
            continue_text.get_rect(
                center=self.continue_rect.center
            ),
        )

        # Cancel button
        cancel_enabled = not self.accepted

        cancel_color = (
            colors.OXBLOOD
            if cancel_enabled
            else colors.DARK_SLATE
        )

        cancel_text_color = (
            colors.BONE_WHITE
            if cancel_enabled
            else colors.GRAVE_MIST
        )

        pygame.draw.rect(
            content,
            cancel_color,
            self.cancel_rect,
        )

        cancel_text = self.button_font.render(
            "CANCEL",
            True,
            cancel_text_color,
        )

        content.blit(
            cancel_text,
            cancel_text.get_rect(
                center=self.cancel_rect.center
            ),
        )

        # Apply fade animation to the entire page
        content.set_alpha(alpha)
        self.screen.blit(content, (0, 0))
