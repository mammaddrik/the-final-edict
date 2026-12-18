
import pygame

from the_final_edict.config import colors
from the_final_edict.game.chess.board.chessboard import (
    ChessBoard,
)
from the_final_edict.scenes.splash.base_scene import BaseScene


class ChessScene(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.chessboard = ChessBoard(
            screen,
            player_side="black",
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, delta_time: float) -> None:
        self.chessboard.update(delta_time)

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)
        self.chessboard.draw()
