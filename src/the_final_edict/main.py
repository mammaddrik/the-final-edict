
import pygame

from the_final_edict.scenes.pygame_splash import PygameSplash


def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("The Final Edict")

    clock = pygame.time.Clock()
    splash = PygameSplash(screen)

    running = True

    while running:
        delta_time = clock.tick(60) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                splash.handle_event(event)

        splash.update(delta_time)
        splash.render()

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
