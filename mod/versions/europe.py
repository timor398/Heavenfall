"""Europe: Rhythm Paradise Megamix (English, French, German, Spanish,
Italian). Addresses: docs/memory-map.md says how sure each one is."""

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
LIST_SCREEN = 0x4F4EF0      # kind: the game list's screen; +70 low byte the selected game
SAVE = 0x54D448             # pointer to the save data (from the code: 0024DB14)
CHALLENGE_SCENE = 0x4F1DAC  # kind: Challenge Land, with the list of challenges (seen live 2026-11-28)
CHALLENGE_TRAIN_SCENE = 0x4F3410    # kind: the Challenge Train between two games (from the code: 0029BABC)
TOWER_SCENE = 0x4EFD10      # kind: a tower's game list (recordings/2026-11-28 back to the tower)
# kind -> (offset, size, value) while the player has it in hand. Game list +200
# (word): 1 while it comes in, 101 (hex) while an event plays (talk after a game),
# 0 in hand. A tower's +FC (half word, the same way; 100 while it moves on to
# the next game; the byte above is 1).
SCENE_READY = {LIST_SCENE: (0x200, 4, 0), TOWER_SCENE: (0xFC, 2, 0)}
RODATA = range(0x39A000, 0x521000)     # every kind (vtable) is in here
TEXT_BOX = 0x4F820C
TALK_BOX = 0x54D044         # pointer to the talk box last started
BUTTONS = 0x54EFC8          # pointer; its +4 points to the buttons (+4 held, +8 pressed; A 1, B 2, Start or Select 8)
SCRIPT_RUNNERS = (0x4F9EA0, 0x4FA5AC)   # kinds that run one Tickflow script, the same layout
                            # (where it is, where to go back): the drum lesson's; the endings'
                            # (seen live in Lush Tower's ending, 2026-11-28)
SCRIPT_MANAGER = 0x54F024   # pointer to the object that runs the scripts (game/rhythm.py)
STAR_MANAGER = 0x54F018     # pointer to the Skill Star manager (game/skill_star.py)
LESSON = 0x406F50           # Tickflow: the drum lesson ("Play Intro"), shared by first time and replays
LESSON_RETURN = 0x4080E0    # its last instruction: return
# The endings with credits (Tickflow; their list at 00342970, scenes 56 hex on):
# script -> where a skip sends it: past the talk, the credits and the wait for
# the music, onto the game's own fade (Lush Tower) or the return (the other).
ENDINGS = {0x406020: 0x4062B0, 0x4062BC: 0x406794}
TOUCH_ICON = 0x4F14B4       # kind: the touch buttons (game list icons, the Café, the settings)
CAFE_SCENE = 0x4F05E4
SHOP_SCENE = 0x4EFD7C       # kind: the shop (seen live 2026-12-28)
MUSEUM_SCENE = 0x4F0728     # these four and the four addresses below: from the code (game/cursor.py)
BADGE_SCENE = 0x4F0124
MEMORIES_SCENE = 0x4F0268
MASCOT_SCENE = 0x4F06BC
MUSEUM_ROWS = 0x4C920C      # the museum's rows, 1C hex bytes each; first how many games
BADGE_GRID = 0x543F5C       # columns, then rows
MASCOT_GRID = 0x5482E0
CHALLENGE_LISTS = 0x54F048  # pointer to the object with each world's challenges
SLIDING_SCENES = (LIST_SCENE, TOWER_SCENE, CAFE_SCENE)  # a move slides the next name in (scene.names_slide)
CAFE_LOWER = 0x4F9D60       # kinds of the Café's touch pages: its own icons (manual, voice),
CAFE_SETTINGS_ICON = 0x4F9DA8   # the Settings / Close icon,
CAFE_SETTINGS = 0x4F9DCC    # the settings page,
CAFE_SETTING = 0x4F9E14     # one setting's page (control type, StreetPass, play log, timing)
SICK_BEATS_SCENE = 0x4F1974    # kind (from the code; its viruses at +A4)
RESULT_GAUGE = 0x4FA068    # kind: the results' score, counted up (+DC shown, +E0 final)
