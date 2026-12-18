
import pygame


class Square:
    def __init__(
        self,
        rect: pygame.Rect,
        row: int,
        col: int,
        color: tuple[int, int, int],
        seed: int,
    ) -> None:
        self.rect = rect
        self.row = row
        self.col = col
        self.color = color
        self.seed = seed

    def draw(self, surface: pygame.Surface) -> None:
        # Slight overlap prevents black seams between squares.
        pygame.draw.rect(
            surface,
            self.color,
            self.rect.inflate(1, 1),
        )
