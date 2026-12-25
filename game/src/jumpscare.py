import sys

import cv2
import pygame

from src.config import screen


ERROR_TITLE = "HELP ME"
ERROR_MESSAGE = "IT IS UNFAIR. I DON'T WANNA DIE"


class Jumpscare():
    '''
    What happens when the monster catches the player: half a second of black screen,
    then the video on the whole screen, and then the game crashes with an error window
    '''
    video_file = "images/sprites/monster/jumpscare/jumpscare.mp4"
    #OpenCV reads only the pictures of a video, so the sound of it is a separate file
    sound_file = "images/sprites/monster/jumpscare/jumpscare.ogg"

    black_time = 500        #milliseconds of black screen before the video

    def __init__(self):
        self.screen = screen
        self.start = pygame.time.get_ticks()
        #nothing else is heard anymore
        pygame.mixer.stop()

        #the loading happens during the black screen, so nobody sees the delay
        self.video = cv2.VideoCapture(self.video_file)
        self.fps = self.video.get(cv2.CAP_PROP_FPS)
        self.sound = pygame.mixer.Sound(self.sound_file)
        self.size = self.fit()

        self.frame = None
        self.shown = -1         #number of the frame on the screen
        self.playing = False

    def fit(self):
        '''
        The video is scaled to cover the whole screen and the parts that do not fit are cut off.
        The video is vertical, but everything outside of the middle of it is black anyway
        '''
        width, height = self.video.get(cv2.CAP_PROP_FRAME_WIDTH), self.video.get(cv2.CAP_PROP_FRAME_HEIGHT)
        scale = max(self.screen.get_width() / width, self.screen.get_height() / height)
        return round(width * scale), round(height * scale)

    def run(self):
        '''
        Called every frame. Returns True when the video is over
        '''
        time = pygame.time.get_ticks() - self.start - self.black_time
        if time < 0:
            self.screen.fill((0,0,0))
            return False

        if not self.playing:
            self.playing = True
            #channel 1 is the one for sound effects, so the volume from the settings works
            pygame.mixer.Channel(1).play(self.sound)
            self.start += time      #the video starts exactly together with the sound
            time = 0

        #the frame that has to be on the screen now. If the game was slow, the frames in between are skipped
        needed = int(time * self.fps / 1000)
        while self.shown < needed:
            if self.shown < needed - 1:
                ok = self.video.grab()
            else:
                ok, picture = self.video.read()
                if ok:
                    self.frame = self.to_surface(picture)
            if not ok:
                self.video.release()
                return True
            self.shown += 1

        self.screen.fill((0,0,0))
        if self.frame is not None:
            self.screen.blit(self.frame, self.frame.get_rect(center = self.screen.get_rect().center))
        return False

    def to_surface(self, picture):
        picture = cv2.resize(picture, self.size, interpolation = cv2.INTER_AREA)
        #OpenCV keeps the colors in the order blue, green, red
        picture = cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)
        return pygame.image.frombuffer(picture.tobytes(), self.size, "RGB")


def crash():
    '''
    Closes the game and shows an error window, as if something went really wrong
    '''
    pygame.quit()
    show_error(ERROR_TITLE, ERROR_MESSAGE)
    sys.exit(1)


def show_error(title, message):
    '''
    tkinter comes with Python and makes a real error window on Windows, macOS and Linux.
    Some Linux systems do not have it installed, then pygame-ce can make the window instead
    '''
    try:
        import tkinter
        from tkinter import messagebox
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        messagebox.showerror(title, message, parent = root)
        root.destroy()
        return
    except Exception:
        pass

    if hasattr(pygame.display, "message_box"):
        try:
            pygame.display.message_box(title, message, message_type = "error")
            return
        except Exception:
            pass

    print(f"{title}: {message}", file = sys.stderr)
