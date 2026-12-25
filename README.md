# GONE game project
GONE is a short story-focused horror game about a student who gets lost in the basement of his university. It is made with pygame.

It started as a side-scroller and is now a top-view game: walk around, read the notes, solve the puzzles and do not get caught.

## Further development
As of 5th of August 2024 I, n-n06, have started complete refactor of the code of the game to make it more suitable for modern Python project standards. I hope that I will finish polishing this project very soon so that people could enjoy optimized playing experience.


### Installation
1. Clone the github repo at:
```
git clone https://github.com/Zhanar1s/Game-Jam
```
2. Install pygame and OpenCV (it plays the video of the jumpscare):
```
pip install -r game/documentation/requirements.txt
```
On Python 3.14 and newer this installs `pygame-ce`, because the regular `pygame` has no build for it. The code is the same for both, just do not install them together.

3. Run the main.py file
```
python game/main.py
```
To start from a particular scene, add its name: `python game/main.py scene4`. The names are `intro`, `scene1` - `scene7`, `limbo`, `university` and `finale`.

### Run the game
1. Customization in the settings tab: volume of sound effects and music
2. Press Play to play

### Controls
- Arrow keys `UP`, `DOWN`, `LEFT`, `RIGHT` = corresponding movements
- `Z` = interact, next line of the text
- `0`-`9`, `BACKSPACE` = type a code on the keypad
- `A`-`G` = play the notes with the same names on the piano
- `ESC` = pause menu. At the keypad and the piano: step away

### Project structure
```
game/
    main.py             starts the game
    monster_demo.py     small demo of the monster's walking animation, not a part of the game
    src/                all of the code
        scenemanager.py     main loop, switching between the scenes
        scenes.py           what happens in each scene
        rooms.py            layouts of the rooms and the things in them
        tilemap.py          turns a layout into a picture, knows where it is possible to walk
        spriteclasses.py    player, monster, witch, doors and other objects
        interaction.py      text box, keypad, piano
        lighting.py         lantern light, fades between the rooms
        jumpscare.py        the video when the monster catches the player, and the crash after it
        menu.py             menu and settings
        soundbar.py         sounds and music
        utils.py            loading of pictures and fonts, buttons, sliders
        config.py           window and tile size
    images/             pictures, the top-view ones are in topdown/
    music/, sfx/        music and sound effects
    text/               dialogs.json with all of the texts, the font
    documentation/      requirements, plot (spoilers!), attribution of the sounds
```
The code loads the assets with paths relative to `game/`, so `main.py` and `monster_demo.py` have to stay there. They can be started from any folder.

### Rooms
The rooms are top-view maps made of 16x16 tiles. All of the layouts are in `game/src/rooms.py`, the pictures are in `game/images/topdown`. How to describe a room is explained at the top of `rooms.py`.

### Authors
- Makymov Alikhan
- Akmurzayev Zhanarys
- Zhantuar Nursultan
- Abisheva Yasmin
- Marzabayeva Diana

### Attributions
All of the musical soundtrack was written by Zhantuar Nursultan. 
All of the assets were made by Abisheva Yasmin and Marzabayeva Diana (except the friend's sprites - they were available with no attribution)
The top-view character, tiles and furniture were redrawn after these original assets.
All of the sound effects were recorded by their correspoding authors in `attribution.txt`. The exceptions are no-attribution-required files.
