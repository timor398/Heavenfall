# Rhythm Heaven Megamix Access

Speech for Rhythm Heaven Megamix / Rhythm Paradise Megamix (3DS): menus and
text (the rhythm games are played by ear; few or no cues expected). The name
may change: it is only in `data/words.tsv`, this file and the folder name.
General rules: `..\CLAUDE.md`.

## Decisions (the user, 2026-11-24)

- European version first; all its languages from day one, no exceptions: text
  is read from the game in the language being played. Our own words need a
  version per language. The US version maybe, just in case: a new file in
  `mod/versions/`, nothing else.
- Citra core in RetroArch (`D:\RetroArch-Win64`); it fails on the Azahar
  core. Mii faces don't draw on the Citra core (a plain square).

- Our own words (no clean text in the game): `data/words.tsv`, one line per
  language, name_EN / _FR / _GE / _IT / _SP, said with `words.local`. So far:
  coins (the user agreed; only said when they change). Not native-checked.

## Layout

- `mod/system.py`: console and version; the research tools take
  `--system mod/system.py`. `mod/versions/`: one file per game version.
- `docs/memory-map.md`: what we know about memory and the game file.
- `extracted/` (not in git): the game's files unpacked for research.

- `mod/game/scene.py` (the game's current scene), `layers.py` (what is drawn),
  `panes.py` (boxes and their words), `language.py`. No speech there.
- `mod/screens/`: `file_menu.py`, `pause.py`, `everything.py` (the general
  reader, last). `mod/words.py`: our words per language.
- `mod/keys.py`: the mod's keys. C: the coins, where the game shows them
  (sighted players see them all the time; the user's wish).
- The user's keyboard and controller: see `..\WarioAccess\CLAUDE.md`.

## Game file

Path in `mod/paths.py`. Decrypted; the name says "modified", so it may
differ from the original. Product code CTR-P-BPJP, program 000400000018A500.

## Status

What the user still has to test: `docs/to-test.md`. Keep it up to date: add
to it with every change they can hear, and tick off what they confirm.

The user's log of what was said: `mod/mod.log` (fresh each run).

- [x] Memory found and read, also after a restart.
- [x] Every text box on screen is in memory by name (docs/memory-map.md;
  `tools/panes.py` lists them). Next: which ones really show, the cursor.
- [x] Game unpacked (`tools/extract.py`). Ghidra project Megamix, program
  code.bin, in the Tools folder's ghidra_projects (as for WarioAccess).
- [x] File menu and slot list, rebuilt on the game's own scene object (state and
  cursors). Confirmed live by the user, 2026-11-24. The way for every
  screen: current scene, its state and cursor, then words from its panes. The
  user wants one general reader, and tests of going in, out and back.
- [ ] General reader (`mod/screens/everything.py`, last in SCREENS): says every
  text that appears or changes on any screen without its own file, from the
  game's own draw lists (`mod/game/layers.py`). Right on two memory copies
  and live; the user: mostly works (2026-11-24). Then fixed, not heard yet:
  colour codes cut lines short, typed lines repeated, names after lines, names
  cutting off descriptions, the file menu read while fading, the screen behind
  a dialogue read. Open: the score number on the results (a picture?).
- [ ] Pause menu (`mod/screens/pause.py`): cursor from the code, not live yet.
- [ ] Messages typed letter by letter: does it wait for the whole text?
- [ ] The user shouldn't have to visit every screen: find scenes and screens
  in the code and the labelled texts; own files only where needed.
- [ ] A second game state (pictures without words: NEW, question marks, medals).
- [ ] "... ready" (said by the kit) is still English.

After every change: `python -I tools/replay_all.py`.
