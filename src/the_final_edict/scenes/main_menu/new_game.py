
import pygame

from the_final_edict.game.chess.scenes.chess_scene import (
    ChessScene,
)
from the_final_edict.game.intro.intro import Intro
from the_final_edict.scenes.splash.base_scene import BaseScene


class NewGameScene(BaseScene):
    def __init__(self, screen: pygame.Surface) -> None:
        super().__init__(screen)

        self.intro = Intro(screen)
        self.chess_scene: ChessScene | None = None

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.chess_scene is None:
            self.intro.handle_event(event)
        else:
            self.chess_scene.handle_event(event)

    def update(self, delta_time: float) -> None:
        if self.chess_scene is None:
            self.intro.update(delta_time)

            if self.intro.finished:
                self.chess_scene = ChessScene(self.screen)
        else:
            self.chess_scene.update(delta_time)

    def render(self) -> None:
        if self.chess_scene is None:
            self.intro.render()
        else:
            self.chess_scene.render()


class NewGame:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen

    def start(self) -> NewGameScene:
        return NewGameScene(self.screen)
