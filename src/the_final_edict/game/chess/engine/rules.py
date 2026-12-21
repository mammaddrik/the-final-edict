
from the_final_edict.game.chess.engine.game_state import GameState
from the_final_edict.game.chess.engine.move import Move, MoveType
from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.piece_config import (
    PieceColor,
    PieceType,
)


Position = tuple[int, int]


class Rules:
    SLIDING_DIRECTIONS: dict[
        PieceType,
        tuple[Position, ...],
    ] = {
        PieceType.ROOK: (
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
        ),
        PieceType.BISHOP: (
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        ),
        PieceType.QUEEN: (
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        ),
    }

    KNIGHT_OFFSETS: tuple[Position, ...] = (
        (-2, -1),
        (-2, 1),
        (-1, -2),
        (-1, 2),
        (1, -2),
        (1, 2),
        (2, -1),
        (2, 1),
    )

    KNIGHT_ATTACK_OFFSETS: tuple[Position, ...] = (
        (1, 2),
        (2, 1),
    )

    KING_OFFSETS: tuple[Position, ...] = (
        (-1, -1),
        (-1, 0),
        (-1, 1),
        (0, -1),
        (0, 1),
        (1, -1),
        (1, 0),
        (1, 1),
    )

    def __init__(self, game_state: GameState) -> None:
        self.game_state = game_state

    def get_legal_moves(
        self,
        piece: BasePiece,
        enforce_turn: bool = True,
    ) -> list[Move]:
        if self.game_state.get_piece(piece.position) is not piece:
            return []

        if enforce_turn and piece.color != self.game_state.current_turn:
            return []

        moves: list[Move] = []

        for destination in piece.get_pseudo_legal_moves(
            self.game_state.board
        ):
            target_piece = self.game_state.get_piece(destination)

            if (
                target_piece is not None
                and target_piece.piece_type == PieceType.KING
            ):
                continue

            move_type = (
                MoveType.CAPTURE
                if target_piece is not None
                else MoveType.NORMAL
            )

            move = Move(
                piece=piece,
                start=piece.position,
                end=destination,
                captured_piece=target_piece,
                move_type=move_type,
            )

            if not self._leaves_king_in_check(move):
                moves.append(move)

        return moves

    def get_all_legal_moves(
        self,
        color: PieceColor | None = None,
    ) -> list[Move]:
        moving_color = (
            color
            if color is not None
            else self.game_state.current_turn
        )

        moves: list[Move] = []

        for piece in self.game_state.get_pieces(moving_color):
            moves.extend(
                self.get_legal_moves(
                    piece,
                    enforce_turn=False,
                )
            )

        return moves

    def is_legal_move(self, move: Move) -> bool:
        return any(
            legal_move.start == move.start
            and legal_move.end == move.end
            and legal_move.piece is move.piece
            for legal_move in self.get_legal_moves(move.piece)
        )

    def is_square_attacked(
        self,
        position: Position,
        by_color: PieceColor,
    ) -> bool:
        target_row, target_col = position

        for piece in self.game_state.get_pieces(by_color):
            row_difference = target_row - piece.row
            col_difference = target_col - piece.col

            if piece.piece_type == PieceType.PAWN:
                direction = (
                    -1 if piece.color == PieceColor.WHITE else 1
                )

                if (
                    row_difference == direction
                    and abs(col_difference) == 1
                ):
                    return True

            elif piece.piece_type == PieceType.KNIGHT:
                if (
                    abs(row_difference),
                    abs(col_difference),
                ) in self.KNIGHT_ATTACK_OFFSETS:
                    return True

            elif piece.piece_type == PieceType.KING:
                if (
                    max(
                        abs(row_difference),
                        abs(col_difference),
                    ) == 1
                ):
                    return True

            elif piece.piece_type in self.SLIDING_DIRECTIONS:
                if self._attacks_along_ray(
                    piece,
                    position,
                    self.SLIDING_DIRECTIONS[piece.piece_type],
                ):
                    return True

        return False

    def _attacks_along_ray(
        self,
        piece: BasePiece,
        target: Position,
        directions: tuple[Position, ...],
    ) -> bool:
        target_row, target_col = target

        for row_direction, col_direction in directions:
            row = piece.row + row_direction
            col = piece.col + col_direction

            while BasePiece.is_inside_board(row, col):
                if (row, col) == (target_row, target_col):
                    return True

                if self.game_state.board[row][col] is not None:
                    break

                row += row_direction
                col += col_direction

        return False

    def is_in_check(self, color: PieceColor) -> bool:
        king = next(
            (
                piece
                for piece in self.game_state.get_pieces(color)
                if piece.piece_type == PieceType.KING
            ),
            None,
        )

        if king is None:
            return False

        opponent_color = (
            PieceColor.BLACK
            if color == PieceColor.WHITE
            else PieceColor.WHITE
        )

        return self.is_square_attacked(
            king.position,
            opponent_color,
        )

    def is_checkmate(self, color: PieceColor) -> bool:
        return (
            self.is_in_check(color)
            and not self.get_all_legal_moves(color)
        )

    def is_stalemate(self, color: PieceColor) -> bool:
        return (
            not self.is_in_check(color)
            and not self.get_all_legal_moves(color)
        )

    def _leaves_king_in_check(self, move: Move) -> bool:
        piece = move.piece
        start_row, start_col = move.start
        end_row, end_col = move.end

        original_board = self.game_state.board
        original_position = piece.position
        original_has_moved = piece.has_moved

        simulated_board = [
            row.copy()
            for row in original_board
        ]

        simulated_board[start_row][start_col] = None
        simulated_board[end_row][end_col] = piece

        try:
            self.game_state.board = simulated_board
            piece.row = end_row
            piece.col = end_col
            piece.has_moved = True

            return self.is_in_check(piece.color)

        finally:
            self.game_state.board = original_board
            piece.row, piece.col = original_position
            piece.has_moved = original_has_moved
