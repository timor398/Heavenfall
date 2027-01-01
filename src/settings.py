"""Everything the player can set, in the order of the settings menu
(Control+M). Its words are in data/strings, setting_<name>. The code that
obeys one imports it and reads its value each time. The mod's keys are in
keys.py; the menu has a page to change them."""

import paths
from verticalblank.options import Choice, Menu, Submenu, Switch, Volume

# The parts of a menu's line (screens/parts.py), the same in every menu
RATING = Switch("ratings", True, about=True)
STAR = Switch("stars", True, about=True)
FLOW = Switch("flow", True, about=True)
HIGH_SCORE = Switch("high_scores", True)
DESCRIPTION = Switch("descriptions", True, about=True)
# Other text (screens/other_text.py)
BUBBLES = Switch("bubbles", True, about=True)       # what a rhythm game writes while it is played
PRACTICE_COUNT = Switch("practice_count", True, about=True)     # "4 more times!", "Clear"
CHARGE_TIMER = Choice("charge_timer", ("off", "speech", "sounds"), "speech", about=True)     # Charging Chicken (cues/charging_chicken.py)
HINTS = Switch("hints", True, about=True)           # which button does what, wherever the game shows it
TOUCH_BUTTONS = Switch("touch_buttons", True, about=True)   # "Café", "Open Map" on the lower screen
SAVING = Switch("saving", True, about=True)         # "Saving..."
MAP_PICTURE = Switch("map_picture", True, about=True)       # what the map looks like (screens/world_map.py)
POSITIONS = Switch("positions", True, about=True)   # "3 of 10", in every menu (ctx.position)
# The sounds in the rhythm games (cues)
STAR_BEEP = Switch("star_beep", True, about=True)
STAR_BEEP_VOLUME = Volume("star_beep_volume", when=STAR_BEEP)
CHARGE_TIMER_VOLUME = Volume("charge_timer_volume", when=CHARGE_TIMER.at("sounds"))
SICK_BEATS = Switch("sick_beats", True, about=True)
UPDATES = Switch("updates", True, about=True)       # look for a new version at the start (update.py)

MENU = Menu([Submenu("speech", [RATING, STAR, FLOW, HIGH_SCORE, DESCRIPTION, MAP_PICTURE, BUBBLES, PRACTICE_COUNT,
                                CHARGE_TIMER, HINTS, TOUCH_BUTTONS, SAVING, POSITIONS]),
             Submenu("sounds", [STAR_BEEP, STAR_BEEP_VOLUME, CHARGE_TIMER_VOLUME, SICK_BEATS]), UPDATES], paths.SETTINGS, positions=POSITIONS)
