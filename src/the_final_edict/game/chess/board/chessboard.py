
import math
import random
from dataclasses import dataclass

import pygame

from the_final_edict.config import colors
from the_final_edict.game.chess.board import board_config as config
from the_final_edict.game.chess.board.square import Square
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

        # Board fade
        self.fade_duration = 7.0
        self.board_alpha = 0

        # Board layout
        self.square_size = 0
        self.board_rect = pygame.Rect(0, 0, 0, 0)

        self.squares: list[Square] = []
        self.board_surface: pygame.Surface | None = None

        self.random = random.Random(config.TERRAIN_SEED)

        # Aura animation
        self.aura_speed = 0.85
        self.aura_intensity = 1.0

        # Irregular soil border
        self.border_size = 24
        self.border_surface: pygame.Surface | None = None
        self.border_position = (0, 0)

        # Dust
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

        self._calculate_layout()
        self._create_squares()
        self._create_board_surface()
        self._create_earth_border()
        self._create_dust_particles()

        # Chess pieces
        self.piece_renderer = PieceRenderer(
            self.square_size,
        )

        self.pieces_surface = pygame.Surface(
            self.board_rect.size,
            pygame.SRCALPHA,
        )

        self._create_initial_pieces()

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
            math.sin(self.elapsed * 0.75) + 1.0
        ) / 2.0

        intensity = 0.8 + pulse * 0.2

        radius = int(
            self.board_rect.width * (
                0.72 + pulse * 0.055
            )
        )

        center = self.board_rect.center

        aura_surface = pygame.Surface(
            (radius * 2 + 4, radius * 2 + 4),
            pygame.SRCALPHA,
        )

        local_center = (radius + 2, radius + 2)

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
    # CHESS PIECES
    # ==================================================

    def _create_initial_pieces(self) -> None:
        black_back_rank = (
            "black_rook",
            "black_knight",
            "black_bishop",
            "black_queen",
            "black_king",
            "black_bishop",
            "black_knight",
            "black_rook",
        )

        white_back_rank = (
            "white_rook",
            "white_knight",
            "white_bishop",
            "white_queen",
            "white_king",
            "white_bishop",
            "white_knight",
            "white_rook",
        )

        if self.player_side == "black":
            black_back_row = 7
            black_pawn_row = 6
            white_back_row = 0
            white_pawn_row = 1
        else:
            black_back_row = 0
            black_pawn_row = 1
            white_back_row = 7
            white_pawn_row = 6

        for col in range(config.BOARD_SIZE):
            self.piece_renderer.draw_piece(
                self.pieces_surface,
                black_back_rank[col],
                black_back_row,
                col,
            )

            self.piece_renderer.draw_piece(
                self.pieces_surface,
                "black_pawn",
                black_pawn_row,
                col,
            )

            self.piece_renderer.draw_piece(
                self.pieces_surface,
                white_back_rank[col],
                white_back_row,
                col,
            )

            self.piece_renderer.draw_piece(
                self.pieces_surface,
                "white_pawn",
                white_pawn_row,
                col,
            )

    # ==================================================
    # UPDATE
    # ==================================================

    def update(self, delta_time: float) -> None:
        self.elapsed += delta_time

        progress = min(
            self.elapsed / self.fade_duration,
            1.0,
        )

        self.board_alpha = round(
            progress * 255
        )

        self._update_dust(delta_time)

    # ==================================================
    # DRAW
    # ==================================================

    def draw(self) -> None:
        # 1. Breathing flame behind everything
        self._draw_aura()

        # 2. Rising dust
        self._draw_dust()

        # 3. Rough soil around the board
        if self.border_surface is not None:
            self.screen.blit(
                self.border_surface,
                self.border_position,
            )

        # 4. Chessboard
        if self.board_surface is None:
            return

        self.board_surface.set_alpha(
            self.board_alpha,
        )

        self.screen.blit(
            self.board_surface,
            self.board_rect.topleft,
        )

        # 5. Chess pieces
        self.pieces_surface.set_alpha(
            self.board_alpha,
        )

        self.screen.blit(
            self.pieces_surface,
            self.board_rect.topleft,
        )
