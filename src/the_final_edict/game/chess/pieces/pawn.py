
from typing import TYPE_CHECKING

from collections.abc import Sequence

from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.piece_config import (
    PieceColor,
    PieceType,
)

if TYPE_CHECKING:
    from the_final_edict.game.chess.pieces.base_piece import BasePiece


class Pawn(BasePiece):
    def __init__(
        self,
        color: PieceColor,
        row: int,
        col: int,
    ) -> None:
        super().__init__(color, row, col)

    @property
    def piece_type(self) -> PieceType:
        return PieceType.PAWN

    @property
    def direction(self) -> int:
        return -1 if self.color == PieceColor.WHITE else 1

    @property
    def starting_row(self) -> int:
        return 6 if self.color == PieceColor.WHITE else 1

    def get_pseudo_legal_moves(
        self,
        board: Sequence[Sequence[BasePiece | None]],
    ) -> list[tuple[int, int]]:
        moves: list[tuple[int, int]] = []

        next_row = self.row + self.direction

        # Forward movement
        if not self.is_inside_board(next_row, self.col):
            return moves

        if board[next_row][self.col] is None:
            moves.append((next_row, self.col))

            # Initial two-square movement
            double_row = self.row + (2 * self.direction)

            if (
                not self.has_moved
                and self.row == self.starting_row
                and self.is_inside_board(double_row, self.col)
                and board[double_row][self.col] is None
            ):
                moves.append((double_row, self.col))

        # Diagonal captures
        for col_offset in (-1, 1):
            target_col = self.col + col_offset

            if not self.is_inside_board(next_row, target_col):
                continue

            target_piece = board[next_row][target_col]

            if (
                target_piece is not None
                and target_piece.color != self.color
            ):
                moves.append((next_row, target_col))

        return moves
