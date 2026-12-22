
from the_final_edict.game.chess.engine.move import Move, MoveType
from the_final_edict.game.chess.pieces.base_piece import BasePiece
from the_final_edict.game.chess.pieces.bishop import Bishop
from the_final_edict.game.chess.pieces.king import King
from the_final_edict.game.chess.pieces.knight import Knight
from the_final_edict.game.chess.pieces.pawn import Pawn
from the_final_edict.game.chess.pieces.piece_config import (
    BOARD_SIZE,
    PieceColor,
)
from the_final_edict.game.chess.pieces.queen import Queen
from the_final_edict.game.chess.pieces.rook import Rook


Board = list[list[BasePiece | None]]
Position = tuple[int, int]


class GameState:
    def __init__(self) -> None:
        self.board: Board = self._create_initial_board()

        self.current_turn: PieceColor = PieceColor.WHITE

        self.move_history: list[Move] = []

        self.captured_pieces: dict[
            PieceColor,
            list[BasePiece],
        ] = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    @staticmethod
    def _create_empty_board() -> Board:
        return [
            [None for _ in range(BOARD_SIZE)]
            for _ in range(BOARD_SIZE)
        ]

    def _create_initial_board(self) -> Board:
        board = self._create_empty_board()

        back_rank = (
            Rook,
            Knight,
            Bishop,
            Queen,
            King,
            Bishop,
            Knight,
            Rook,
        )

        # Black pieces
        for col, piece_class in enumerate(back_rank):
            board[0][col] = piece_class(
                PieceColor.BLACK,
                0,
                col,
            )

            board[1][col] = Pawn(
                PieceColor.BLACK,
                1,
                col,
            )

        # White pieces
        for col, piece_class in enumerate(back_rank):
            board[7][col] = piece_class(
                PieceColor.WHITE,
                7,
                col,
            )

            board[6][col] = Pawn(
                PieceColor.WHITE,
                6,
                col,
            )

        return board

    def setup_cinematic_position(self) -> None:
        """Prepare the three-piece checkmate cinematic position."""

        self.board = self._create_empty_board()

        # Black king: a8
        black_king = King(
            PieceColor.BLACK,
            0,
            0,
        )

        # White king: c6
        white_king = King(
            PieceColor.WHITE,
            2,
            2,
        )

        # White queen: b6
        white_queen = Queen(
            PieceColor.WHITE,
            2,
            1,
        )

        self.board[0][0] = black_king
        self.board[2][2] = white_king
        self.board[2][1] = white_queen

        # White makes the cinematic move.
        self.current_turn = PieceColor.WHITE

        # Reset previous game records.
        self.move_history.clear()

        self.captured_pieces = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    def get_piece(
        self,
        position: Position,
    ) -> BasePiece | None:
        row, col = position

        if not BasePiece.is_inside_board(row, col):
            return None

        return self.board[row][col]

    def get_pieces(
        self,
        color: PieceColor | None = None,
    ) -> list[BasePiece]:
        pieces: list[BasePiece] = []

        for row in self.board:
            for piece in row:
                if piece is None:
                    continue

                if color is None or piece.color == color:
                    pieces.append(piece)

        return pieces

    def apply_move(self, move: Move) -> None:
        from the_final_edict.game.chess.engine.rules import Rules

        if move.move_type not in (
            MoveType.NORMAL,
            MoveType.CAPTURE,
        ):
            raise ValueError(
                "Special moves are not supported yet."
            )

        piece = self.get_piece(move.start)

        if piece is None or piece is not move.piece:
            raise ValueError(
                "The moving piece is not at the start position."
            )

        if piece.color != self.current_turn:
            raise ValueError(
                "It is not this piece's turn."
            )

        rules = Rules(self)

        legal_move = next(
            (
                candidate
                for candidate in rules.get_legal_moves(piece)
                if candidate.end == move.end
            ),
            None,
        )

        if legal_move is None:
            raise ValueError("Illegal move.")

        start_row, start_col = legal_move.start
        end_row, end_col = legal_move.end

        captured_piece = legal_move.captured_piece

        # Update board positions.
        self.board[start_row][start_col] = None
        self.board[end_row][end_col] = piece

        piece.move_to(end_row, end_col)

        # Record captured piece.
        if captured_piece is not None:
            self.captured_pieces[captured_piece.color].append(
                captured_piece
            )

        # Record the validated move.
        self.move_history.append(legal_move)

        # Switch player turn.
        self.current_turn = (
            PieceColor.BLACK
            if self.current_turn == PieceColor.WHITE
            else PieceColor.WHITE
        )

    def is_in_check(self, color: PieceColor) -> bool:
        from the_final_edict.game.chess.engine.rules import Rules

        return Rules(self).is_in_check(color)

    def is_checkmate(self, color: PieceColor) -> bool:
        from the_final_edict.game.chess.engine.rules import Rules

        return Rules(self).is_checkmate(color)

    def is_stalemate(self, color: PieceColor) -> bool:
        from the_final_edict.game.chess.engine.rules import Rules

        return Rules(self).is_stalemate(color)

    def is_game_over(self) -> bool:
        return (
            self.is_checkmate(self.current_turn)
            or self.is_stalemate(self.current_turn)
        )
