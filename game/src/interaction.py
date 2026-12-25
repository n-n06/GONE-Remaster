import pygame
import json

from src.soundbar import sfx, piano_notes
from src.config import screen
from src.utils import load_font

pygame.init()

with open("text/dialogs.json", "r") as json_data:
    dialog_data = json.load(json_data)

class Dialog():
    '''
    Text box at the bottom of the screen. Prints the text in a type writer style.
    Z shows the whole line at once, then goes to the next one
    '''
    box = pygame.Rect(0, 500, 1280, 220)
    top_box = pygame.Rect(0, 0, 1280, 220)
    padding = 24

    def __init__(self, scene : str, item : str, text_speed : int = 1, stay : bool = False):
        self.screen = screen
        self.text = dialog_data[scene][item]
        self.text_speed = text_speed
        self.text_clock = 0
        self.text_index = 0
        self.font = load_font(24)
        #the box of the very last dialog never closes
        self.stay = stay
        self.finished = False

    @property
    def message(self):
        return self.text[self.text_index]

    @property
    def done(self):
        '''
        True when the current line is fully printed
        '''
        return self.text_clock >= self.text_speed * len(self.message)

    def update(self, events):
        if not self.done:
            self.text_clock += 1

        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_z:
                if not self.done:
                    self.text_clock = self.text_speed * len(self.message)
                elif self.text_index < len(self.text) - 1:
                    self.text_index += 1
                    self.text_clock = 0
                elif not self.stay:
                    self.finished = True

    def wrap(self):
        '''
        Splitting the message into lines that fit into the box
        '''
        lines = [""]
        for word in self.message.split(" "):
            longer = f"{lines[-1]} {word}" if lines[-1] else word
            if lines[-1] and self.font.size(longer)[0] > self.box.width - self.padding * 2:
                lines.append(word)
            else:
                lines[-1] = longer
        return lines

    def blit(self):
        pygame.draw.rect(self.screen, (0,0,0), self.box)
        pygame.draw.rect(self.screen, (255,255,255), self.box, 5)

        letters = self.text_clock // self.text_speed
        for i, line in enumerate(self.wrap()):
            snip = self.font.render(line[:max(0, letters)], True, (255,255,255))
            self.screen.blit(snip, (self.box.x + self.padding, self.box.y + self.padding + i * 34))
            letters -= len(line) + 1

        if self.done and (self.text_index < len(self.text) - 1 or not self.stay):
            #small blinking arrow: the text can go further
            if pygame.time.get_ticks() // 400 % 2:
                x, y = self.box.right - 44, self.box.bottom - 38
                pygame.draw.polygon(self.screen, (255,255,255), [(x, y), (x + 20, y), (x + 10, y + 12)])


#spoiler alert! this part spoils the entire plot. keep that in mind

class Friend(Dialog):
    def __init__(self):
        super().__init__("university", "friend")
        self.images = [pygame.image.load("images/sprites/friend/friendread.png").convert_alpha(),
                       pygame.image.load("images/sprites/friend/friendneutral.png").convert_alpha(),
                       pygame.image.load("images/sprites/friend/friendmad.png").convert_alpha(),
                       pygame.image.load("images/sprites/friend/friendsmile.png").convert_alpha()]
        self.image = self.images[1]
        self.rect = self.image.get_rect(center = (1000, 600))

    def blit(self):
        '''
        Asem and her name are only shown on the lines that she says
        '''
        if self.text_index > 3 and self.text_index not in (5,8,11,16) and self.text_index < 26:
            if self.text_index == 6:
                self.image = self.images[2]
            if self.text_index == 10:
                self.image = self.images[1]
            if self.text_index == 23:
                self.image = self.images[3]
            self.screen.blit(self.image, self.rect)

            pygame.draw.rect(self.screen, (0,0,0), (1100, 460, 180, 40))
            pygame.draw.rect(self.screen, (255,255,255), (1100, 460, 180, 40), 3)
            self.screen.blit(self.font.render("Asem", True, (255,255,255)), (1110, 468))
        super().blit()


class Passcode():
    '''
    Keypad next to the door of the scene 5. Checks the code as soon as 4 digits are typed
    '''
    def __init__(self):
        self.screen = screen
        self.secret = dialog_data["scene5"]["password"]
        self.value = ""
        self.active = False
        self.unlocked = False
        self.font = load_font(64)
        self.hint_font = load_font(20)
        self.rect = pygame.Rect(0, 0, 520, 240)
        self.rect.center = (640, 520)
        self.sfx_channel = pygame.mixer.Channel(1)

    def update(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.value = ""
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.value = self.value[:-1]
            elif event.unicode and event.unicode in "0123456789":
                self.value += event.unicode
                if len(self.value) == len(self.secret):
                    self.check()
            if not self.active:
                break

    def check(self):
        if self.value == self.secret:
            self.sfx_channel.play(sfx["correct"])
            self.unlocked = True
            self.active = False
        else:
            self.sfx_channel.play(sfx["wrong"])
        self.value = ""

    def blit(self):
        pygame.draw.rect(self.screen, (0,0,0), self.rect)
        pygame.draw.rect(self.screen, (255,255,255), self.rect, 5)
        for i in range(len(self.secret)):
            slot = pygame.Rect(self.rect.x + 60 + i * 104, self.rect.y + 40, 88, 100)
            pygame.draw.rect(self.screen, (255,255,255), slot, 3)
            if i < len(self.value):
                digit = self.font.render(self.value[i], True, (255,255,255))
                self.screen.blit(digit, digit.get_rect(center = slot.center))
        hint = self.hint_font.render("0-9 type     ESC step away", True, (150,150,150))
        self.screen.blit(hint, hint.get_rect(center = (self.rect.centerx, self.rect.bottom - 44)))


class Piano():
    '''
    Piano from the scene 5. The letter keys play the notes with the same names
    '''
    keys = {
        pygame.K_c : "C",
        pygame.K_d : "D",
        pygame.K_e : "E",
        pygame.K_f : "F",
        pygame.K_g : "G",
        pygame.K_a : "A",
        pygame.K_b : "B"
    }

    def __init__(self):
        self.screen = screen
        self.active = False
        self.font = load_font(32)
        self.hint_font = load_font(20)
        self.rect = pygame.Rect(0, 0, 640, 260)
        self.rect.center = (640, 520)
        self.sfx_channel = pygame.mixer.Channel(1)
        #each note has its own channel, so the previous notes keep ringing
        self.channels = {note : pygame.mixer.Channel(8 + i) for i, note in enumerate(piano_notes)}

    def update(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.active = False
                break
            if event.key in self.keys:
                note = self.keys[event.key]
                #as loud as the other sound effects
                self.channels[note].set_volume(self.sfx_channel.get_volume())
                self.channels[note].play(piano_notes[note])

    def blit(self):
        pygame.draw.rect(self.screen, (0,0,0), self.rect)
        pygame.draw.rect(self.screen, (255,255,255), self.rect, 5)
        pressed = pygame.key.get_pressed()
        for i, (key, note) in enumerate(self.keys.items()):
            white = pygame.Rect(self.rect.x + 41 + i * 80, self.rect.y + 30, 76, 160)
            pygame.draw.rect(self.screen, (150,150,150) if pressed[key] else (255,255,255), white)
            letter = self.font.render(note, True, (0,0,0))
            self.screen.blit(letter, letter.get_rect(center = (white.centerx, white.bottom - 32)))
        #the black keys are only for the look. There is none between E and F
        for i in (0, 1, 3, 4, 5):
            pygame.draw.rect(self.screen, (0,0,0), (self.rect.x + 95 + i * 80, self.rect.y + 30, 48, 90))
        hint = self.hint_font.render("A-G play     ESC step away", True, (150,150,150))
        self.screen.blit(hint, hint.get_rect(center = (self.rect.centerx, self.rect.bottom - 36)))
