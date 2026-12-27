import os, sys
import pygame
from settings import *
from level import Level

class Game():
    def __init__(self):

        #general setup
        # asset paths are relative to the project root
        os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH,HEIGTH))
        pygame.display.set_caption("PROJETO ESPASMA")
        self.clock = pygame.time.Clock()
        self.level = Level()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.screen.fill('black')
            self.level.run()
            if self.level.game_over():
                self.level = Level()
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Game()
    game.run()

