
import pygame

from the_final_edict.game.intro.intro import Intro


class NewGame:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen

    def start(self) -> Intro:
        return Intro(self.screen)
