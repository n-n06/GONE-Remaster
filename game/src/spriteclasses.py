from collections import deque

import pygame
from src.soundbar import sfx
pygame.init()

from src.config import screen, TILE, SCALE
from src.tilemap import DIRECTIONS
from src.utils import load_image


def make_shadow(width, height, soft = 0.35):
    '''
    A black oval with soft edges, like the one under the monster. The size is in the pixels of the art,
    so the edges are as blocky as the rest of it. soft is how much of the oval gets lighter to the edge
    '''
    shadow = pygame.Surface((width, height), pygame.SRCALPHA)
    for x in range(width):
        for y in range(height):
            #how far the pixel is from the middle: 1 is the edge of the oval
            dx = (x + 0.5 - width / 2) / (width / 2)
            dy = (y + 0.5 - height / 2) / (height / 2)
            distance = (dx * dx + dy * dy) ** 0.5
            alpha = max(0, min(1, (1 - distance) / soft))
            shadow.set_at((x, y), (0, 0, 0, round(alpha * 255)))
    return pygame.transform.scale(shadow, (width * SCALE, height * SCALE))

class Walker(pygame.sprite.Sprite):
    '''
    Someone who always stands on a tile and walks from one tile to another
    '''
    #how many frames it takes to walk one tile
    step_frames = 12

    def __init__(self, cell, facing):
        super().__init__()
        self.screen = screen
        self.cell = cell        #the tile the walker stands on or walks to
        self.old_cell = cell    #the tile the walker walks from
        self.facing = facing
        self.step = 0           #frames left until the end of the step
        self.step_length = 1    #how many frames the whole step takes

    @property
    def moving(self):
        return self.step > 0

    @property
    def front_cell(self):
        dx, dy = DIRECTIONS[self.facing]
        return (self.cell[0] + dx, self.cell[1] + dy)

    @property
    def rect(self):
        '''
        The tile under the walker in pixels, including the position in the middle of a step
        '''
        part = self.step / self.step_length
        x = self.cell[0] + (self.old_cell[0] - self.cell[0]) * part
        y = self.cell[1] + (self.old_cell[1] - self.cell[1]) * part
        return pygame.Rect(round(x * TILE), round(y * TILE), TILE, TILE)

    def continue_step(self):
        '''
        Returns True when the step is over and the next one can be started
        '''
        if self.step:
            self.step -= 1
        if not self.step:
            self.old_cell = self.cell
        return not self.step

    def start_step(self):
        self.old_cell = self.cell
        self.cell = self.front_cell
        self.step = self.step_length = self.step_frames


class Player(Walker):
    '''
    The boy
    '''
    keys = {
        pygame.K_UP : "up",
        pygame.K_DOWN : "down",
        pygame.K_LEFT : "left",
        pygame.K_RIGHT : "right"
    }

    def __init__(self, cell, facing):
        super().__init__(cell, facing)

        #topdown.png: a row for each direction, 3 frames in a row: step, stand, step
        sheet = load_image("images/sprites/Boy/topdown.png")
        width, height = sheet.get_width() // 3, sheet.get_height() // 4
        self.images = {
            direction : [sheet.subsurface((column * width, row * height, width, height)) for column in range(3)]
            for row, direction in enumerate(("down", "left", "right", "up"))
        }
        #where the lantern is, counting from the middle of the player's tile
        self.lantern_offset = {
            "down" : (9 * SCALE, -2 * SCALE),
            "up" : (9 * SCALE, -2 * SCALE),
            "left" : (-9 * SCALE, -1 * SCALE),
            "right" : (9 * SCALE, -1 * SCALE)
        }

        self.shadow = make_shadow(15, 5)

        self.foot = 0           #which foot goes first, changes every step
        self.held = []          #arrow keys that are held right now, the last pressed one goes last
        self.depth = 0          #how deep the player has fallen, in pixels
        self.fall_speed = 0

    @property
    def lantern(self):
        x, y = self.lantern_offset[self.facing]
        return (self.rect.centerx + x, self.rect.centery + y + self.depth)

    def move(self, pressed, can_walk):
        '''
        can_walk is a function that tells if there is nothing on the given tile
        '''
        now = [direction for key, direction in self.keys.items() if pressed[key]]
        self.held = [direction for direction in self.held if direction in now]
        self.held += [direction for direction in now if direction not in self.held]

        if self.continue_step() and self.held:
            self.facing = self.held[-1]
            if can_walk(self.front_cell):
                self.start_step()
                self.foot = 1 - self.foot

    def fall(self):
        self.fall_speed += 0.6
        self.depth += self.fall_speed

    @property
    def fallen(self):
        '''
        True when even the head is below the floor
        '''
        return self.depth > self.images[self.facing][1].get_height()

    def blit(self, camera):
        #a foot is in the air during the first half of a step
        frame = self.foot * 2 if self.step > self.step_frames // 2 else 1
        image = self.images[self.facing][frame]
        rect = image.get_rect(midbottom = self.rect.midbottom)
        #how far the feet are from the edge of the tile. Everything below it is hidden by the floor when the player falls
        lift = 2 * SCALE - int(self.depth)
        visible = (0, 0, rect.width, rect.height + min(0, lift))
        #the shadow stays on the floor, so it is not there anymore when the player falls through it
        if not self.depth:
            #the feet stand in the middle of the shadow
            shadow = self.shadow.get_rect(center = (rect.centerx, rect.bottom - lift - SCALE // 2))
            self.screen.blit(self.shadow, shadow.move(-camera[0], -camera[1]))
        self.screen.blit(image, rect.move(-camera[0], -camera[1] - lift), visible)


class Prop(pygame.sprite.Sprite):
    '''
    Anything that is placed in a room: furniture, notes, doors. Described in rooms.py
    '''
    def __init__(self, image, cell, size = (1, 1), layer = "object", lift = 0, text = None, speed = 1, name = None):
        super().__init__()
        self.screen = screen
        self.set_image(image)
        self.layer = layer
        self.lift = lift
        self.text = text
        self.speed = speed
        self.name = name
        self.cells = [(cell[0] + x, cell[1] - y) for x in range(size[0]) for y in range(size[1])]
        self.rect = pygame.Rect(cell[0] * TILE, (cell[1] - size[1] + 1) * TILE, size[0] * TILE, size[1] * TILE)

    def set_image(self, image):
        self.image = load_image(f"images/topdown/props/{image}.png")

    def blit(self, camera):
        rect = self.image.get_rect(midbottom = self.rect.midbottom)
        self.screen.blit(self.image, rect.move(-camera[0], -camera[1] - self.lift * SCALE))


class Door(Prop):
    def __init__(self, **description):
        super().__init__(**description)
        self.locked = False
        self.audio_channel = pygame.mixer.Channel(2)

    def open_door(self):
        self.audio_channel.play(sfx["dooropen"])
        self.set_image("door_open")


class Witch(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.screen = screen
        self.image = pygame.image.load("images/sprites/monster/monster_big.png")
        self.scream_image = pygame.transform.scale(pygame.image.load("images/sprites/monster/scream.png"), (1280,720))
        self.rect = self.image.get_rect(center = self.screen.get_rect().center)
        self.sfx = sfx["jumpscare"]
        self.channel = pygame.mixer.Channel(1)
        self.scare_clock = 0

    @property
    def scaring(self):
        return self.scare_clock > 0

    def scare(self):
        if not self.scaring:
            self.scare_clock = 1
            self.channel.play(self.sfx) #playing the sound effect of the screamer

    def blit_scare(self):
        '''
        The witch for 1 second, then the close-up of the screamer for 2 seconds.
        Returns True when it is over
        '''
        if self.scare_clock <= 60:
            self.screen.blit(self.image, self.rect)
        else:
            self.screen.blit(self.scream_image, (0,0))
        self.scare_clock += 1
        return self.scare_clock > 180


class Monster(Walker):
    '''
    The monster with the axe from the scenes 4 and 7
    '''
    #frames per tile. The player needs 12, so there is no way to outrun the monster
    walk_speed = 21
    run_speed = 8
    #frames until the next picture of the animation
    walk_picture = 30
    run_picture = 10

    def __init__(self, cell, facing):
        super().__init__(cell, facing)
        self.images = {
            direction : [load_image(f"images/sprites/monster/axe/{view}_{frame}.png") for frame in (1, 2)]
            for direction, view in (("down", "front"), ("left", "left"), ("right", "right"), ("up", "back"))
        }
        #the body is not exactly in the middle of the side view pictures
        self.offset = {"down" : 0, "up" : 0, "left" : -2 * SCALE, "right" : 2 * SCALE}
        self.clock = 0
        self.set_pace(False)

    def set_pace(self, running):
        self.step_frames = self.run_speed if running else self.walk_speed
        self.picture_frames = self.run_picture if running else self.walk_picture

    def walk(self):
        '''
        Slowly goes forward and does not care about the walls
        '''
        self.clock += 1
        self.set_pace(False)
        if self.continue_step():
            self.start_step()

    def chase(self, target, can_walk):
        '''
        Runs to the target tile the shortest way
        '''
        self.clock += 1
        self.set_pace(True)
        if self.continue_step():
            direction = self.find_way(target, can_walk)
            if direction:
                self.facing = direction
                self.start_step()

    def find_way(self, target, can_walk):
        '''
        Which direction to go first. The search goes from the target, so the first
        tile that touches the monster is on the shortest way
        '''
        queue = deque([target])
        seen = {target}
        while queue:
            x, y = queue.popleft()
            for direction, (dx, dy) in DIRECTIONS.items():
                cell = (x - dx, y - dy)
                if cell == self.cell:
                    return direction if target != self.cell else None
                if cell not in seen and can_walk(cell):
                    seen.add(cell)
                    queue.append(cell)

    def touches(self, player):
        a, b = self.rect, player.rect
        return abs(a.x - b.x) + abs(a.y - b.y) < TILE * 0.7

    def blit(self, camera):
        image = self.images[self.facing][self.clock // self.picture_frames % 2]
        rect = image.get_rect(midbottom = self.rect.midbottom)
        self.screen.blit(image, rect.move(self.offset[self.facing] - camera[0], -camera[1]))


class Hole(pygame.sprite.Sprite):
    '''
    Black rectangle that opens in the floor under the given tile. Lies on the floor like a prop
    '''
    layer = "floor"
    text = None
    name = None
    open_frames = 14

    def __init__(self, cell):
        super().__init__()
        self.screen = screen
        self.cells = [cell]
        self.rect = pygame.Rect(cell[0] * TILE, cell[1] * TILE, TILE, TILE).inflate(TILE, 0)
        self.clock = 0

    @property
    def opened(self):
        return self.clock >= self.open_frames

    def update(self):
        self.clock += 1

    def blit(self, camera):
        part = min(1, self.clock / self.open_frames)
        rect = pygame.Rect(0, 0, int(self.rect.width * part), int(self.rect.height * part))
        rect.center = self.rect.center
        self.screen.fill((0,0,0), rect.move(-camera[0], -camera[1]))


class Ghost(pygame.sprite.Sprite):
    '''
    The mirage at the end of the scene 6. Fades away as the player comes closer and never comes back
    '''
    #distance to the player in tiles
    fade_start = 9
    fade_end = 4

    def __init__(self, cell):
        super().__init__()
        self.screen = screen
        self.image = load_image("images/sprites/monster/ghost_topdown.png")
        self.rect = pygame.Rect(cell[0] * TILE, cell[1] * TILE, TILE, TILE)
        self.alpha = 255

    def update(self, player):
        distance = abs(self.rect.x - player.rect.x) / TILE
        alpha = 255 * (distance - self.fade_end) / (self.fade_start - self.fade_end)
        self.alpha = max(0, min(self.alpha, int(alpha)))

    def blit(self, camera):
        if self.alpha:
            self.image.set_alpha(self.alpha)
            rect = self.image.get_rect(midbottom = self.rect.midbottom)
            self.screen.blit(self.image, rect.move(-camera[0], -camera[1]))
