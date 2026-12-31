"""Everything the player can set, in the order of the settings menu
(Control+M). Its words are in data/strings, setting_<name>. The code that
obeys one imports it and reads its value each time. The mod's keys are in
keys.py; the menu has a page to change them."""

import paths
from verticalblank.options import Menu, Submenu, Switch, Volume

# The parts of a menu's line (screens/parts.py), the same in every menu
RATING = Switch("ratings", True, about=True)
STAR = Switch("stars", True, about=True)
FLOW = Switch("flow", True, about=True)
HIGH_SCORE = Switch("high_scores", True)
DESCRIPTION = Switch("descriptions", True, about=True)
# Other text (screens/other_text.py)
BUBBLES = Switch("bubbles", True, about=True)       # what a rhythm game writes while it is played
HINTS = Switch("hints", True, about=True)           # which button does what, wherever the game shows it
TOUCH_BUTTONS = Switch("touch_buttons", True, about=True)   # "Café", "Open Map" on the lower screen
SAVING = Switch("saving", True, about=True)         # "Saving..."
MAP_PICTURE = Switch("map_picture", True, about=True)       # what the map looks like (screens/world_map.py)
POSITIONS = Switch("positions", True, about=True)   # "3 of 10", in every menu (ctx.position)
# The sounds in the rhythm games (cues)
STAR_BEEP = Switch("star_beep", True, about=True)
STAR_BEEP_VOLUME = Volume("star_beep_volume", when=STAR_BEEP)
SICK_BEATS = Switch("sick_beats", True, about=True)
UPDATES = Switch("updates", True, about=True)       # look for a new version at the start (update.py)

MENU = Menu([Submenu("speech", [RATING, STAR, FLOW, HIGH_SCORE, DESCRIPTION, MAP_PICTURE, BUBBLES, HINTS,
                                TOUCH_BUTTONS, SAVING, POSITIONS]),
             Submenu("sounds", [STAR_BEEP, STAR_BEEP_VOLUME, SICK_BEATS]), UPDATES], paths.SETTINGS, positions=POSITIONS)
