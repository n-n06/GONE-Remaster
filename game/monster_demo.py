'''
A small demo to look at the walking animation of the monster. It is not a part of the game.

    python game/monster_demo.py

The numbers on the screen are the settings of the Monster class in src/spriteclasses.py.
The demo does not save them: if you like the new ones, write them there
'''
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pygame

from src.config import screen
from src.spriteclasses import Monster, Player
from src.tilemap import TileMap
from src.utils import load_font

ROOM = ["#" * 20] * 3 + ["#" + "." * 18 + "#"] * 6 + ["#" * 20]
CAMERA = (0, -8)

#key : (what to change when walking, when running, by how much)
SETTINGS = {
    pygame.K_1 : ("walk_picture", "run_picture", 1),
    pygame.K_2 : ("walk_picture", "run_picture", -1),
    pygame.K_3 : ("walk_speed", "run_speed", 1),
    pygame.K_4 : ("walk_speed", "run_speed", -1)
}


def main():
    pygame.display.set_caption("Monster demo")
    clock = pygame.time.Clock()
    font = load_font(20)
    room = TileMap(ROOM, "floor_tile", "wall_brick_pipes")
    monster = Monster((9, 6), "down")

    while True:
        pressed = pygame.key.get_pressed()
        running = pressed[pygame.K_LSHIFT] or pressed[pygame.K_RSHIFT]

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return
            if event.type == pygame.KEYDOWN and event.key in SETTINGS:
                walk, run, change = SETTINGS[event.key]
                name = run if running else walk
                setattr(monster, name, max(1, getattr(monster, name) + change))
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                #loads the pictures again, so they can be edited while the demo is open
                monster.images = Monster(monster.cell, monster.facing).images

        direction = next((direction for key, direction in Player.keys.items() if pressed[key]), None)
        if monster.continue_step() and direction:
            monster.facing = direction
            monster.set_pace(running)
            if room.walkable(monster.front_cell):
                monster.start_step()
        if monster.moving:
            monster.clock += 1

        screen.fill((0,0,0))
        screen.blit(room.image, (-CAMERA[0], -CAMERA[1]))
        monster.blit(CAMERA)
        for i, line in enumerate((
            "Arrows - walk     SHIFT - run     R - reload the pictures     ESC - quit",
            f"1 / 2 - change the pictures slower / faster:   walk_picture = {monster.walk_picture}   run_picture = {monster.run_picture}",
            f"3 / 4 - move slower / faster:   walk_speed = {monster.walk_speed}   run_speed = {monster.run_speed}",
            "Hold SHIFT together with 1 - 4 to change the running"
        )):
            screen.blit(font.render(line, True, (255,255,255)), (24, 600 + i * 28))

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":
    main()
    pygame.quit()
