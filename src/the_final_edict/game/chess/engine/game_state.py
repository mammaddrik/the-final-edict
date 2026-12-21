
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

        self.current_turn = PieceColor.WHITE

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
        start_row, start_col = move.start
        end_row, end_col = move.end

        if not BasePiece.is_inside_board(start_row, start_col):
            raise ValueError("Move starts outside the board.")

        if not BasePiece.is_inside_board(end_row, end_col):
            raise ValueError("Move ends outside the board.")

        if move.start == move.end:
            raise ValueError("Start and end positions must differ.")

        piece = self.board[start_row][start_col]

        if piece is None or piece is not move.piece:
            raise ValueError("The moving piece is not at the start position.")

        if piece.color != self.current_turn:
            raise ValueError("It is not this piece's turn.")

        target_piece = self.board[end_row][end_col]

        if target_piece is not move.captured_piece:
            raise ValueError("Captured piece does not match the board.")

        if (
            target_piece is not None
            and target_piece.color == piece.color
        ):
            raise ValueError("Cannot capture a piece of the same color.")

        if move.move_type == MoveType.CAPTURE and target_piece is None:
            raise ValueError("Capture move requires a target piece.")

        if move.move_type == MoveType.NORMAL and target_piece is not None:
            raise ValueError("Normal move cannot capture a piece.")

        # Update board positions.
        self.board[start_row][start_col] = None
        self.board[end_row][end_col] = piece

        piece.move_to(end_row, end_col)

        if target_piece is not None:
            self.captured_pieces[target_piece.color].append(
                target_piece
            )

        self.move_history.append(move)

        self.current_turn = (
            PieceColor.BLACK
            if self.current_turn == PieceColor.WHITE
            else PieceColor.WHITE
        )

    def is_game_over(self) -> bool:
        return not any(
            piece.piece_type.value == "king"
            for piece in self.get_pieces()
        )
