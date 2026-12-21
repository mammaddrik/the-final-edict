
from abc import ABC, abstractmethod

from the_final_edict.game.chess.pieces.piece_config import (
    BOARD_SIZE,
    PIECE_VALUES,
    PieceColor,
    PieceType,
)


class BasePiece(ABC):
    def __init__(
        self,
        color: PieceColor,
        row: int,
        col: int,
    ) -> None:
        self.color = color
        self.row = row
        self.col = col
        self.has_moved = False

    @property
    @abstractmethod
    def piece_type(self) -> PieceType:
        pass

    @property
    def position(self) -> tuple[int, int]:
        return self.row, self.col

    @property
    def is_white(self) -> bool:
        return self.color == PieceColor.WHITE

    @property
    def is_black(self) -> bool:
        return self.color == PieceColor.BLACK

    @property
    def value(self) -> int:
        return PIECE_VALUES[self.piece_type]

    def move_to(self, row: int, col: int) -> None:
        self.row = row
        self.col = col
        self.has_moved = True

    @staticmethod
    def is_inside_board(row: int, col: int) -> bool:
        return (
            0 <= row < BOARD_SIZE
            and 0 <= col < BOARD_SIZE
        )

    def __repr__(self) -> str:
        return (
            f"{self.color.value}_{self.piece_type.value}"
            f"({self.row}, {self.col})"
        )
