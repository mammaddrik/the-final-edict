
import pygame

from the_final_edict.scenes.splash.base_scene import BaseScene


class SceneManager:
    def __init__(self, initial_scene: BaseScene) -> None:
        self.current_scene = initial_scene

    def handle_event(self, event: pygame.event.Event) -> None:
        self.current_scene.handle_event(event)

    def update(self, delta_time: float) -> None:
        self.current_scene.update(delta_time)

    def render(self) -> None:
        self.current_scene.render()

    def change_scene(self, new_scene: BaseScene) -> None:
        self.current_scene = new_scene
