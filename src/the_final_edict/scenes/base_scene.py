
from abc import ABC, abstractmethod

import pygame


class BaseScene(ABC):
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.finished = False

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    @abstractmethod
    def update(self, delta_time: float) -> None:
        pass

    @abstractmethod
    def render(self) -> None:
        pass
