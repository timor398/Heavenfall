# Research

How to look inside Megamix. The method is the kit's (`method.md` and `dev-server.md`). Before researching something new, look in `memory-map.md` and `resources.md`.

## Views

Reports for `dev view` and `dev record`. Each is written in the file named here.

- `scene` (`game/scene.py`): the current scene, the talk box, every screen drawn and the texts. `close=4F3BC8` shows more of one screen and its panes.
- `texts` (`game/layers.py`): every text showing.
- `star` (`game/skill_star.py`): the Skill Star. Record it with `--whole`.
- `scripts` (`game/tickflow.py`): the running scripts. `scripts=406020` also finds who holds one; record that with `--whole --every 10`.
- `reward` (`game/reward.py`) and `panes` (`game/panes.py`): these read the whole heap, and the mod waits 75 to 160 ms. Only when asked, never during a rhythm game.

For a new screen: `dev record scene --folder "2026-12-28 shop"`, then `dev press` a known sequence.

## Save states

Slot 0 is the user's own. Made on 2026-12-06:

- 91: the Perfect Campaign notice
- 92: a talk choice in Challenge Land
- 93: Rhythm Tweezers' practice talk
- 94: the start of Frog Hop
- 95: the start of Barbershop Remix, before the tower's flow was fixed
- 96 and 97: Hairold's tower talk

## The code: Ghidra

The project is Megamix, the program `code.bin`. The game's files are unpacked in `extracted` by `tools/extract.py`. In this folder:

    python -I -m retroaccess ghidra --scripts ghidra_scripts run Megamix Look.java d:4F3BC8 --program code.bin

- `Look.java`: `d:` and an address prints its C, `r:` and an address lists who uses it.
- `Grep.java START END WORD`: every function between two addresses whose C has all the words. The whole code takes about 5 minutes.
- `DumpAll.java FILE 3`: the C of every function into one text file, each after a line `#### ADDRESS`, about 2 minutes. It is made already: `extracted/decompiled.txt`. Search that first, it needs no Ghidra.
- For raw instructions: capstone, a Python package.

The game's own scripts (Tickflow) are decompiled in `extracted/tickompiler`: the drum lesson, the endings and the games. Memory map, "Tickflow".

## Save backups

In `recordings`: "2026-11-24 save backup" and "2026-11-28 save backup before talk skip".
