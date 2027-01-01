"""Charging Chicken: the number that counts the beats down while the car is
charged. No speech here. docs/memory-map.md, "Charging Chicken".

It is a picture, so it is worked out the way the game picks the picture
(001ED9F4)."""

import struct

import system
from game import scene

KIND = system.VERSION.CHARGING_CHICKEN_SCENE
STEP, CHARGING, LET_GO = 0x644, 3, 4    # in the scene: the player holds the button; let go in time to drive
BLOCKS = 0x645                  # four for each beat to charge
CHARGED, FULL = 0x648, 0x64C    # ticks (float): charged so far, and at zero
TICKS = 48                      # in a beat
TIMER_ON = 0x800                # 0: the player has to count alone
GROUP, ARCHIVE = "GROUP_COMMON_VOICE_EN", 1373    # the group file and the wave archive in it that hold SOUNDS
# {number: (sample, volume)}: "three", "two", "one", and the lower of the two voices
# SE_WOMAN_HAI_EN picks from. The volumes make them equally loud (RMS).
SOUNDS = {3: (2, 0.85), 2: (1, 1.0), 1: (0, 0.8), 0: (5, 0.57)}
PICTURE, SCALE = 0x2B8, 0x5C    # the number's picture; its size there, 0 once it shrank away


def real(mem, address):
    return struct.unpack("<f", mem.bytes(address, 4))[0]


def playing(mem):
    """Is this game on, its practice too?"""
    return scene.current(mem, KIND) is not None


def timer(mem):
    """The number that shows, None while there is none."""
    here = scene.current(mem, KIND)
    if here is None or mem.u8(here + STEP) != CHARGING or not mem.u8(here + TIMER_ON):
        return None
    charged = real(mem, here + CHARGED)
    if charged >= real(mem, here + FULL) + TICKS or real(mem, mem.u32(here + PICTURE) + SCALE) <= 0:
        return None
    return mem.u8(here + BLOCKS) // 4 - int(charged / TICKS)


def to_zero(mem):
    """How many ticks are left until the timer is at zero, while it counts."""
    here = scene.current(mem, KIND)
    return real(mem, here + FULL) - real(mem, here + CHARGED)


def charged(mem):
    """Is the button held, or was it let go late enough for the car to drive?
    False once the game called the charge off."""
    here = scene.current(mem, KIND)
    return here is not None and mem.u8(here + STEP) in (CHARGING, LET_GO)
