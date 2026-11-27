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
- Citra core in RetroArch; it fails on the Azahar core. Mii faces don't draw on the Citra core (a plain square).

- Our own words (no clean text in the game): `data/words.tsv`, one line per
  language, name_EN / _FR / _GE / _IT / _SP, said with `words.local`. So far:
  coins (the user agreed; only said when they change). Not native-checked.

## Layout

- `mod/system.py`: console and version; the research tools take
  `--system mod/system.py`. `mod/versions/`: one file per game version.
- `docs/memory-map.md`: what we know about memory and the game file.
- `tools/watch_scene.py`: logs what changes in the current scene while the user
  makes known presses; `tools/panes.py`: lists panes.
- `extracted/` (not in git): the game's files unpacked for research.

- `mod/game/scene.py` (the game's current scene), `layers.py` (what is drawn),
  `panes.py` (boxes and their words), `language.py`. No speech there.
- `mod/screens/`: `file_menu.py`, `pause.py`, `question.py` (every Yes/No
  question), `everything.py` (the general reader, last). `mod/words.py`: our words per language.
- `mod/keys.py`: the mod's keys. C: the coins, where the game shows them
  (sighted players see them all the time; the user's wish).
- The keyboard keys for giving the user sequences: see
  `..\WarioAccess\CLAUDE.md`.
- `kit/`: this game's copy of RetroAccessKit (3DS parts only), made by
  the kit's `sync.py`; never edit it here. Research tools:
  `python -I kit\run.py TOOL --system mod/system.py`.

## Game file

Found by itself (`mod/paths.py`: the most recent game in RetroArch's
recent games whose product code is a version in `mod/versions/`); never
copied here. Decrypted; the name says "modified", so it may differ from
the original. Product code CTR-P-BPJP, program 000400000018A500.

## Where we stopped (2026-11-24, evening)

- The user is playing a new file (slot 2 or 3) to test dialogue and reach a
  results screen. Next: look at the results screen's score number while they
  wait on it; then NEW and medals on the game list. Café: later, maybe.
- Start the mod in the background only when the user says go. For a new
  screen, run `tools/watch_scene.py "recordings/<date> <what>"` next to it.
- Save backup of 20:14 in `recordings/2026-11-24 save backup`.

## Status

What the user still has to test: `docs/to-test.md`. Keep it up to date: add
to it with every change they can hear, and tick off what they confirm.

The user's log of what was said: `mod/mod.log` (fresh each run).

- [x] Memory found and read, also after a restart; the mod reconnects by itself.
- [x] What is drawn, every text box by name, the current scene
  (docs/memory-map.md). Game unpacked (`tools/extract.py`); Ghidra project
  Megamix, program code.bin, with WarioAccess's; `ghidra_scripts/Look.java`.
- [x] File menu and slot list: confirmed live by the user (2026-11-24). The way
  for a screen of its own: current scene, its state and cursor, then words
  from its panes. Test going in, out and back.
- [x] Pause menu: right in the log (Continue, Quit); the user's ears: to-test.
- [ ] Yes/No questions (one shared box, cursor = the arrow's height): to-test.
  Talk choices (cmn_select_talk) not seen yet.
- [x] C says the coins; our words per language.
- [ ] General reader (`mod/screens/everything.py`, last in SCREENS): every text
  that appears or changes on screens without their own file. The user: mostly
  works; then fixed (see to-test). `scene.ready` keeps it quiet while a scene
  comes in (SCENE_READY in the version file). Keep box names out of it
  unless they are general: the user dislikes hacks.
- [ ] Pictures without words: NEW, medals, question marks on the game list (the
  selected game's number is known). The results' score number.
- [ ] Find scenes and screens in the code and the labelled texts, so the user
  needn't visit every screen; own files only where needed.
- [ ] "... ready" (said by the kit) is still English.

After every change: `python -I tools/replay_all.py`.
