
from dataclasses import dataclass
from enum import Enum

from the_final_edict.game.chess.pieces.base_piece import BasePiece


class MoveType(str, Enum):
    NORMAL = "normal"
    CAPTURE = "capture"
    CASTLING = "castling"
    EN_PASSANT = "en_passant"
    PROMOTION = "promotion"


@dataclass(frozen=True, slots=True)
class Move:
    piece: BasePiece
    start: tuple[int, int]
    end: tuple[int, int]
    captured_piece: BasePiece | None = None
    move_type: MoveType = MoveType.NORMAL
    promotion: str | None = None

    @property
    def is_capture(self) -> bool:
        return self.captured_piece is not None

    @property
    def start_row(self) -> int:
        return self.start[0]

    @property
    def start_col(self) -> int:
        return self.start[1]

    @property
    def end_row(self) -> int:
        return self.end[0]

    @property
    def end_col(self) -> int:
        return self.end[1]

    @property
    def is_special_move(self) -> bool:
        return self.move_type != MoveType.NORMAL
