import math
import pygame
pygame.init()

from src.config import SCALE

class Light():
    '''
    Fills the room with darkness and cuts a warm circle around the lantern.
    The darkness is drawn small and scaled up, so its edges are as blocky as the rest of the game
    '''
    #distance from the lantern and the color of the light there
    circles = [
        (74, (104, 90, 92)),
        (60, (150, 130, 112)),
        (45, (206, 184, 150)),
        (28, (255, 240, 205))
    ]

    def __init__(self, screen, ambient):
        self.screen = screen
        self.ambient = ambient
        self.darkness = pygame.Surface((screen.get_width() // SCALE, screen.get_height() // SCALE))
        self.clock = 0

    def blit(self, pos = None):
        '''
        pos is where the lantern is on the screen. Without it the whole room is dark
        '''
        self.clock += 1
        if pos:
            self.darkness.fill(self.ambient)
            flicker = round(1.5 * math.sin(self.clock / 9) + math.sin(self.clock / 23))
            for radius, color in self.circles:
                color = [max(pair) for pair in zip(color, self.ambient)]
                pygame.draw.circle(self.darkness, color, (pos[0] // SCALE, pos[1] // SCALE), radius + flicker)
        else:
            self.darkness.fill([value * 2 // 3 for value in self.ambient])
        self.screen.blit(pygame.transform.scale(self.darkness, self.screen.get_size()), (0,0), special_flags = pygame.BLEND_RGB_MULT)


class Dim():
    '''
    Black fade between the rooms
    '''
    speed = 12

    def __init__(self, screen):
        self.screen = screen
        self.black_surface = pygame.Surface(screen.get_size())
        self.alpha = 255
        self.closing = False

    def update(self):
        self.alpha = min(255, self.alpha + self.speed) if self.closing else max(0, self.alpha - self.speed)

    def blit(self):
        if self.alpha:
            self.black_surface.set_alpha(self.alpha)
            self.screen.blit(self.black_surface, (0,0))
