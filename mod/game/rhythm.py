"""The rhythm game being played, and whether it is still the practice. No
speech here. docs/memory-map.md, "Practice or real game"."""

import system
from game import scene

GAMES = range(0x44)     # the scene numbers of the rhythm games, remixes and endless games too
SCRIPTS, SKIP = system.VERSION.SCRIPT_MANAGER, 0xA30

# The text boxes the rhythm games write in while they are played, by the
# game's layout files (EUlayout: common.zlib, and those with a game's name).
BUBBLES = {
    "window_T",                                 # cmn_window: speech bubbles, practice talk too
    "T_msg_00",                                 # cmn_text: words without a bubble
    "T_title", "T_artist",                      # cmn_info: the song
    "T_lylic", "T_lylic_D", "T_lylic_U",        # cmn_lylic: the words of a song
    "text",                                     # cmn_subtitlesH
    "speechT",                                  # agbTap
    "T_board_00", "T_board00",                  # agbClap, ntrNinja: the signs
    "windo0w2_T", "window2_T", "live_T",        # ctrInterpreter
    "T_robot_00", "T_robot_01", "one_00", "two_00",     # ntrRobot: the factory's sign and its big number
    "T_text",                                   # rvlMuscle
    "T_message_00", "T_message_01", "T_message_02", "T_miss_msg_00",    # rvlRap
} | {"line%d_%02dT" % (line, n) for line in (1, 2) for n in range(1, 14)}   # cmn_subtitles


def practicing(mem):
    """Is a practice running? The game offers Skip in the pause menu from a
    practice's first line to its last (script command 6F, 00288D50), and at
    no other time. None: can't be told now."""
    at = mem.follow(SCRIPTS, SKIP)
    return None if at is None else bool(mem.u8(at))


def playing(mem):
    """Is a rhythm game being played for real, its practice over?"""
    return scene.number(mem) in GAMES and practicing(mem) is False
