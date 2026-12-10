
import pygame

from the_final_edict.config import colors
from the_final_edict.core.scene_manager import SceneManager
from the_final_edict.database import (
    initialize_database,
    is_license_accepted,
)
from the_final_edict.scenes.main_menu.main_menu import MainMenu
from the_final_edict.scenes.splash.developer_splash import DeveloperSplash
from the_final_edict.scenes.splash.game_splash import GameSplash
from the_final_edict.scenes.splash.license_splash import LicenseSplash
from the_final_edict.scenes.splash.pygame_splash import PygameSplash


def main() -> None:
    pygame.init()

    try:
        initialize_database()

        screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption("The Final Edict")
        screen.fill(colors.BLACK)

        clock = pygame.time.Clock()

        scene_manager = SceneManager(
            DeveloperSplash(screen)
        )

        running = True

        while running:
            delta_time = clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    scene_manager.handle_event(event)

            if not running:
                break

            scene_manager.update(delta_time)

            if scene_manager.current_scene.finished:
                current_scene = scene_manager.current_scene

                if isinstance(current_scene, DeveloperSplash):
                    scene_manager.change_scene(
                        PygameSplash(screen)
                    )

                elif isinstance(current_scene, PygameSplash):
                    if is_license_accepted():
                        scene_manager.change_scene(
                            GameSplash(screen)
                        )
                    else:
                        scene_manager.change_scene(
                            LicenseSplash(screen)
                        )

                elif isinstance(current_scene, LicenseSplash):
                    if is_license_accepted():
                        scene_manager.change_scene(
                            GameSplash(screen)
                        )

                elif isinstance(current_scene, GameSplash):
                    main_menu = MainMenu(
                        screen,
                        current_scene.background,
                        scene_manager,
                    )

                    scene_manager.change_scene(main_menu)

            scene_manager.render()
            pygame.display.flip()

    except KeyboardInterrupt:
        pass

    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
