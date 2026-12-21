
from collections.abc import Sequence

from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.piece_config import (
    PieceColor,
    PieceType,
)


class Queen(BasePiece):
    DIRECTIONS: tuple[tuple[int, int], ...] = (
        (-1, 0),   # Up
        (1, 0),    # Down
        (0, -1),   # Left
        (0, 1),    # Right
        (-1, -1),  # Up-left
        (-1, 1),   # Up-right
        (1, -1),   # Down-left
        (1, 1),    # Down-right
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
        return PieceType.QUEEN

    def get_pseudo_legal_moves(
        self,
        board: Sequence[Sequence[BasePiece | None]],
    ) -> list[tuple[int, int]]:
        moves: list[tuple[int, int]] = []

        for row_direction, col_direction in self.DIRECTIONS:
            target_row = self.row + row_direction
            target_col = self.col + col_direction

            while self.is_inside_board(target_row, target_col):
                target_piece = board[target_row][target_col]

                if target_piece is None:
                    moves.append((target_row, target_col))
                else:
                    if target_piece.color != self.color:
                        moves.append((target_row, target_col))

                    # Queen cannot move through another piece.
                    break

                target_row += row_direction
                target_col += col_direction

        return moves
