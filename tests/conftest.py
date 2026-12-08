
import os
from collections.abc import Generator

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import pytest


@pytest.fixture
def pygame_setup() -> Generator[None, None, None]:
    pygame.init()
    pygame.display.set_mode((1280, 720))

    yield

    pygame.quit()


@pytest.fixture
def screen(pygame_setup: None) -> pygame.Surface:
    return pygame.Surface((1280, 720))
