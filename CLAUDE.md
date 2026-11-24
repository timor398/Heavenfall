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

## Layout

- `mod/system.py`: console and version; the research tools take
  `--system mod/system.py`. `mod/versions/`: one file per game version.
- `docs/memory-map.md`: what we know about memory and the game file.
- `extracted/` (not in git): the game's files unpacked for research.

## Game file

Path in `mod/paths.py`. Decrypted; the name says "modified", so it may
differ from the original. Product code CTR-P-BPJP, program 000400000018A500.

## Status

- [x] Memory found and read, also after a restart.
- [x] Every text box on screen is in memory by name (docs/memory-map.md;
  `tools/panes.py` lists them). Next: which ones really show, the cursor.
- [x] Game unpacked (`tools/extract.py`). Ghidra project Megamix, program
  code.bin, in the Tools folder's ghidra_projects (as for WarioAccess).
- [ ] File menu: slots speak live, but coming from the title or back from
  the slot list is silent (the user: broken). Don't patch it: the user wants
  one general reader built on the game's own idea of what is open (found
  with Ghidra), not one guessed rule per screen. Test going in, out and back.
- [ ] Fix shotlog.py: pictures and dumps must belong together.
- [ ] A on a slot (Start / Change Mii / Delete): record it.
- [ ] General rule for which layouts really show (Ghidra: who draws them?).
- [ ] "... ready" is still English: our own words per language.

After every change: `python -I tools/replay_all.py`.
