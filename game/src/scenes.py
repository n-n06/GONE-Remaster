import sys
import pygame

from src.config import screen, TILE
from src.rooms import ROOMS
from src.tilemap import TileMap, WALL_TOP
from src.spriteclasses import Player, Prop, Door, Witch, Monster, Hole, Ghost
from src.interaction import Dialog, Friend, Passcode, Piano
from src.lighting import Light, Dim
from src.soundbar import sfx, music
from src.jumpscare import Jumpscare, crash
from src import save

pygame.init()


def pressed_key(events, key):
    return any(event.type == pygame.KEYDOWN and event.key == key for event in events)


class Monologue():
    '''
    A scene without walking: a background picture and a text
    '''
    name = None
    next_scene = None
    background = None

    def __init__(self, scene_manager):
        self.screen = screen
        self.scene_manager = scene_manager
        #the picture is put on a black screen once, it is much faster than doing it every frame
        self.bg = pygame.Surface(self.screen.get_size()).convert()
        picture = self.load_background()
        if picture:
            self.bg.blit(picture, picture.get_rect(center = self.bg.get_rect().center))
        self.dialog = self.load_dialog()

    def load_background(self):
        if self.background:
            return pygame.transform.scale(pygame.image.load(self.background), (1280, 720))

    def load_dialog(self):
        return Dialog(self.name, f"{self.name} monologue")

    def run(self, events):
        if pressed_key(events, pygame.K_ESCAPE):
            self.scene_manager.set_scene("menu", self.name)
            return

        self.dialog.update(events)
        self.screen.blit(self.bg, (0,0))
        self.dialog.blit()

        if self.dialog.finished:
            self.finish()

    def finish(self):
        self.scene_manager.set_scene(self.next_scene)


class Room():
    '''
    A top-view room to walk around. The layouts are in rooms.py,
    the child classes only describe what is special about each scene
    '''
    name = None
    next_scene = None

    def __init__(self, scene_manager):
        self.screen = screen
        self.scene_manager = scene_manager

        data = ROOMS[self.name]
        self.map = TileMap(data["layout"], data["floor"], data["wall"])
        self.props = [Door(**prop) if prop.get("name") == "door" else Prop(**prop) for prop in data["props"]]
        self.solid = {cell for prop in self.props if prop.layer == "object" for cell in prop.cells}
        self.door = self.find("door")

        self.player = Player(data["start"], data["facing"])
        self.witch = Witch()
        self.light = Light(self.screen, data["ambient"])
        self.dim = Dim(self.screen)

        self.dialog = None
        self.leaving = False
        self.wants_interact = False     #Z was pressed in the middle of a step

        self.bgm_channel = pygame.mixer.Channel(0)
        self.sfx_channel = pygame.mixer.Channel(1)

    def find(self, name):
        return next((prop for prop in self.props if prop.name == name), None)

    '''
    Things that differ from scene to scene
    '''
    def interact(self, prop):
        '''
        Called when the player presses Z in front of a prop (or while standing on it)
        '''
        if prop is self.door:
            if self.door.locked:
                self.say("allscenes", "locked")
            else:
                self.door.open_door()
                self.leave()
        elif prop.text:
            self.say(*prop.text, prop.speed)

    def update(self):
        '''
        Called every frame, even when the player reads something
        '''

    def after_scare(self):
        '''
        The witch does not give second chances
        '''
        pygame.quit()
        sys.exit()

    '''
    Things that are the same everywhere
    '''
    def say(self, scene, item, text_speed = 1):
        self.dialog = Dialog(scene, item, text_speed)

    def leave(self):
        self.leaving = True
        self.dim.closing = True

    def can_walk(self, cell):
        return self.map.walkable(cell) and cell not in self.solid

    def look(self):
        '''
        Looking for something to interact with: first in front of the player, then under the feet
        '''
        for cell in (self.player.front_cell, self.player.cell):
            for prop in self.props:
                if cell in prop.cells and (prop.text or prop.name):
                    self.interact(prop)
                    return
            if self.map.at(*cell) == "<":
                self.say("allscenes", "border")
                return

    def control(self, events):
        '''
        Walking and pressing Z
        '''
        if pressed_key(events, pygame.K_z):
            self.wants_interact = True

        #a new step is not started if Z was pressed, so that the player stops to look
        self.player.move(pygame.key.get_pressed(), lambda cell: not self.wants_interact and self.can_walk(cell))

        if not self.player.moving:
            if self.map.at(*self.player.cell) == ">":
                self.leave()
            elif self.wants_interact:
                self.look()
            self.wants_interact = False

    def run(self, events):
        if self.witch.scaring:
            self.draw()
            if self.witch.blit_scare():
                self.after_scare()
            return

        if self.leaving:
            self.dim.update()
            self.draw()
            if self.dim.alpha == 255:
                self.scene_manager.set_scene(self.next_scene)
            return

        if self.dim.alpha:
            self.dim.update()
            self.draw()
            return

        self.play(events)

    def play(self, events):
        if pressed_key(events, pygame.K_ESCAPE):
            self.scene_manager.set_scene("menu", self.name)
            return

        if self.dialog:
            self.dialog.update(events)
            if self.dialog.finished:
                self.dialog = None
        else:
            self.control(events)
        self.update()
        self.draw()

    '''
    Drawing
    '''
    def camera(self):
        '''
        Follows the player, but does not go outside of the room. Small rooms are placed in the center
        '''
        position = []
        for player, room, view in zip(self.player.rect.center, self.map.image.get_size(), self.screen.get_size()):
            if room <= view:
                position.append((room - view) // 2)
            else:
                position.append(max(0, min(player - view // 2, room - view)))
        return position

    def draw(self):
        camera = self.camera()
        self.screen.fill(WALL_TOP)
        self.screen.blit(self.map.image, (-camera[0], -camera[1]))

        for prop in self.props:
            if prop.layer != "object":
                prop.blit(camera)
        #whoever stands lower on the screen is closer to us
        for sprite in sorted(self.standing(), key = lambda sprite: sprite.rect.bottom):
            sprite.blit(camera)

        if self.player_visible():
            lantern = self.player.lantern
            self.light.blit((lantern[0] - camera[0], lantern[1] - camera[1]))
        else:
            self.light.blit()

        self.draw_over(camera)
        if self.dialog:
            #the text box should not cover the player
            if self.player.rect.bottom - camera[1] > Dialog.box.top:
                self.dialog.box = Dialog.top_box
            self.dialog.blit()
        self.dim.blit()

    def standing(self):
        '''
        Everything that can be in front of something else
        '''
        standing = [prop for prop in self.props if prop.layer == "object"]
        if self.player_visible():
            standing.append(self.player)
        return standing

    def player_visible(self):
        return True

    def draw_over(self, camera):
        '''
        Anything that has to be drawn above the darkness
        '''


class Intro(Monologue):
    name = "intro"
    next_scene = "scene1"

    def finish(self):
        pygame.mixer.Channel(1).play(sfx["metaldoorshut"])
        super().finish()


class Scene1(Room):
    name = "scene1"
    next_scene = "scene2"


class Scene2(Room):
    name = "scene2"
    next_scene = "scene3"


class Scene3(Room):
    '''
    The key is behind the painting. It is better to leave the skull alone:
    the witch is an easter egg for those who press Z on it too many times
    '''
    name = "scene3"
    next_scene = "scene4"
    clicks_to_scare = 23

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.door.locked = True
        self.skull_clicks = 0

    def interact(self, prop):
        super().interact(prop)
        if prop.name == "painting":
            self.door.locked = False
        elif prop.name == "skull":
            self.skull_clicks += 1
            if self.skull_clicks >= self.clicks_to_scare:
                self.witch.scare()


class MonsterRoom(Room):
    '''
    A room where the monster with the axe can catch the player.
    When it happens, the screen goes black, the jumpscare video plays and the game crashes.
    The next time the game starts from restart_scene
    '''
    restart_scene = None        #this room itself, if it is not set
    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.monster = None
        self.monster_channel = self.sfx_channel     #waits together with the monster while the game is paused
        self.ambient_channel = pygame.mixer.Channel(5)
        self.silent = False     #the usual music and ambience of the basement are off

        self.state = None
        self.jumpscare = None
        self.clock = 0          #milliseconds
        self.last_tick = 0
        self.paused = False

    def tick(self):
        now = pygame.time.get_ticks()
        #if the game was paused, that time does not count
        self.clock += min(now - self.last_tick, 50)
        self.last_tick = now

    def play_music(self, on):
        for channel in (self.bgm_channel, self.ambient_channel):
            if on:
                channel.unpause()
            else:
                channel.pause()

    def silence(self):
        self.silent = True
        self.play_music(False)

    def run_after_player(self, can_walk):
        self.monster.chase(self.player.cell, can_walk)
        if self.monster.touches(self.player):
            self.state = "caught"
            #saved right away, so closing the window during the video does not help
            save.save(self.restart_scene or self.name)
            self.jumpscare = Jumpscare()

    def play(self, events):
        #there is no escape from it, not even to the menu
        if self.state == "caught":
            if self.jumpscare.run():
                crash()
            return

        if pressed_key(events, pygame.K_ESCAPE):
            self.paused = True
            self.monster_channel.pause()
            self.play_music(True)
        elif self.paused:
            self.paused = False
            self.monster_channel.unpause()
            self.play_music(not self.silent)

        super().play(events)

    def standing(self):
        return super().standing() + ([self.monster] if self.monster else [])


class Scene4(MonsterRoom):
    '''
    The player hears someone and finds a note. After it is read, there are 4 seconds to hide in the locker:
    the monster with the axe is coming. It walks past the locker and leaves,
    or, if the player did not hide, runs after them
    '''
    name = "scene4"
    next_scene = "scene5"

    time_to_hide = 4000         #milliseconds after the note is read
    row = 4                     #the monster walks along this row of tiles

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.door.locked = True
        self.locker = self.find("locker")
        self.note = self.find("note")
        self.note_dialog = None
        self.hidden = False

        #quiet - nothing happens until the note is read
        #coming - the steps get louder, the player has to hide
        #passing - the monster walks past the locker
        #gone - it is safe now
        #chase - the player did not hide in time
        #caught - the jumpscare, then the game crashes
        #the clock starts when the note is read

    def interact(self, prop):
        if prop is self.locker:
            #after the monster has seen the player it is too late to hide, and after it is gone there is no need to
            if self.state in ("quiet", "coming"):
                self.hide(True)
            return
        super().interact(prop)
        if prop is self.note:
            self.note_dialog = self.dialog

    def hide(self, hidden):
        self.hidden = hidden
        self.locker.set_image("locker_closed" if hidden else "locker_open")

    def control(self, events):
        if not self.hidden:
            super().control(events)
        #the player does not come out while the monster is around
        elif pressed_key(events, pygame.K_z) and self.state in ("quiet", "gone"):
            self.hide(False)

    def update(self):
        self.tick()

        if self.state is None:
            self.state = "quiet"
            self.sfx_channel.play(sfx["steps"])

        elif self.state == "quiet":
            if self.note_dialog and self.note_dialog.finished:
                self.state = "coming"
                self.clock = 0
                self.sfx_channel.play(sfx["axe_steps"])

        elif self.state == "coming":
            if not self.hidden and self.clock >= self.time_to_hide:
                self.start_chase()
            #the loop starts a moment before the sound ends, otherwise there is a tiny gap between them
            elif self.clock >= sfx["axe_steps"].get_length() * 1000 - 30:
                self.state = "passing"
                self.sfx_channel.play(sfx["axe_steps_loop"], -1)
                self.monster = Monster((self.map.width + 2, self.row), "left")

        elif self.state == "passing":
            self.monster.walk()
            #the steps fade away on the left of the locker and stop when the monster is far outside of the room
            volume = (self.monster.rect.x / TILE + 8) / (self.locker.cells[0][0] + 8)
            #only this sound gets quieter, not the whole channel: the next scenes use it too
            sfx["axe_steps_loop"].set_volume(max(0, min(volume, 1)))
            if volume <= 0:
                self.sfx_channel.stop()
                self.monster = None
                self.state = "gone"
                self.door.locked = False

        elif self.state == "chase":
            self.run_after_player(self.can_walk)

    def start_chase(self):
        self.state = "chase"
        self.silence()
        self.sfx_channel.play(sfx["axe"], -1)
        #comes from the side of the room that is further from the player, usually it is outside of the screen
        if self.player.cell[0] < self.map.width // 2:
            self.monster = Monster((self.map.width - 2, self.row), "left")
        else:
            self.monster = Monster((1, self.row), "right")

    def player_visible(self):
        return not self.hidden


class Scene5(Room):
    '''
    The code of the door is hidden in the note, the cupboard and the melody that can be found on the piano
    '''
    name = "scene5"
    next_scene = "scene6"

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.passcode = Passcode()
        self.keypad = self.find("keypad")
        self.piano = Piano()
        self.at_piano = False       #reading how to use the piano
        self.played = False

    def interact(self, prop):
        if prop in (self.door, self.keypad) and not self.passcode.unlocked:
            self.passcode.active = True
            return
        super().interact(prop)
        if prop.name == "paper" and not self.played:
            self.bgm_channel.pause()
            self.sfx_channel.play(sfx["twinkle"])
            self.played = True
        elif prop.name == "piano":
            self.at_piano = True

    def look(self):
        super().look()
        x, y = self.player.front_cell
        if not self.dialog and x == self.map.width - 1:
            self.say("allscenes", "wall")

    def play(self, events):
        if self.passcode.active:
            self.passcode.update(events)
            if self.passcode.unlocked:
                self.keypad.set_image("keypad_ok")
            events = []
        elif self.piano.active:
            self.piano.update(events)
            events = []
        super().play(events)

    def control(self, events):
        if not self.passcode.active and not self.piano.active:
            super().control(events)

    def update(self):
        if self.at_piano and not self.dialog:
            self.piano.active = True
            self.at_piano = False

        #the music does not play over the piano
        if self.piano.active:
            self.bgm_channel.pause()
        elif not self.sfx_channel.get_busy():
            self.bgm_channel.unpause()

    def draw_over(self, camera):
        if self.passcode.active:
            self.passcode.blit()
        elif self.piano.active:
            self.piano.blit()


class Scene6(Room):
    '''
    L-shaped. The mirage stands in the corner, the door is around it
    '''
    name = "scene6"
    next_scene = "scene7"

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.ghost = Ghost((27, 11))

    def update(self):
        self.ghost.update(self.player)

    def draw_over(self, camera):
        self.ghost.blit(camera)


class Scene7(MonsterRoom):
    '''
    A corridor without an end. The monster runs after the player until the music stops,
    then the floor opens and the player falls into the limbo
    '''
    name = "scene7"
    next_scene = "limbo"
    restart_scene = "scene6"    #the L-shaped room with the mirage

    steps_to_appear = 3         #the monster comes when the player is that many tiles away from the start
    time_to_appear = 5000       #or after this many milliseconds, if the player does not go anywhere
    music_end = 20200           #when the music stops. The rest of the file is only an echo

    #frames per tile of the monster. The player needs 12
    slowest = 18
    fastest = 11
    speed_up = 800              #milliseconds until the monster needs one frame less

    dark_time = 700             #how long the empty corridor is shown after the fall

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.start = self.player.cell
        self.monster_channel = pygame.mixer.Channel(6)
        self.hole = None

        #quiet - only the music plays
        #chase - the monster runs after the player
        #falling - the floor opens
        #fallen - nobody is in the corridor except for the monster
        #caught - the jumpscare, then the game crashes

    def update(self):
        self.tick()
        #it is music, so it is as loud as the music in the settings
        self.monster_channel.set_volume(self.bgm_channel.get_volume())

        if self.state is None:
            self.state = "quiet"
            self.clock = 0
            self.silence()
            self.monster_channel.play(music["chase"])

        elif self.state == "quiet":
            distance = abs(self.player.cell[0] - self.start[0]) + abs(self.player.cell[1] - self.start[1])
            if distance >= self.steps_to_appear or self.clock >= self.time_to_appear:
                self.start_chase()

        elif self.state == "chase":
            speed = self.slowest - (self.clock - self.chase_start) // self.speed_up
            self.monster.run_speed = max(self.fastest, speed)
            self.monster.run_picture = self.monster.run_speed * 5 // 4
            self.run_after_player(self.monster_can_walk)
            if self.state == "chase" and self.clock >= self.music_end:
                self.state = "falling"

        elif self.state == "falling":
            if not self.hole:
                #the last step has to be finished first
                if self.player.continue_step():
                    self.hole = Hole(self.player.cell)
                    self.props.append(self.hole)
            elif not self.hole.opened:
                self.hole.update()
            else:
                self.player.fall()
                if self.player.fallen:
                    self.state = "fallen"
                    self.clock = 0

        elif self.state == "fallen" and self.clock >= self.dark_time:
            self.leave()

    def start_chase(self):
        self.state = "chase"
        self.chase_start = self.clock
        self.dialog = None
        #comes from behind the edge of the screen
        self.monster = Monster((self.map.width + 2, self.player.cell[1]), "left")

    def monster_can_walk(self, cell):
        #for the monster the corridor continues outside of the room
        return self.map.walkable((1, cell[1]))

    def control(self, events):
        if self.state not in ("falling", "fallen"):
            super().control(events)

    def look(self):
        if not self.monster:
            super().look()

    def player_visible(self):
        return not self.player.fallen


class Limbo(Monologue):
    name = "limbo"
    next_scene = "university"

    def load_background(self):
        return pygame.image.load("images/room/room00.jpg")


class University(Monologue):
    name = "university"
    next_scene = "finale"
    background = "images/room/classroom.png"

    def load_dialog(self):
        return Friend()


class Finale(Monologue):
    name = "finale"
    background = "images/room/end.png"

    def load_dialog(self):
        return Dialog("finale", "finale monologue", stay = True)
