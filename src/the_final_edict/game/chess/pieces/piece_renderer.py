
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
            round(original_width * scale),
            round(original_height * scale),
        )

        self.images[name] = pygame.transform.scale(image, new_size)

    def _load_pieces(self) -> None:
        piece_paths = {
            "black_pawn": assets.BLACK_PAWN,
            "black_rook": assets.BLACK_ROOK,
            "white_pawn": assets.WHITE_PAWN,
            "white_rook": assets.WHITE_ROOK,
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
