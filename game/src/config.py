import pygame

screen_width = 1280
screen_height = 720

# All of the top-view art is drawn small and scaled up 4 times when it is loaded,
# so a 16x16 tile takes 64x64 pixels on the screen
SCALE = 4
TILE = 16 * SCALE

screen = pygame.display.set_mode((screen_width, screen_height))
