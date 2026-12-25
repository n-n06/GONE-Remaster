import pygame

from src.config import TILE
from src.utils import load_image

DIRECTIONS = {
    "up" : (0, -1),
    "down" : (0, 1),
    "left" : (-1, 0),
    "right" : (1, 0)
}

WALL_TOP = (14, 12, 18)
WALL_EDGE = (58, 54, 66)


class TileMap():
    '''
    Turns a room layout from rooms.py into one big picture and knows which tiles can be walked on
    '''
    def __init__(self, layout, floor, wall):
        self.layout = layout
        self.width = len(layout[0])
        self.height = len(layout)
        #both pictures are 2x2 tiles, so that the pattern does not repeat too often
        self.floor = load_image(f"images/topdown/tiles/{floor}.png")
        self.wall = load_image(f"images/topdown/tiles/{wall}.png")

        self.image = pygame.Surface((self.width * TILE, self.height * TILE))
        for y in range(self.height):
            for x in range(self.width):
                self.draw_tile(x, y)

    def at(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.layout[y][x]
        return "#"

    def is_open(self, x, y):
        '''
        Everything that is not a wall
        '''
        return self.at(x, y) != "#"

    def is_wall_front(self, x, y):
        '''
        The front side of a wall is 2 tiles high and stands right above the floor
        '''
        return not self.is_open(x, y) and (self.at(x, y + 1) in ".>" or
                                           (not self.is_open(x, y + 1) and self.at(x, y + 2) in ".>"))

    def walkable(self, cell):
        return self.at(*cell) in ".>"

    def draw_tile(self, x, y):
        pos = (x * TILE, y * TILE)
        if self.is_open(x, y):
            self.image.blit(self.floor, pos, (x % 2 * TILE, y % 2 * TILE, TILE, TILE))
            if self.at(x, y) in "<>":
                self.draw_passage(x, y)
        elif self.is_wall_front(x, y):
            lower_half = self.is_open(x, y + 1)
            self.image.blit(self.wall, pos, (x % 2 * TILE, TILE if lower_half else 0, TILE, TILE))
        else:
            self.draw_wall_top(x, y)

    def draw_wall_top(self, x, y):
        rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        edge = TILE // 8
        self.image.fill(WALL_TOP, rect)
        #a lighter line where the top of the wall meets the room
        for dx, dy in DIRECTIONS.values():
            if self.is_open(x + dx, y + dy) or self.is_wall_front(x + dx, y + dy):
                side = pygame.Rect(0, 0, edge if dx else TILE, edge if dy else TILE)
                side.center = rect.center
                if dx:
                    side.x = rect.right - edge if dx > 0 else rect.x
                else:
                    side.y = rect.bottom - edge if dy > 0 else rect.y
                self.image.fill(WALL_EDGE, side)

    def draw_passage(self, x, y):
        '''
        The floor of a passage gets darker the further it goes from the room
        '''
        dx, dy = next(((dx, dy) for dx, dy in DIRECTIONS.values() if self.at(x - dx, y - dy) == "."), (1, 0))
        strips = 4
        size = TILE // strips
        for i in range(strips):
            strip = pygame.Surface((size if dx else TILE, size if dy else TILE))
            strip.set_alpha(255 * (i + 1) // strips)
            offset = i * size if dx + dy > 0 else TILE - (i + 1) * size
            self.image.blit(strip, (x * TILE + (offset if dx else 0), y * TILE + (offset if dy else 0)))
