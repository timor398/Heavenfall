"""Europe: Rhythm Paradise Megamix (English, French, German, Spanish,
Italian). docs/memory-map.md explains the addresses. A kind is the address of
an object's function table: every object starts with it."""

PRODUCT = "CTR-P-BPJP"
LANGUAGE_FOLDERS = {"EU%smessage" % code: code for code in ("EN", "FR", "GE", "IT", "SP")}
HEAP = 0x2C00000    # where the heap (08000000) starts in the emulated memory
RECORD_TOO = {"screens": (0x30C00000, 0x1600000)}   # linear memory with the screen objects
LAYERS = 0x54EFFC           # pointer to the object holding the lists of screens
CURRENT_SCENE = 0x54EFDC    # pointer to the object whose +4 is the current scene
PAUSE = 0x52F4F0            # pointer to the pause menu's screen object
PAUSE_KIND = 0x4F04C4
TITLE_SCENE = 0x4F02D4      # kind: title screen and file menu
LIST_SCENE = 0x4F2B20       # kind: the game list
SAVE = 0x54D448             # pointer to the save data (0024DB14)
CHALLENGE_SCENE = 0x4F1DAC  # kind: Challenge Land, with the list of challenges
CHALLENGE_TRAIN_SCENE = 0x4F3410    # kind: the Challenge Train between two games (0029BABC)
TOWER_SCENE = 0x4EFD10      # kind: a tower's game list
# kind -> (offset, size, value) while the player has it in hand. The game list:
# 1 while it comes in, 101 (hex) while an event plays, like talk after a game.
# A tower the same way, and 100 while it moves on to the next game.
SCENE_READY = {LIST_SCENE: (0x200, 4, 0), TOWER_SCENE: (0xFC, 2, 0)}
RODATA = range(0x39A000, 0x521000)     # every kind is in here
TEXT_BOX = 0x4F820C
TALK_BOX = 0x54D044         # pointer to the talk box last started
BUTTONS = 0x54EFC8          # pointer; its +4 points to the buttons (+4 held, +8 pressed; A 1, B 2, Start or Select 8)
SOUND_PLAYER = 0x54EFE8     # pointer to the object that plays the sounds (game/sound.py)
# kinds that run one Tickflow script: the drum lesson's, the endings', the game records', the last picture's
SCRIPT_RUNNERS = (0x4F9EA0, 0x4FA5AC, 0x4FA65C, 0x4FB7E8)
SCRIPT_MANAGER = 0x54F024   # pointer to the object that runs the scripts and their music (game/rhythm.py)
VIRUS_SCRIPT = 0x4FAE5C     # kind: runs the scripts of Sick Beats, one for each virus
LAUGH_FILE = 0x54           # number of the sound file with the virus's laugh (game/sick_beats.py)
LAUGH_SCORE = 0x7CA         # in it, where the score of the laugh starts, after its tempo
SCORE_VARIABLES = 0x5B66C0  # the variables all sound scores share, 16 to 31, 2 bytes each (00200068)
STAR_MANAGER = 0x54F018     # pointer to the Skill Star manager (game/skill_star.py)
JUDGES = 0x54F034           # pointer to what judges a game; +5 which of a game's marks is the star's
STAR_MARK = 0x54D2D0        # the mark from which on the Skill Star is won (0024DF44)
LESSON = 0x406F50           # Tickflow: the drum lesson ("Play Intro"), shared by first time and replays
LESSON_RETURN = 0x4080E0    # its last instruction: return
# The endings with credits (Tickflow; their list at 00342970, scenes 56 hex on):
# script -> where a skip sends it, the first of these still ahead: past the talk, the credits and the wait for
# the music, onto the game's own fade (Lush Tower) or the return (the other).
# The picture after the last talk of the story has two: past the wait for the
# picture, to the narrator's goodbye, and from there onto the fade. The game
# records (how often each game was played): onto their fade.
ENDINGS = {0x406020: (0x4062A4,), 0x4062BC: (0x406788,), 0x40AF54: (0x40AFA0, 0x40AFF4), 0x406BB0: (0x406C90,)}
TOUCH_ICON = 0x4F14B4       # kind: the touch buttons (game list icons, the Café, the settings)
CAFE_SCENE = 0x4F05E4
SHOP_SCENE = 0x4EFD7C
STREET_PASS_SCENE = 0x4F2B8C   # kind: the StreetPass Terrace, its list and the duel
GOAT_SCENE = 0x4F10E8      # kind: feeding the goat
MUSEUM_SCENE = 0x4F0728
BADGE_SCENE = 0x4F0124
MEMORIES_SCENE = 0x4F0268
MASCOT_SCENE = 0x4F06BC
# Tables of the labels of names and descriptions (game/places.py says what is where in them)
GAME_TABLE = 0x52B498       # the rhythm games
GATE_TABLE = 0x52E488       # the gates' trials
GATE_GAMES = 0x52E6C8       # the names of the gates' four games
TOWER_TABLE = 0x52E708
LAND_TABLE = 0x52EF80       # the rows of the game list, by world
MUSEUM_ROWS = 0x4C920C      # the museum's rows (game/museum.py)
BADGE_GRID = 0x543F5C       # columns, then rows
MASCOT_GRID = 0x5482E0
CHALLENGE_LISTS = 0x54F048  # pointer to the object with each world's challenges
CHALLENGE_WORLDS = 0x54CB78 # labels of the three worlds' names
CHALLENGE = 0x54F028      # pointer to the challenge being played; +108 how many games each stop has
# The numbers of the badges and mascots in their grids, and tables of their
# labels and the memories' by number (game/collection.py)
BADGE_NUMBERS = 0x4C747C
BADGE_NAMES = 0x52B01C
BADGE_HINTS = 0x52B06C
MASCOT_NUMBERS = 0x4C8BA0
MASCOT_NAMES = 0x52B0BC
MASCOT_ABOUTS = 0x52B10C
MEMORY_NAMES = 0x548304
MEMORY_ABOUTS = 0x548310
# The shop's tables (game/shop.py)
SHOP_SHELVES = 0x54C528     # the rhythm games on each shelf
SHOP_GAMES = 0x5296E4
SHOP_ITEMS = 0x528CC4
SHOP_MUSIC = 0x5297BC
CAFE_LOWER = 0x4F9D60       # kinds of the Café's touch pages: its own icons (manual, voice),
CAFE_SETTINGS_ICON = 0x4F9DA8   # the Settings / Close icon,
CAFE_SETTINGS = 0x4F9DCC    # the settings page,
CAFE_SETTING = 0x4F9E14     # one setting's page (control type, StreetPass, play log, timing)
SICK_BEATS_SCENE = 0x4F1974
CHARGING_CHICKEN_SCENE = 0x4F2A24
MONEY = 0x4F0458           # kind: the coins and Flow Balls on screen (game/money.py)
FALLING_COINS = 0x4FA044   # kind: the coins a rhythm game gave, falling (game/money.py)
RESULT_GAUGE = 0x4FA068    # kind: the results' score, counted up (+DC shown, +E0 final)
REWARD = 0x4F527C          # kind: what a StreetPass duel gave (game/reward.py)
