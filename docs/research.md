# Research

How to look inside Megamix. The method is the kit's (`method.md` and `dev-server.md`). Before researching something new, look in `memory-map.md` and `resources.md`.

## Views

Reports for `dev view` and `dev record`. Each is written in the file named here.

- `scene` (`game/views.py`): the current scene, the talk box, every screen drawn and the texts. `close=4F3BC8` shows more of one screen and its panes.
- `texts` (`game/views.py`): every text showing.
- `star` (`game/skill_star.py`): the Skill Star. Record it with `--whole`.
- `scripts` (`game/tickflow.py`): the running scripts. `scripts=406020` also finds who holds one; record that with `--whole --every 10`.
- `reward` (`game/reward.py`) and `panes` (`game/views.py`): these read the whole heap, and the mod waits 75 to 160 ms. Only when asked, never during a rhythm game.

For a new screen: `dev record scene --folder "2026-12-28 shop"`, then `dev press` a known sequence.

## Save states

Slot 0 is the user's own. Made on 2026-12-06:

- 91: the Perfect Campaign notice
- 92: a talk choice in Challenge Land
- 93: Rhythm Tweezers' practice talk
- 94: the start of Frog Hop
- 95: the start of Barbershop Remix, before the tower's flow was fixed
- 96 and 97: Hairold's tower talk

Of the US game, made on 2026-12-31, with the progress of the user's European save from 91 on:

- 90: the title, with its own save, which is nearly new
- 91 and 92: the file menu, the game list
- 93: the Café
- 94: Lush Woods, on Songbird Tower
- 95: Challenge Land
- 96: Super Samurai Slice, just before the Skill Star
- 97: Play Intro, from where the endings can be reached
- 98: Tibby's talk with his mother

## The code: Ghidra

The project is Megamix, the program `code.bin`. The game's files are unpacked in `extracted` by `tools/extract.py`. The scripts are the kit's (its `tools.md`):

    python -I -m verticalblank ghidra run Megamix Look.java 0x280560 --program code.bin

- The C of every function is in `megamix_decompiled.txt`, next to the Ghidra projects, made with `DumpAll.java`. Search that first, it needs no Ghidra.
- For raw instructions: capstone, a Python package.

The game's own scripts (Tickflow) are decompiled in `extracted/tickompiler`: the drum lesson, the endings and the games. Memory map, "Tickflow".

## Memory for the tests

The unit tests need no recordings: `tests/unit/made_up.py` makes a scene, and screens with text boxes, as the game lays them out.
