
from pathlib import Path

import pygame

from the_final_edict.config import assets, colors
from the_final_edict.game.chess.board.chessboard import ChessBoard
from the_final_edict.game.chess.pieces.piece_config import PieceColor
from the_final_edict.game.dialogue.dialogue_box import DialogueBox
from the_final_edict.game.dialogue.dialogue_manager import (
    DialogueManager,
)
from the_final_edict.scenes.splash.base_scene import BaseScene


class ChessScene(BaseScene):
    FADE_DURATION = 1.5
    FINAL_MOVE_DURATION = 1.2

    BATTLE_START_INDEX = 14
    BOARD_REAPPEAR_INDEX = 26
    FINAL_DIALOGUE_INDEX = 39

    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.chessboard = ChessBoard(
            screen,
            player_side="black",
        )

        self.dialogue_manager: DialogueManager | None = None
        self.dialogue_box: DialogueBox | None = None

        self.dialogue_started = False
        self.last_dialogue_index = 0

        self.dialogue_file = (
            Path(__file__).resolve().parents[2]
            / "dialogue"
            / "dialogues"
            / "kings_intro.json"
        )

        # Battle music
        self.battle_music_started = False

        # Final cinematic move
        self.final_position_prepared = False
        self.final_move_started = False
        self.final_move_elapsed = 0.0
        self.final_move_completed = False

        # Final transition
        self.final_fade_started = False

    def _start_dialogue(self) -> None:
        self.dialogue_manager = DialogueManager(
            self.dialogue_file,
        )

        self.dialogue_box = DialogueBox(
            self.screen,
            self.dialogue_manager,
        )

        self.dialogue_started = True
        self.last_dialogue_index = (
            self.dialogue_manager.current_index
        )

    def _start_battle_music(self) -> None:
        if self.battle_music_started:
            return

        pygame.mixer.music.load(str(assets.BATTLE_SOUND))
        pygame.mixer.music.play()

        self.battle_music_started = True

    def _prepare_final_position(self) -> None:
        if self.final_position_prepared:
            return

        self.chessboard.game_state.setup_cinematic_position()

        self.final_position_prepared = True

    def _start_final_move(self) -> None:
        if self.final_move_started:
            return

        self.chessboard.animate_move(
            start=(2, 1),
            end=(1, 1),
            duration=self.FINAL_MOVE_DURATION,
        )

        self.final_move_started = True
        self.final_move_elapsed = 0.0

    def _handle_dialogue_change(self) -> None:
        if self.dialogue_manager is None:
            return

        current_index = self.dialogue_manager.current_index

        if current_index == self.last_dialogue_index:
            return

        self.last_dialogue_index = current_index

        # Dialogue 14:
        # The battlefield begins to disappear.
        if current_index == self.BATTLE_START_INDEX:
            self.chessboard.start_fade_out(
                self.FADE_DURATION,
            )

        # Dialogue 27:
        # The battlefield appears again.
        elif current_index == self.BOARD_REAPPEAR_INDEX:
            self.chessboard.start_fade_in(
                self.FADE_DURATION,
            )

        # Dialogue 40:
        # Prepare the final checkmate position.
        elif current_index == self.FINAL_DIALOGUE_INDEX:
            self._prepare_final_position()

    def _update_final_move(self, delta_time: float) -> None:
        if self.dialogue_box is None:
            return

        if not self.final_position_prepared:
            return

        if self.final_move_completed:
            return

        # Wait until the final dialogue has been fully displayed.
        dialogue_text = self.dialogue_box.current_dialogue_text

        if (
            self.dialogue_box.visible_characters
            < len(dialogue_text)
        ):
            return

        self._start_final_move()

        if not self.final_move_started:
            return

        self.final_move_elapsed += delta_time

        if self.final_move_elapsed >= self.FINAL_MOVE_DURATION:
            self.final_move_completed = True

            is_checkmate = (
                self.chessboard.game_state.is_checkmate(
                    PieceColor.BLACK,
                )
            )

            if not is_checkmate:
                raise RuntimeError(
                    "The cinematic move did not produce checkmate."
                )

    def _update_final_transition(self) -> None:
        if self.dialogue_box is None:
            return

        # Start fading the board only after the final move.
        if (
            self.dialogue_box.closing
            and self.final_move_completed
            and not self.final_fade_started
        ):
            self.chessboard.start_fade_out(
                self.FADE_DURATION,
            )

            self.final_fade_started = True

        # Finish this scene after both closing animations.
        if (
            self.final_fade_started
            and self.dialogue_box.finished
            and self.chessboard.board_alpha <= 0
        ):
            self.finished = True

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.finished:
            return

        if self.dialogue_box is None:
            return

        # All player input is blocked during the story sequence.
        self.dialogue_box.handle_event(event)

    def update(self, delta_time: float) -> None:
        self.chessboard.update(delta_time)

        # Start the story after the initial board fade-in.
        if (
            not self.dialogue_started
            and self.chessboard.board_alpha >= 255
        ):
            self._start_dialogue()

        if self.dialogue_box is None:
            return

        self.dialogue_box.update(delta_time)

        # Detect dialogue transitions.
        self._handle_dialogue_change()

        # Start battle music after the board has disappeared.
        if (
            self.dialogue_manager is not None
            and self.dialogue_manager.current_index
            == self.BATTLE_START_INDEX
            and self.chessboard.board_alpha <= 0
        ):
            self._start_battle_music()

        # Handle the final queen move.
        self._update_final_move(delta_time)

        # Handle the final scene fade-out.
        self._update_final_transition()

    def render(self) -> None:
        self.screen.fill(colors.ABYSS)

        self.chessboard.draw()

        if self.dialogue_box is not None:
            self.dialogue_box.render()
