
import pygame

from the_final_edict.config import assets


class PieceRenderer:
    def __init__(self, square_size: int) -> None:
        self.square_size = square_size

        self.max_piece_width = round(square_size * 0.78)
        self.max_piece_height = round(square_size * 0.90)

        self.images: dict[str, pygame.Surface] = {}

        self._load_pieces()

    def _load_image(self, name: str, path: str) -> None:
        image = pygame.image.load(path).convert_alpha()

        original_width, original_height = image.get_size()

        scale = min(
            self.max_piece_width / original_width,
            self.max_piece_height / original_height,
        )

        new_size = (
            max(1, round(original_width * scale)),
            max(1, round(original_height * scale)),
        )

        resized_image = pygame.transform.scale(
            image,
            new_size,
        )

        self.images[name] = resized_image

    def _load_pieces(self) -> None:
        piece_paths = {
            "black_pawn": assets.BLACK_PAWN,
            "black_rook": assets.BLACK_ROOK,
            "black_knight": assets.BLACK_KNIGHT,
            "black_bishop": assets.BLACK_BISHOP,
            "black_queen": assets.BLACK_QUEEN,
            "black_king": assets.BLACK_KING,
            "white_pawn": assets.WHITE_PAWN,
            "white_rook": assets.WHITE_ROOK,
            "white_knight": assets.WHITE_KNIGHT,
            "white_bishop": assets.WHITE_BISHOP,
            "white_queen": assets.WHITE_QUEEN,
            "white_king": assets.WHITE_KING,
        }

        for name, path in piece_paths.items():
            self._load_image(name, str(path))

    def draw_piece(
        self,
        surface: pygame.Surface,
        piece: str,
        row: int,
        col: int,
    ) -> None:
        image = self.images.get(piece)

        if image is None:
            return

        x = col * self.square_size
        y = row * self.square_size

        rect = image.get_rect(
            center=(
                x + self.square_size // 2,
                y + self.square_size // 2,
            )
        )

        surface.blit(image, rect)
