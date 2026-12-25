'''
Layouts of the seven basement rooms.

layout: one character is one tile
    #   wall. Walls right above the floor get a front side by themselves
    .   floor
    <   the way the player came from. It is blocked: "No Way Back"
    >   exit. Stepping on it starts the next scene

floor, wall: file names from images/topdown/tiles
ambient: color of the room outside of the lantern light. Smaller numbers = darker room
start, facing: where the player appears

props: everything placed in the room
    image   file name from images/topdown/props
    cell    left bottom tile of the prop (x, y), counting from 0
    size    how many tiles it takes (width, height), (1, 1) by default
    layer   "object" - solid, the player can walk behind it (default)
            "wall"   - hangs on a wall
            "floor"  - lies on the floor, the player can walk over it
    lift    how many pixels to move the picture up
    text    which dialog from dialogs.json to show: (scene, item)
    speed   frames per letter of that dialog, 1 by default
    name    lets the scene find this prop to do something special with it
'''

#the corridor of the scene 7 is so long that the music ends before the player can see the other end
CORRIDOR = 140
#the blood on its walls repeats every 24 tiles: picture, tile, how high it is
BLOOD = [
    ("blood_splash1", 2, 1),
    ("blood_hand", 5, 6),
    ("blood_drips", 8, 2),
    ("blood_smear", 11, 5),
    ("blood_splash2", 16, 1),
    ("blood_hand", 18, 3),
    ("blood_drips", 21, 2)
]

ROOMS = {
    "scene1" : {
        "floor" : "floor_planks",
        "wall" : "wall_concrete",
        "ambient" : (62, 58, 80),
        "start" : (7, 8),
        "facing" : "up",
        "layout" : [
            "################",
            "################",
            "################",
            "#..............#",
            "#..............#",
            "#..............#",
            "#..............#",
            "#..............#",
            "#..............#",
            "#######<########",
        ],
        "props" : [
            {"image" : "table", "cell" : (2, 3), "size" : (3, 1), "text" : ("scene1", "notebook")},
            {"image" : "puddle", "cell" : (11, 6), "size" : (3, 2), "layer" : "floor", "text" : ("scene1", "puddle")},
            {"image" : "door_closed", "cell" : (8, 2), "layer" : "wall", "name" : "door"},
        ]
    },

    "scene2" : {
        "floor" : "floor_dirt",
        "wall" : "wall_concrete",
        "ambient" : (78, 72, 92),
        "start" : (5, 11),
        "facing" : "up",
        "layout" : [
            "##############################",
            "##############################",
            "##############################",
            "####...............###########",
            "####...............###########",
            "####...............###########",
            "####...########....###########",
            "####...########....###########",
            "####...########....###########",
            "####...########..............>",
            "####...########..............>",
            "####...########..............>",
            "#####<########################",
        ],
        "props" : [
            {"image" : "jar", "cell" : (4, 3)},
            {"image" : "paper", "cell" : (11, 4), "layer" : "floor", "text" : ("scene2", "papernote1")},
            {"image" : "jar", "cell" : (17, 3)},
            {"image" : "jar", "cell" : (18, 3)},
        ]
    },

    "scene3" : {
        "floor" : "floor_tile",
        "wall" : "wall_brick",
        "ambient" : (62, 58, 80),
        "start" : (1, 7),
        "facing" : "right",
        "layout" : [
            "########################",
            "########################",
            "########################",
            "#......................#",
            "#......................#",
            "#......................#",
            "#......................#",
            "<......................#",
            "#......................#",
            "########################",
        ],
        "props" : [
            {"image" : "stain1", "cell" : (7, 6), "layer" : "floor"},
            {"image" : "stain2", "cell" : (12, 5), "layer" : "floor"},
            {"image" : "stain2", "cell" : (14, 8), "layer" : "floor"},
            {"image" : "stain1", "cell" : (17, 5), "layer" : "floor"},
            {"image" : "stain1", "cell" : (20, 7), "layer" : "floor"},
            {"image" : "bed", "cell" : (2, 4), "size" : (2, 2)},
            {"image" : "stool", "cell" : (5, 3)},
            {"image" : "stool", "cell" : (7, 3)},
            {"image" : "portrait", "cell" : (9, 2), "layer" : "wall", "lift" : 5, "text" : ("scene3", "painting"), "name" : "painting"},
            {"image" : "cabinet_low", "cell" : (10, 3), "size" : (2, 1)},
            {"image" : "bed_bloody", "cell" : (14, 4), "size" : (2, 2)},
            {"image" : "bed_bloody", "cell" : (18, 4), "size" : (2, 2), "name" : "skull"},
            {"image" : "skull", "cell" : (18, 4), "size" : (2, 2), "lift" : 25, "name" : "skull"},
            {"image" : "door_closed", "cell" : (22, 2), "layer" : "wall", "name" : "door"},
            {"image" : "paper", "cell" : (5, 6), "layer" : "floor", "text" : ("scene3", "papernote2"), "speed" : 2},
        ]
    },

    "scene4" : {
        "floor" : "floor_tile",
        "wall" : "wall_brick_pipes",
        "ambient" : (62, 58, 80),
        "start" : (10, 8),
        "facing" : "up",
        "layout" : [
            "########################",
            "########################",
            "########################",
            "#......................#",
            "#......................#",
            "#......................#",
            "#......................#",
            "#......................#",
            "#......................#",
            "##########<#############",
        ],
        "props" : [
            {"image" : "flag", "cell" : (7, 2), "size" : (3, 1), "layer" : "wall", "lift" : 3},
            {"image" : "poster", "cell" : (14, 2), "size" : (2, 1), "layer" : "wall", "lift" : 3},
            {"image" : "shelf", "cell" : (1, 3), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (3, 3), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (5, 3), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (17, 3), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (21, 3), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (3, 7), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (5, 7), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (15, 7), "size" : (2, 1)},
            {"image" : "shelf", "cell" : (17, 7), "size" : (2, 1)},
            {"image" : "locker_open", "cell" : (12, 3), "name" : "locker"},
            {"image" : "door_closed", "cell" : (20, 2), "layer" : "wall", "name" : "door"},
            {"image" : "paper", "cell" : (10, 6), "layer" : "floor", "text" : ("scene4", "papernote3"), "name" : "note"},
        ]
    },

    "scene5" : {
        "floor" : "floor_slab",
        "wall" : "wall_block",
        "ambient" : (62, 58, 80),
        "start" : (4, 8),
        "facing" : "up",
        "layout" : [
            "##################",
            "##################",
            "##################",
            "#................#",
            "#................#",
            "#................#",
            "#................#",
            "#................#",
            "#................#",
            "####<#############",
        ],
        "props" : [
            {"image" : "cupboard", "cell" : (3, 3), "size" : (2, 1), "text" : ("scene5", "cabinet")},
            {"image" : "cupboard", "cell" : (5, 3), "size" : (2, 1), "text" : ("scene5", "cabinet")},
            {"image" : "piano", "cell" : (8, 3), "size" : (3, 1), "text" : ("scene5", "piano"), "name" : "piano"},
            {"image" : "door_closed", "cell" : (12, 2), "layer" : "wall", "name" : "door"},
            {"image" : "keypad", "cell" : (13, 2), "layer" : "wall", "lift" : 10, "name" : "keypad"},
            {"image" : "paper", "cell" : (9, 6), "layer" : "floor", "text" : ("scene5", "papernote4"), "name" : "paper"},
        ]
    },

    "scene6" : {
        "floor" : "floor_wood",
        "wall" : "wall_panel",
        "ambient" : (92, 84, 104),
        "start" : (2, 12),
        "facing" : "up",
        "layout" : [
            "##############################",
            "##############################",
            "##############################",
            "########################.....#",
            "########################.....#",
            "########################.....#",
            "########################.....#",
            "########################.....#",
            "########################.....#",
            "########################.....#",
            "#............................#",
            "#............................#",
            "#............................#",
            "##<###########################",
        ],
        "props" : [
            {"image" : "door_closed", "cell" : (26, 2), "layer" : "wall", "name" : "door"},
            {"image" : "paper", "cell" : (11, 11), "layer" : "floor", "text" : ("scene6", "papernote5")},
        ]
    },

    "scene7" : {
        "floor" : "floor_tile",
        "wall" : "wall_concrete",
        "ambient" : (92, 84, 104),
        "start" : (CORRIDOR - 2, 5),
        "facing" : "up",
        "layout" :
            ["#" * CORRIDOR] * 3 +
            ["#" + "." * (CORRIDOR - 2) + "<"] * 3 +
            ["#" * (CORRIDOR - 2) + "<#"],
        "props" : [
            {"image" : image, "cell" : (start + x, 2), "layer" : "wall", "lift" : lift}
            for start in range(0, CORRIDOR, 24) for image, x, lift in BLOOD if start + x < CORRIDOR - 2
        ]
    },
}
