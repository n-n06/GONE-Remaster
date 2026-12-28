import os

'''
The room where the game continues after it crashed. The file is in the folder of the game,
which is the current folder while it runs (see main.py)
'''
SAVE_FILE = "save.txt"


def save(scene):
    try:
        with open(SAVE_FILE, "w", encoding = "utf-8") as file:
            file.write(scene)
    except OSError:
        pass


def load(scenes):
    '''
    Returns the saved room, or None if there is no save. scenes are the names that can be in it
    '''
    try:
        with open(SAVE_FILE, encoding = "utf-8") as file:
            scene = file.read().strip()
    except OSError:
        return None
    return scene if scene in scenes else None


def clear():
    try:
        os.remove(SAVE_FILE)
    except OSError:
        pass
