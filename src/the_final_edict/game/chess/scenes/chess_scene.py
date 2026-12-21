
from pathlib import Path

import pygame

from the_final_edict.config import colors
from the_final_edict.game.chess.board.chessboard import ChessBoard
from the_final_edict.game.dialogue.dialogue_box import DialogueBox
from the_final_edict.game.dialogue.dialogue_manager import (
    DialogueManager,
)
from the_final_edict.scenes.splash.base_scene import BaseScene


class ChessScene(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.chessboard = ChessBoard(
            screen,
            player_side="black",
        )

        self.dialogue_manager: DialogueManager | None = None
        self.dialogue_box: DialogueBox | None = None

        self.dialogue_started = False

        self.dialogue_file = (
            Path(__file__).resolve().parents[2]
            / "dialogue"
            / "dialogues"
            / "kings_intro.json"
        )

    def _start_dialogue(self) -> None:
        self.dialogue_manager = DialogueManager(
            self.dialogue_file,
        )

        self.dialogue_box = DialogueBox(
            self.screen,
            self.dialogue_manager,
        )

        self.dialogue_started = True

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.dialogue_box is None:
            return

        if not self.dialogue_box.finished:
            self.dialogue_box.handle_event(event)
            return

        self.chessboard.handle_event(event)

    def update(self, delta_time: float) -> None:
        self.chessboard.update(delta_time)

        # Start dialogue after the chessboard fade-in.
        if (
            not self.dialogue_started
            and self.chessboard.board_alpha >= 255
        ):
            self._start_dialogue()

        if self.dialogue_box is not None:
            self.dialogue_box.update(delta_time)

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)

        self.chessboard.draw()

        if self.dialogue_box is not None:
            self.dialogue_box.render()
