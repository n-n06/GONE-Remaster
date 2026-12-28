import os
import sys

# The assets are loaded with relative paths, so the game has to run from its own folder
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from src.scenemanager import Game

if __name__ == "__main__":
    # "python main.py scene4" makes Play start from that scene. Handy for testing.
    # Without it the game continues from the save, if there is one
    game = Game(sys.argv[1] if len(sys.argv) > 1 else None)
    game.run()
