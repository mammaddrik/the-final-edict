
from collections.abc import Sequence

from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.piece_config import (
    PieceColor,
    PieceType,
)


class Knight(BasePiece):
    MOVE_OFFSETS: tuple[tuple[int, int], ...] = (
        (-2, -1),
        (-2, 1),
        (-1, -2),
        (-1, 2),
        (1, -2),
        (1, 2),
        (2, -1),
        (2, 1),
    )

    def __init__(
        self,
        color: PieceColor,
        row: int,
        col: int,
    ) -> None:
        super().__init__(color, row, col)

    @property
    def piece_type(self) -> PieceType:
        return PieceType.KNIGHT

    def get_pseudo_legal_moves(
        self,
        board: Sequence[Sequence[BasePiece | None]],
    ) -> list[tuple[int, int]]:
        moves: list[tuple[int, int]] = []

        for row_offset, col_offset in self.MOVE_OFFSETS:
            target_row = self.row + row_offset
            target_col = self.col + col_offset

            if not self.is_inside_board(target_row, target_col):
                continue

            target_piece = board[target_row][target_col]

            if (
                target_piece is None
                or target_piece.color != self.color
            ):
                moves.append((target_row, target_col))

        return moves
