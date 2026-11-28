@kit/RULES.md

# Rhythm Heaven Megamix Access

Speech for Rhythm Heaven Megamix / Rhythm Paradise Megamix (3DS): menus and
text (the rhythm games are played by ear; few or no cues expected). The name
may change: it is only in `data/words.tsv`, this file and the folder name.
General rules: `kit/RULES.md`, loaded by the first line.

## Decisions (the user, 2026-11-24)

- European version first; all its languages from day one, no exceptions: text
  is read from the game in the language being played. Our own words need a
  version per language. The US version maybe, just in case: a new file in
  `mod/versions/`, nothing else.
- Citra core in RetroArch. Mii faces don't draw on the Citra core (a plain square).
  Also the Azahar core and Azahar on its own (2026-11-28, for players who
  only have Azahar; read straight from azahar.exe, New 3DS memory layout
  found by the kit). Azahar refused the "Decrypted_modified" file (its
  other parts are still encrypted, every header says encrypted); the copy
  "(Azahar).cci" next to it holds only the decrypted game part, marked not
  encrypted, and loads (the Azahar core in RetroArch too). The user's US
  file is fully decrypted. The Azahar core: confirmed by the user
  (2026-11-28; it keeps its own save). Standalone Azahar: works (the user
  and the log, 2026-11-28).
- The game file is found without being played (the kit: recent games,
  RetroArch's playlists, the emulators' game folders; .3ds or .cci by
  product code). Nowhere: the mod says once "start the game..." and waits.

- Our own words (no clean text in the game): `data/words.tsv`, one line per
  language, name_EN / _FR / _GE / _IT / _SP, said with `words.local`. So far:
  coins (the user agreed; only said when they change); a game's result on the
  game list (Superb, OK, Perfect: the user agreed 2026-11-28; from the game's
  own longer lines). Not native-checked.

## Layout

- `mod/system.py`: console and version; the research tools take
  `--system mod/system.py`. `mod/versions/`: one file per game version.
- `docs/memory-map.md`: what we know about memory and the game file.
- `docs/resources.md`: the modding community's documents (Tickflow, scene
  numbers, sound names). Look there before researching something new.
- `tools/watch_scene.py`: logs what changes in the current scene while the user
  makes known presses; `tools/panes.py`: lists panes.
- `extracted/` (not in git): the game's files unpacked for research.

- `mod/game/scene.py` (the game's current scene), `layers.py` (what is drawn),
  `panes.py` (boxes and their words), `language.py` (also `game_text`: a
  game text by label in the language played), `messages.py` (every game
  text, from the game file), `results.py` (the score). No speech there.
- `mod/screens/`: `skip.py` (Start/Select ends a story talk, or the drum lesson: sets the talk
  box to its end, or stops at a line that acts; game/talk.py says which), `file_menu.py`, `pause.py`,
  `question.py` (every Yes/No question), `talk_choice.py` (answers at the end
  of a line), `challenge_list.py` (the Challenge Train: the chosen one only), `everything.py` (the general reader, last). `mod/words.py`: our words per language.
- `mod/cues/`: sounds in the rhythm games (the kit's tone), run in watch() so
  they never take a poll from the screens. `sick_beats.py`: a beep per
  virus laugh (a beat before the press), panned by direction (game/sick_beats.py; the user, 2026-11-28).
  `skill_star.py`: a rising beep when the Skill Star chance comes up, every
  game (game/skill_star.py; the user chose a tone, 2026-11-28). Confirmed
  by the user: on time. Not yet in the museum.
- `mod/keys.py`: the mod's keys. C: the coins, where the game shows them
  (sighted players see them all the time; the user's wish).
  N, M: step through and tap the screen's touch buttons (game/touch.py:
  the shared touch button, and each screen's list; the game list so far).
  The Café and its settings too (a page's buttons from its list, named by
  their words). A tap has no button sound of its own (no finger; memory
  map, "Touch buttons"): fine as is (the user, 2026-11-28). Not wanted (the user, 2026-11-28): the map icon, the museum's
  ending cards slideshow.
- `kit/`: this game's copy of RetroAccessKit (3DS parts only), made by
  the kit's `sync.py`; never edit it here. Research tools:
  `python -I kit\run.py TOOL --system mod/system.py`.

## Game file

Found by itself (`mod/paths.py`: the most recent game in RetroArch's
recent games whose product code is a version in `mod/versions/`); never
copied here. Decrypted; the name says "modified", so it may differ from
the original. Product code CTR-P-BPJP, program 000400000018A500.

## Where we stopped (2026-11-27, evening)

- Fixed, for the user to hear: Yes/No questions (`question.py`) and the game
  list after a game (waits until it is in hand, +200). See docs/to-test.md.
- Results: the score is said (game/results.py, a "picture" in the general
  reader). Next: NEW and medals on the game list;
  which talk choice is chosen, when one comes up. Café: later, maybe.
- Start the mod in the background only when the user says go. For a new
  screen, run `tools/watch_scene.py "recordings/<date> <what>" [KIND]` next
  to it (KIND: a screen to look at closely, each of its panes too). It waits
  quietly for RetroArch; start it once RetroArch answers (probe).
- Ghidra works (fixed 2026-11-28: the kit's tool dropped indented lines).
  Run it from the kit (3DS copies don't get it): `python -I run.py ghidra
  --scripts <this game>\ghidra_scripts run Megamix Look.java d:ADDR
  --program code.bin`. `Grep.java START END WORD...`: every function in a
  range whose decompiled C has all the words (the whole code: ~5 minutes).
- Talk skip built (2026-11-28; the user chose changing the game's state):
  Start or Select (the game makes them one button, 8; the user chose it)
  ends the talk the game's way, nothing said, every talk (the opening too), stops at
  lines whose commands act. Talk box confirmed live (recordings/2026-11-28
  talk box). To hear: docs/to-test.md.
- The drum lesson skips too (same keys): its script is sent to its last
  return (game/tickflow.py; memory map, "Tickflow"). Tested by hand once.
- Save backup of 2026-11-24 20:14 in `recordings/2026-11-24 save backup`.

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
- [ ] Talk choices: the answers are said; which is chosen not yet (record
  with KIND 4F3500 next time one shows: the next gate, the coin helper).
- [x] C says the coins; our words per language.
- [ ] General reader (`mod/screens/everything.py`, last in SCREENS): every text
  that appears or changes on screens without their own file. The user: mostly
  works; then fixed (see to-test). `scene.ready` keeps it quiet while a scene
  comes in (SCENE_READY in the version file). Keep box names out of it
  unless they are general: the user dislikes hacks.
- [x] The results' score: said (game/results.py); to-test.
- [x] Towers: the cleared game isn't said before the next (scene +FC;
  confirmed by the user 2026-11-28).
- [x] Endings: Start/Select skips Lush Tower's good-bye and credits (its
  script sent to its fade; confirmed by the user 2026-11-28). The song plays
  on until the next music fades it: fine (the user). The last ending works
  the same way, untested.
- [ ] Pictures without words on the game list: the result (Superb, Perfect,
  OK) is said (game/medals.py), also in the towers. NEW not wanted (the
  user, 2026-11-28: the game doesn't let you move on past a new game, so
  it says nothing a player needs). Still: question marks.
- [ ] Find scenes and screens in the code and the labelled texts, so the user
  needn't visit every screen; own files only where needed.
- [ ] "... ready" (said by the kit) is still English.
- [x] Sick Beats: a beep per virus laugh, from its direction (confirmed by
  the user 2026-11-28, every colour). Other rhythm games may want the same: find the dash or cue in
  the scene's Tickflow command handler (memory map, "Sick Beats").
- [ ] Idea (the user, 2026-11-28): spoken descriptions of what happens on
  screen in the rhythm games, some day (the kit's cutscene way: one line per
  scene, a file the user edits). First find where a game keeps its stage:
  Tickflow (docs/resources.md) is the likely way.

After every change: `python -I tools/replay_all.py`.
