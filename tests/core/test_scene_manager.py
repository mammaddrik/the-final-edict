
from unittest.mock import MagicMock, call

import pygame

from the_final_edict.core.scene_manager import SceneManager
from the_final_edict.scenes.splash.base_scene import BaseScene


def create_mock_scene() -> MagicMock:
    return MagicMock(spec=BaseScene)


def test_initial_scene() -> None:
    scene = create_mock_scene()

    manager = SceneManager(scene)

    assert manager.current_scene is scene


def test_handle_event() -> None:
    scene = create_mock_scene()
    manager = SceneManager(scene)

    event = pygame.event.Event(
        pygame.KEYDOWN,
        key=pygame.K_SPACE,
    )

    manager.handle_event(event)

    assert scene.handle_event.call_args_list == [call(event)]


def test_update() -> None:
    scene = create_mock_scene()
    manager = SceneManager(scene)

    delta_time = 0.016

    manager.update(delta_time)

    assert scene.update.call_args_list == [call(delta_time)]


def test_render() -> None:
    scene = create_mock_scene()
    manager = SceneManager(scene)

    manager.render()

    assert scene.render.call_args_list == [call()]


def test_change_scene() -> None:
    initial_scene = create_mock_scene()
    new_scene = create_mock_scene()

    manager = SceneManager(initial_scene)
    manager.change_scene(new_scene)

    assert manager.current_scene is new_scene
