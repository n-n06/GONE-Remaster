import pygame

from src.soundbar import sfx, music
from src import save

from src.config import screen
from src.menu import Settings, Menu
from src.scenes import Scene1, Scene2, Scene3, Scene4, Scene5, Scene6, Scene7, Intro, Limbo, University, Finale

screen_width = 1280
screen_height = 720

class Game():
    '''
    Main game class.
    '''
    def __init__(self, first_scene = None):
        pygame.init()
        self.screen = screen
        pygame.display.set_caption("GONE")

        self.clock = pygame.time.Clock()

        '''
        Init every single Scene
        '''

        self.scene_manager = Scene_manager("menu")
        self.menu = Menu(self.scene_manager)
        self.settings = Settings(self.scene_manager)
        self.intro = Intro(self.scene_manager)
        self.scene1 = Scene1(self.scene_manager)
        self.scene2 = Scene2(self.scene_manager)
        self.scene3 = Scene3(self.scene_manager)
        self.scene4 = Scene4(self.scene_manager)
        self.scene5 = Scene5(self.scene_manager)
        self.scene6 = Scene6(self.scene_manager)
        self.scene7 = Scene7(self.scene_manager)
        self.limbo = Limbo(self.scene_manager)
        self.university = University(self.scene_manager)
        self.finale = Finale(self.scene_manager)



        self.bgm_channel = pygame.mixer.Channel(0)
        self.sfx_channel = pygame.mixer.Channel(1)
        self.ambient_channel = pygame.mixer.Channel(5)

        '''
        Store scenes in a dict parameter
        '''
        self.scenes = {
            "menu" : self.menu,
            "settings" : self.settings,
            "intro" : self.intro,
            "scene1" : self.scene1,
            "scene2" : self.scene2,
            "scene3" : self.scene3,
            "scene4" : self.scene4,
            "scene5" : self.scene5,
            "scene6" : self.scene6,
            "scene7" : self.scene7,
            "limbo" : self.limbo,
            "university" : self.university,
            "finale" : self.finale
        }

        #Play starts the game from here
        if first_scene is None:
            rooms = [name for name in self.scenes if name not in ("menu", "settings")]
            first_scene = save.load(rooms) or "intro"
        self.scene_manager.prev_scene = first_scene

    def run(self):
        self.bgm_channel.play(music["menusong"], -1)
        self.ambient_channel.play(sfx["ambience"], -1)
        self.ambient_channel.set_volume(1.0)

        pygame.mixer.Channel(3).play(music["limbotheme"], -1)
        pygame.mixer.Channel(4).play(music["finalesong"], -1)
        pygame.mixer.Channel(3).pause()
        pygame.mixer.Channel(4).pause()
        while True:

            #the events are read only here and then given to the scene, otherwise some of them get lost
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    exit()

            '''
            The main element of the entire game.
            Call the get_scene function of scene manager and according to the returned value, play this scene
            '''
            scene = self.scene_manager.get_scene()
            if scene == "limbo":
                self.bgm_channel.stop()
                self.ambient_channel.stop()
                pygame.mixer.Channel(3).unpause()
            elif scene == "university":
                pygame.mixer.Channel(3).stop()
                pygame.mixer.Channel(4).unpause()

            self.scenes[scene].run(events)


            pygame.display.update()
            self.clock.tick(60)




class Scene_manager():
    '''
    A class that manages the current scene. Used to switch and return the current scene
    '''
    def __init__(self, current_scene, prev_scene = "intro"):
        self.current_scene = current_scene
        self.prev_scene = prev_scene

    def get_scene(self):
        return self.current_scene

    def set_scene(self, scene, prev_scene = None):
        if prev_scene:
            self.prev_scene = prev_scene
        self.current_scene = scene
        #the end of the game is reached, next time it starts from the beginning
        if scene == "finale":
            save.clear()


