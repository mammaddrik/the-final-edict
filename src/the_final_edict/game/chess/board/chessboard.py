
import math
import random
from dataclasses import dataclass

import pygame

from the_final_edict.config import colors
from the_final_edict.game.chess.board import board_config as config
from the_final_edict.game.chess.board.square import Square
from the_final_edict.game.chess.engine.game_state import GameState
from the_final_edict.game.chess.engine.move import Move
from the_final_edict.game.chess.engine.rules import Rules
from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.piece_config import PieceColor
from the_final_edict.game.chess.pieces.piece_renderer import (
    PieceRenderer,
)


@dataclass
class DustParticle:
    x: float
    y: float
    speed: float
    drift: float
    size: int
    alpha: int
    color: tuple[int, int, int]
    phase: float


@dataclass
class PieceAnimation:
    move: Move
    duration: float
    elapsed: float = 0.0


class ChessBoard:
    def __init__(
        self,
        screen: pygame.Surface,
        player_side: str = "black",
    ) -> None:
        if player_side not in ("white", "black"):
            raise ValueError(
                "player_side must be 'white' or 'black'."
            )

        self.screen = screen
        self.player_side = player_side

        self.elapsed = 0.0

        # ==================================================
        # BOARD FADE
        # ==================================================

        self.fade_duration = 7.0
        self.board_alpha = 0

        self.fade_start_alpha = 0
        self.fade_target_alpha = 255
        self.fade_elapsed = 0.0
        self.fade_active = True

        # ==================================================
        # BOARD LAYOUT
        # ==================================================

        self.square_size = 0
        self.board_rect = pygame.Rect(0, 0, 0, 0)

        self.squares: list[Square] = []
        self.board_surface: pygame.Surface | None = None

        self.random = random.Random(
            config.TERRAIN_SEED
        )

        # ==================================================
        # AURA ANIMATION
        # ==================================================

        self.aura_speed = 0.85
        self.aura_intensity = 1.0

        # ==================================================
        # EARTH BORDER
        # ==================================================

        self.border_size = 24

        self.border_surface: pygame.Surface | None = None
        self.border_position = (0, 0)

        # ==================================================
        # DUST
        # ==================================================

        self.dust_particles: list[DustParticle] = []
        self.dust_count = 240

        self.dust_colors = (
            colors.DRIED_BLOOD,
            colors.DARK_WINE,
            colors.OXBLOOD,
            colors.GRAVE_MIST,
            colors.ASHEN_SLATE,
            colors.FADED_SILVER,
            colors.BURNT_ASH,
            colors.DUSTY_TAN,
        )

        # ==================================================
        # CREATE VISUAL ELEMENTS
        # ==================================================

        self._calculate_layout()
        self._create_squares()
        self._create_board_surface()
        self._create_earth_border()
        self._create_dust_particles()

        # This surface contains the complete rendered scene.
        self.render_surface = pygame.Surface(
            self.screen.get_size(),
            pygame.SRCALPHA,
        )

        # ==================================================
        # CHESS ENGINE
        # ==================================================

        self.game_state = GameState()

        self.game_state.current_turn = (
            PieceColor.BLACK
            if player_side == "black"
            else PieceColor.WHITE
        )

        self.rules = Rules(self.game_state)

        # ==================================================
        # PIECE SELECTION
        # ==================================================

        self.selected_piece: BasePiece | None = None
        self.legal_moves: list[Move] = []

        # ==================================================
        # PIECE RENDERER
        # ==================================================

        self.piece_renderer = PieceRenderer(
            self.square_size,
        )

        self.pieces_surface = pygame.Surface(
            self.board_rect.size,
            pygame.SRCALPHA,
        )

        # ==================================================
        # PIECE ANIMATION
        # ==================================================

        self.piece_animation: PieceAnimation | None = None

    # ==================================================
    # FADE CONTROL
    # ==================================================

    @property
    def is_fading(self) -> bool:
        return self.fade_active

    @property
    def is_fully_visible(self) -> bool:
        return (
            not self.fade_active
            and self.board_alpha >= 255
        )

    @property
    def is_fully_hidden(self) -> bool:
        return (
            not self.fade_active
            and self.board_alpha <= 0
        )

    def fade_to(
        self,
        target_alpha: int,
        duration: float,
    ) -> None:
        target_alpha = max(
            0,
            min(255, target_alpha),
        )

        self.fade_start_alpha = self.board_alpha
        self.fade_target_alpha = target_alpha
        self.fade_elapsed = 0.0

        self.fade_duration = max(
            0.001,
            duration,
        )

        self.fade_active = True

    def fade_out(
        self,
        duration: float = 1.5,
    ) -> None:
        self.fade_to(0, duration)

    def fade_in(
        self,
        duration: float = 1.5,
    ) -> None:
        self.fade_to(255, duration)

    def start_fade_out(
        self,
        duration: float = 1.5,
    ) -> None:
        self.fade_out(duration)


    def start_fade_in(
        self,
        duration: float = 1.5,
    ) -> None:
        self.fade_in(duration)

    def _update_fade(
        self,
        delta_time: float,
    ) -> None:
        if not self.fade_active:
            return

        self.fade_elapsed += delta_time

        progress = min(
            self.fade_elapsed / self.fade_duration,
            1.0,
        )

        # Smooth easing.
        eased_progress = (
            progress
            * progress
            * (3.0 - 2.0 * progress)
        )

        difference = (
            self.fade_target_alpha
            - self.fade_start_alpha
        )

        self.board_alpha = round(
            self.fade_start_alpha
            + difference * eased_progress
        )

        if progress >= 1.0:
            self.board_alpha = self.fade_target_alpha
            self.fade_active = False

    # ==================================================
    # BOARD LAYOUT
    # ==================================================

    def _calculate_layout(self) -> None:
        screen_width = self.screen.get_width()
        screen_height = self.screen.get_height()

        available_width = (
            screen_width - config.BOARD_MARGIN * 2
        )

        available_height = (
            screen_height - config.BOARD_MARGIN * 2
        )

        board_size = min(
            available_width,
            available_height,
            config.BOARD_MAX_SIZE,
        )

        self.square_size = (
            board_size // config.BOARD_SIZE
        )

        actual_size = (
            self.square_size * config.BOARD_SIZE
        )

        self.board_rect = pygame.Rect(
            (screen_width - actual_size) // 2,
            (screen_height - actual_size) // 2,
            actual_size,
            actual_size,
        )

    # ==================================================
    # CHESS SQUARES
    # ==================================================

    def _create_squares(self) -> None:
        self.squares.clear()

        for row in range(config.BOARD_SIZE):
            for col in range(config.BOARD_SIZE):
                rect = pygame.Rect(
                    col * self.square_size,
                    row * self.square_size,
                    self.square_size,
                    self.square_size,
                )

                is_light = (row + col) % 2 == 0

                color = (
                    config.LIGHT_SQUARE
                    if is_light
                    else config.DARK_SQUARE
                )

                self.squares.append(
                    Square(
                        rect=rect,
                        row=row,
                        col=col,
                        color=color,
                        seed=row * config.BOARD_SIZE + col,
                    )
                )

    # ==================================================
    # BOARD TEXTURE
    # ==================================================

    def _create_board_surface(self) -> None:
        self.board_surface = pygame.Surface(
            self.board_rect.size,
        ).convert()

        for square in self.squares:
            square.draw(self.board_surface)

        for square in self.squares:
            self._draw_square_texture(square)

        self._draw_cracks()

    @staticmethod
    def _shade_color(
        color: tuple[int, int, int],
        variation: int,
    ) -> tuple[int, int, int]:
        return (
            max(0, min(255, color[0] + variation)),
            max(0, min(255, color[1] + variation)),
            max(0, min(255, color[2] + variation)),
        )

    def _draw_square_texture(
        self,
        square: Square,
    ) -> None:
        rng = random.Random(
            config.TERRAIN_SEED + square.seed
        )

        pixel_size = config.PIXEL_SIZE

        texture_width = math.ceil(
            square.rect.width / pixel_size
        )

        texture_height = math.ceil(
            square.rect.height / pixel_size
        )

        texture = pygame.Surface(
            (texture_width, texture_height),
        )

        for y in range(texture_height):
            for x in range(texture_width):
                variation = rng.randint(
                    -config.SOIL_VARIATION,
                    config.SOIL_VARIATION,
                )

                texture.set_at(
                    (x, y),
                    self._shade_color(
                        square.color,
                        variation,
                    ),
                )

        pixel_count = texture_width * texture_height

        for _ in range(
            int(pixel_count * config.SOIL_DENSITY)
        ):
            x = rng.randrange(texture_width)
            y = rng.randrange(texture_height)

            variation = rng.randint(-12, 12)

            texture.set_at(
                (x, y),
                self._shade_color(
                    square.color,
                    variation,
                ),
            )

        gravel_count = int(
            pixel_count * config.GRAVEL_DENSITY
        )

        for _ in range(gravel_count):
            x = rng.randrange(texture_width)
            y = rng.randrange(texture_height)

            texture.set_at(
                (x, y),
                rng.choice(config.GRAVEL_COLORS),
            )

        ash_count = int(
            pixel_count * config.ASH_DENSITY
        )

        for _ in range(ash_count):
            x = rng.randrange(texture_width)
            y = rng.randrange(texture_height)

            texture.set_at(
                (x, y),
                rng.choice(config.ASH_COLORS),
            )

        scaled_texture = pygame.transform.scale(
            texture,
            square.rect.size,
        )

        self.board_surface.blit(
            scaled_texture,
            square.rect.topleft,
        )

    def _draw_cracks(self) -> None:
        pixel_size = config.PIXEL_SIZE

        texture_width = math.ceil(
            self.board_rect.width / pixel_size
        )

        texture_height = math.ceil(
            self.board_rect.height / pixel_size
        )

        crack_surface = pygame.Surface(
            (texture_width, texture_height),
            pygame.SRCALPHA,
        )

        rng = random.Random(
            config.TERRAIN_SEED + 1000
        )

        for _ in range(config.CRACK_COUNT):
            start_x = rng.randrange(texture_width)
            start_y = rng.randrange(texture_height)

            current_x = start_x
            current_y = start_y

            points = [(current_x, current_y)]

            for _ in range(rng.randint(3, 8)):
                current_x += rng.randint(-4, 4)
                current_y += rng.randint(-4, 4)

                current_x = max(
                    0,
                    min(texture_width - 1, current_x),
                )

                current_y = max(
                    0,
                    min(texture_height - 1, current_y),
                )

                points.append((current_x, current_y))

            pygame.draw.lines(
                crack_surface,
                (*config.CRACK_COLOR, 100),
                False,
                points,
                config.CRACK_WIDTH,
            )

        scaled_cracks = pygame.transform.scale(
            crack_surface,
            self.board_rect.size,
        )

        self.board_surface.blit(
            scaled_cracks,
            (0, 0),
        )

    # ==================================================
    # IRREGULAR EARTH BORDER
    # ==================================================

    def _create_earth_border(self) -> None:
        border = self.border_size

        width = self.board_rect.width + border * 2
        height = self.board_rect.height + border * 2

        self.border_surface = pygame.Surface(
            (width, height),
            pygame.SRCALPHA,
        )

        self.border_position = (
            self.board_rect.x - border,
            self.board_rect.y - border,
        )

        rng = random.Random(
            config.TERRAIN_SEED + 2500
        )

        points: list[tuple[int, int]] = []

        for x in range(0, width + 1, 12):
            points.append(
                (
                    min(x, width),
                    rng.randint(0, 8),
                )
            )

        for y in range(0, height + 1, 12):
            points.append(
                (
                    width - rng.randint(0, 8),
                    min(y, height),
                )
            )

        for x in range(width, -1, -12):
            points.append(
                (
                    max(x, 0),
                    height - rng.randint(0, 9),
                )
            )

        for y in range(height, -1, -12):
            points.append(
                (
                    rng.randint(0, 8),
                    max(y, 0),
                )
            )

        pygame.draw.polygon(
            self.border_surface,
            colors.BURNT_UMBER,
            points,
        )

        inner_rect = pygame.Rect(
            border,
            border,
            self.board_rect.width,
            self.board_rect.height,
        )

        pygame.draw.rect(
            self.border_surface,
            (0, 0, 0, 0),
            inner_rect,
        )

        soil_colors = (
            colors.BURNT_ASH,
            colors.DUSTY_TAN,
            colors.OLD_PARCHMENT,
            colors.BURNT_UMBER,
            colors.GRAVE_MIST,
            colors.MOSS_SHADOW,
        )

        for _ in range(950):
            x = rng.randrange(width)
            y = rng.randrange(height)

            if inner_rect.collidepoint(x, y):
                continue

            size = rng.choice((2, 3, 4, 5, 7))

            pygame.draw.rect(
                self.border_surface,
                rng.choice(soil_colors),
                (x, y, size, size),
            )

        for _ in range(35):
            x = rng.randrange(width)
            y = rng.randrange(height)

            if inner_rect.inflate(8, 8).collidepoint(x, y):
                continue

            stone_width = rng.randint(4, 11)
            stone_height = rng.randint(3, 7)

            pygame.draw.rect(
                self.border_surface,
                rng.choice(
                    (
                        colors.BURNT_ASH,
                        colors.DUSTY_TAN,
                        colors.ASHEN_SLATE,
                    )
                ),
                (x, y, stone_width, stone_height),
            )

        for _ in range(28):
            x = rng.randrange(width)
            y = rng.randrange(height)

            if inner_rect.collidepoint(x, y):
                continue

            crack_points = [(x, y)]

            current_x = x
            current_y = y

            for _ in range(rng.randint(2, 5)):
                current_x += rng.randint(-5, 5)
                current_y += rng.randint(-5, 5)

                crack_points.append(
                    (current_x, current_y)
                )

            pygame.draw.lines(
                self.border_surface,
                colors.BURNT_ASH,
                False,
                crack_points,
                1,
            )

    # ==================================================
    # BREATHING RED FLAME AURA
    # ==================================================

    def _draw_aura(self) -> None:
        pulse = (
            math.sin(
                self.elapsed * self.aura_speed
            ) + 1.0
        ) / 2.0

        intensity = (
            self.aura_intensity
            * (0.8 + pulse * 0.2)
        )

        radius = int(
            self.board_rect.width
            * (0.72 + pulse * 0.055)
        )

        center = self.board_rect.center

        aura_surface = pygame.Surface(
            (radius * 2 + 4, radius * 2 + 4),
            pygame.SRCALPHA,
        )

        local_center = (
            radius + 2,
            radius + 2,
        )

        for layer in range(36, 0, -1):
            layer_radius = int(
                radius * layer / 36
            )

            alpha = int(
                (37 - layer) * 1.65 * intensity
            )

            pygame.draw.circle(
                aura_surface,
                (
                    *colors.DRIED_BLOOD,
                    alpha,
                ),
                local_center,
                layer_radius,
            )

        pygame.draw.circle(
            aura_surface,
            (
                *colors.OXBLOOD,
                int(35 * intensity),
            ),
            local_center,
            int(radius * 0.55),
        )

        self.screen.blit(
            aura_surface,
            (
                center[0] - radius - 2,
                center[1] - radius - 2,
            ),
        )

    # ==================================================
    # DUST PARTICLES
    # ==================================================

    def _new_dust_particle(
        self,
        initial: bool = False,
    ) -> DustParticle:
        screen_width = self.screen.get_width()
        screen_height = self.screen.get_height()

        if initial:
            y = self.random.uniform(
                screen_height * 0.62,
                screen_height + 20,
            )
        else:
            y = screen_height + self.random.uniform(
                5,
                100,
            )

        return DustParticle(
            x=self.random.uniform(0, screen_width),
            y=y,
            speed=self.random.uniform(15.0, 48.0),
            drift=self.random.uniform(-12.0, 12.0),
            size=self.random.choice(
                (2, 2, 3, 3, 4, 5, 6)
            ),
            alpha=self.random.randint(40, 125),
            color=self.random.choice(self.dust_colors),
            phase=self.random.uniform(0.0, math.tau),
        )

    def _create_dust_particles(self) -> None:
        self.dust_particles = [
            self._new_dust_particle(initial=True)
            for _ in range(self.dust_count)
        ]

    def _update_dust(
        self,
        delta_time: float,
    ) -> None:
        screen_width = self.screen.get_width()

        for particle in self.dust_particles:
            particle.y -= (
                particle.speed * delta_time
            )

            particle.x += (
                particle.drift
                + math.sin(
                    self.elapsed * 0.9 + particle.phase
                ) * 7.0
            ) * delta_time

            if particle.y < -12:
                new_particle = self._new_dust_particle()

                particle.x = new_particle.x
                particle.y = new_particle.y
                particle.speed = new_particle.speed
                particle.drift = new_particle.drift
                particle.size = new_particle.size
                particle.alpha = new_particle.alpha
                particle.color = new_particle.color
                particle.phase = new_particle.phase

            if particle.x < -12:
                particle.x = screen_width + 5

            elif particle.x > screen_width + 12:
                particle.x = -5

    def _draw_dust(self) -> None:
        dust_surface = pygame.Surface(
            self.screen.get_size(),
            pygame.SRCALPHA,
        )

        for particle in self.dust_particles:
            flicker = (
                math.sin(
                    self.elapsed * 1.8 + particle.phase
                ) + 1.0
            ) / 2.0

            alpha = int(
                particle.alpha * (0.55 + flicker * 0.45)
            )

            pygame.draw.rect(
                dust_surface,
                (*particle.color, alpha),
                (
                    round(particle.x),
                    round(particle.y),
                    particle.size,
                    particle.size,
                ),
            )

        self.screen.blit(
            dust_surface,
            (0, 0),
        )

    # ==================================================
    # BOARD COORDINATES
    # ==================================================

    def _display_to_logical(
        self,
        row: int,
        col: int,
    ) -> tuple[int, int]:
        if self.player_side == "black":
            return config.BOARD_SIZE - 1 - row, col

        return row, col

    def _logical_to_display(
        self,
        row: int,
        col: int,
    ) -> tuple[int, int]:
        if self.player_side == "black":
            return config.BOARD_SIZE - 1 - row, col

        return row, col

    def _get_square_from_mouse(
        self,
        position: tuple[int, int],
    ) -> tuple[int, int] | None:
        if not self.board_rect.collidepoint(position):
            return None

        local_x = position[0] - self.board_rect.x
        local_y = position[1] - self.board_rect.y

        col = local_x // self.square_size
        row = local_y // self.square_size

        if not (
            0 <= row < config.BOARD_SIZE
            and 0 <= col < config.BOARD_SIZE
        ):
            return None

        return int(row), int(col)

    # ==================================================
    # PIECE SELECTION
    # ==================================================

    def handle_event(
        self,
        event: pygame.event.Event,
    ) -> None:
        if (
            self.fade_active
            or self.board_alpha < 255
            or self.piece_animation is not None
        ):
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.clear_selection()

            return

        if (
            event.type != pygame.MOUSEBUTTONDOWN
            or event.button != 1
        ):
            return

        display_position = self._get_square_from_mouse(
            event.pos,
        )

        if display_position is None:
            self.clear_selection()
            return

        logical_position = self._display_to_logical(
            *display_position,
        )

        if self.selected_piece is not None:
            if self.move_selected_piece(logical_position):
                return

        clicked_piece = self.game_state.get_piece(
            logical_position,
        )

        if clicked_piece is None:
            self.clear_selection()
            return

        if clicked_piece.color != self.game_state.current_turn:
            self.clear_selection()
            return

        if clicked_piece is self.selected_piece:
            self.clear_selection()
            return

        self.select_piece(clicked_piece)

    def select_piece(
        self,
        piece: BasePiece,
    ) -> None:
        self.selected_piece = piece

        self.legal_moves = self.rules.get_legal_moves(
            piece,
        )

    def clear_selection(self) -> None:
        self.selected_piece = None
        self.legal_moves.clear()

    # ==================================================
    # PIECE MOVEMENT
    # ==================================================

    def move_selected_piece(
        self,
        destination: tuple[int, int],
    ) -> bool:
        if self.selected_piece is None:
            return False

        move = next(
            (
                candidate
                for candidate in self.legal_moves
                if candidate.end == destination
            ),
            None,
        )

        if move is None:
            return False

        self.game_state.apply_move(move)

        self.clear_selection()

        return True

    # ==================================================
    # CINEMATIC PIECE ANIMATION
    # ==================================================

    def animate_move(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
        duration: float = 1.2,
    ) -> bool:
        if self.piece_animation is not None:
            return False

        piece = self.game_state.get_piece(start)

        if piece is None:
            return False

        if piece.color != self.game_state.current_turn:
            return False

        legal_moves = self.rules.get_legal_moves(piece)

        move = next(
            (
                candidate
                for candidate in legal_moves
                if candidate.end == end
            ),
            None,
        )

        if move is None:
            return False

        self.clear_selection()

        self.piece_animation = PieceAnimation(
            move=move,
            duration=max(0.001, duration),
        )

        return True

    def _update_piece_animation(
        self,
        delta_time: float,
    ) -> None:
        animation = self.piece_animation

        if animation is None:
            return

        animation.elapsed += delta_time

        if animation.elapsed < animation.duration:
            return

        # Apply the real chess move after animation.
        self.game_state.apply_move(animation.move)

        self.piece_animation = None

    def _draw_animated_piece(self) -> None:
        animation = self.piece_animation

        if animation is None:
            return

        move = animation.move

        progress = min(
            animation.elapsed / animation.duration,
            1.0,
        )

        # Smooth movement.
        progress = (
            progress
            * progress
            * (3.0 - 2.0 * progress)
        )

        start_row, start_col = self._logical_to_display(
            *move.start,
        )

        end_row, end_col = self._logical_to_display(
            *move.end,
        )

        current_row = (
            start_row
            + (end_row - start_row) * progress
        )

        current_col = (
            start_col
            + (end_col - start_col) * progress
        )

        image_key = (
            f"{move.piece.color.value}_"
            f"{move.piece.piece_type.value}"
        )

        image = self.piece_renderer.images.get(
            image_key,
        )

        if image is None:
            return

        center = (
            round(
                current_col * self.square_size
                + self.square_size / 2
            ),
            round(
                current_row * self.square_size
                + self.square_size / 2
            ),
        )

        image_rect = image.get_rect(
            center=center,
        )

        self.pieces_surface.blit(
            image,
            image_rect,
        )

    # ==================================================
    # SELECTION HIGHLIGHTS
    # ==================================================

    def _draw_selection(self) -> None:
        if self.selected_piece is None:
            return

        overlay = pygame.Surface(
            self.board_rect.size,
            pygame.SRCALPHA,
        )

        selected_row, selected_col = (
            self._logical_to_display(
                self.selected_piece.row,
                self.selected_piece.col,
            )
        )

        selected_rect = pygame.Rect(
            selected_col * self.square_size,
            selected_row * self.square_size,
            self.square_size,
            self.square_size,
        )

        pygame.draw.rect(
            overlay,
            (190, 145, 75, 85),
            selected_rect,
        )

        for move in self.legal_moves:
            row, col = self._logical_to_display(
                *move.end,
            )

            center = (
                col * self.square_size
                + self.square_size // 2,
                row * self.square_size
                + self.square_size // 2,
            )

            if move.is_capture:
                pygame.draw.circle(
                    overlay,
                    (180, 45, 40, 175),
                    center,
                    self.square_size // 2 - 5,
                    width=4,
                )
            else:
                pygame.draw.circle(
                    overlay,
                    (205, 175, 110, 145),
                    center,
                    max(5, self.square_size // 10),
                )

        self.screen.blit(
            overlay,
            self.board_rect.topleft,
        )

    # ==================================================
    # CHESS PIECES
    # ==================================================

    def _render_pieces(self) -> None:
        self.pieces_surface.fill((0, 0, 0, 0))

        animated_piece = None

        if self.piece_animation is not None:
            animated_piece = self.piece_animation.move.piece

        for piece in self.game_state.get_pieces():
            # Do not draw the animated piece at its old position.
            if piece is animated_piece:
                continue

            row, col = self._logical_to_display(
                piece.row,
                piece.col,
            )

            image_key = (
                f"{piece.color.value}_"
                f"{piece.piece_type.value}"
            )

            self.piece_renderer.draw_piece(
                self.pieces_surface,
                image_key,
                row,
                col,
            )

        self._draw_animated_piece()

    # ==================================================
    # UPDATE
    # ==================================================

    def update(self, delta_time: float) -> None:
        self.elapsed += delta_time

        self._update_fade(delta_time)
        self._update_dust(delta_time)
        self._update_piece_animation(delta_time)

    # ==================================================
    # DRAW
    # ==================================================

    def draw(self) -> None:
        if self.board_alpha <= 0:
            return

        # Render the entire chess scene into one surface.
        self.render_surface.fill((0, 0, 0, 0))

        original_screen = self.screen

        try:
            self.screen = self.render_surface

            # 1. Breathing flame behind everything.
            self._draw_aura()

            # 2. Rising dust.
            self._draw_dust()

            # 3. Rough soil around the board.
            if self.border_surface is not None:
                self.screen.blit(
                    self.border_surface,
                    self.border_position,
                )

            # 4. Chessboard.
            if self.board_surface is not None:
                self.screen.blit(
                    self.board_surface,
                    self.board_rect.topleft,
                )

            # 5. Selection highlights.
            self._draw_selection()

            # 6. Chess pieces.
            self._render_pieces()

            self.screen.blit(
                self.pieces_surface,
                self.board_rect.topleft,
            )

        finally:
            self.screen = original_screen

        # Fade the complete scene, including aura and particles.
        self.render_surface.set_alpha(
            self.board_alpha,
        )

        self.screen.blit(
            self.render_surface,
            (0, 0),
        )
