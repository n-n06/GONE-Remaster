from array import array

import pygame
pygame.init()

def cut(sound, start, end, fade = 0):
    '''
    Takes only a part of a sound. All of the numbers are in seconds.
    fade is how long the end gets quieter, so that the sound does not stop with a click
    '''
    frequency, size, channels = pygame.mixer.get_init()
    frame = abs(size) // 8 * channels
    samples = array("h", sound.get_raw()[int(start * frequency) * frame : int(end * frequency) * frame])
    quiet = int(fade * frequency) * channels
    for i in range(1, quiet + 1):
        samples[-i] = samples[-i] * i // quiet
    return pygame.mixer.Sound(buffer = samples.tobytes())

#the steps with the axe get louder for 16 seconds, the rest of the file is silence.
#the loop is the last two scrapes of the axe. It is cut where the end meets the beginning without a click
axe_steps = pygame.mixer.Sound("sfx/axe_steps.mp3")

sfx = {
    "dooropen" : pygame.mixer.Sound("sfx/dooropen.wav"),
    "doorclose" : pygame.mixer.Sound("sfx/doorclose.wav"),
    "ambience" : pygame.mixer.Sound("sfx/ambience.wav"),
    "jumpscare" : pygame.mixer.Sound("sfx/jumpscare.ogg"),
    "metaldoorshut" : pygame.mixer.Sound("sfx/metaldoorshut.wav"),
    "steps" : pygame.mixer.Sound("sfx/steps.wav"),
    "wrong" : pygame.mixer.Sound("sfx/wrong.wav"),
    "correct" : pygame.mixer.Sound("sfx/correct.wav"),
    "twinkle" : pygame.mixer.Sound("sfx/twinkle.mp3"),
    "laughter" : pygame.mixer.Sound("sfx/laughter.mp3"),
    "timer" : pygame.mixer.Sound("sfx/timer.mp3"),
    "axe" : pygame.mixer.Sound("sfx/axe.mp3"),
    "axe_steps" : cut(axe_steps, 0, 15.9616),
    "axe_steps_loop" : cut(axe_steps, 11.9668, 15.9616)

}

#there are 7 notes from C to B after the melody, a new one starts every 1.9972 seconds
twinkle_extended = pygame.mixer.Sound("sfx/twinkle_extended.mp3")
piano_notes = {
    note : cut(twinkle_extended, 9.987 + i * 1.9972, 11.95 + i * 1.9972, fade = 0.3) for i, note in enumerate("CDEFGAB")
}
#8 channels is the default. The other 7 are for the notes of the piano
pygame.mixer.set_num_channels(8 + len(piano_notes))

music = {
    "menusong" : pygame.mixer.Sound("music/menusong.mp3"),
    "limbotheme" : pygame.mixer.Sound("music/limbotheme.mp3"),
    "finalesong" : pygame.mixer.Sound("music/finalesong.mp3"),
    "chase" : pygame.mixer.Sound("sfx/chase.mp3")
}
