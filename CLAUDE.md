@../RetroAccessKit/RULES.md

# Rhythm Heaven Megamix Access

Speech for Rhythm Heaven Megamix / Rhythm Paradise Megamix (3DS): menus and
text (the rhythm games are played by ear; few or no cues expected). The name
may change: it is only in `data/words.tsv`, this file and the folder name.
General rules: the kit's `RULES.md`, loaded by the first line.

## Decisions (the user, 2026-11-24)

- European version first; all its languages from day one, no exceptions: text
  is read from the game in the language being played. Our own words need a
  version per language. The US version maybe, just in case: a new file in
  `mod/versions/`, nothing else.
- Citra core in RetroArch. Mii faces don't draw on the Citra core (a plain square).
  Also the Azahar core and Azahar on its own (2026-11-28, for players who
  only have Azahar; read straight from azahar.exe, New 3DS memory layout
  found by the kit). Azahar refuses a game file whose other parts are
  still encrypted (the headers say so), even if the game part is
  decrypted; a copy holding only the decrypted game part, marked not
  encrypted, loads (the Azahar core in RetroArch too). The Azahar core:
  confirmed by the user (2026-11-28; it keeps its own save). Standalone
  Azahar: works (the user and the log, 2026-11-28).
- The game file is found without being played (the kit: recent games,
  RetroArch's playlists, the emulators' game folders; .3ds or .cci by
  product code). Nowhere: the mod says once "start the game..." and waits.

- Our own words (no clean text in the game): `data/words.tsv`, one line per
  language, name_EN / _FR / _GE / _IT / _SP, said with `words.local`. So far:
  coins (the user agreed; only said when they change); a game's result on the
  game list (Superb, OK, Perfect: the user agreed 2026-11-28; from the game's
  own longer lines). Not native-checked.
- Game lines never read (the game says them out loud): `data/not_said.tsv`,
  by the game's label, so every language works; the general reader skips
  a text box holding exactly those words. Flipper-Flop's counts so far (the
  user, 2026-12-06). Add a line there rather than a box name in the code.

## Layout

- `mod/system.py`: console and version; the research tools take
  `--system mod/system.py`. `mod/versions/`: one file per game version.
- `docs/memory-map.md`: what we know about memory and the game file.
- `docs/resources.md`: the modding community's documents (Tickflow, scene
  numbers, sound names). Look there before researching something new.
- Research is done through the dev server, the kit's method (kit README,
  "The method"; worked out here 2026-12-06): the mod runs with it all the
  time; when the user reports something, `dev savestate` at once (slots
  90 to 99; the user's own is slot 0), then `dev view`, `dev py`, `dev
  press`, `dev record NAME --folder "<date> <what>"`; load the state as
  often as needed, muted, and give the user their game back after. Save
  states, pause and frame steps work on the Citra core (save 1.7 s, load
  2.3 s). Save states made today: 94 the start of Frog Hop, 91 the Perfect Campaign notice, 92 a
  talk choice in Challenge Land, 93 Rhythm Tweezers' practice talk, 95 the
  start of Barbershop Remix (before the tower's flow was fixed), 96 and
  97 Hairold's tower talk. The views (in mod/game, named in main.py's VIEWS; they replaced the tools
  watch_scene, watch_star, scripts_running, reward_icons and panes on
  2026-12-05):
  - `scene` (game/scene.py): the current scene object, the talk box, every
    screen drawn, the texts; `close=4F3BC8` for more of a screen and its
    panes. Record it for a new screen (one line of changes per poll).
  - `texts` (game/layers.py): every text showing.
  - `star` (game/skill_star.py): the Skill Star panes and manager; record
    with `--whole`.
  - `scripts` (game/tickflow.py): the script runners; `scripts=406020`
    also finds who holds a script (reads the heap: record `--whole --every
    10`).
  - `reward` (game/reward.py) and `panes` (game/panes.py): read the whole
    heap (about 75 to 160 ms, the mod waits that long): only when asked,
    not during a rhythm game.
- `extracted/` (not in git): the game's files unpacked for research.

- `mod/game/scene.py` (the game's current scene), `layers.py` (what is drawn),
  `panes.py` (boxes and their words), `language.py` (also `game_text`: a
  game text by label in the language played), `messages.py` (every game
  text, from the game file), `results.py` (the score, the rating after a
  game), `medals.py` (a game's result on the game list and in a tower, from
  the save data), `talk.py` (the talk box), `tickflow.py` (scripts: the drum
  lesson's and the endings' ends), `touch.py` (touch buttons),
  `sick_beats.py`, `skill_star.py` (the star manager). No speech there.
- `mod/screens/`: `skip.py` (Start/Select ends a story talk, the drum lesson
  (not a replay from the Café) or an ending with credits; never a cutscene's
  talk box itself: that crashed the game), `file_menu.py`, `pause.py`,
  `question.py` (every Yes/No question), `talk_choice.py` (answers at the end
  of a line), `challenge_list.py` (the Challenge Train: the chosen one only), `everything.py` (the general reader, last). `mod/words.py`: our words per language.
- `mod/cues/`: sounds in the rhythm games (the kit's tone), run in watch() so
  they never take a poll from the screens. `sick_beats.py`: a beep per
  virus laugh (a beat before the press), panned by direction (game/sick_beats.py; the user, 2026-11-28).
  `skill_star.py`: a rising beep when the Skill Star chance comes up, every
  game (game/skill_star.py; the user chose a tone, 2026-11-28). Confirmed
  by the user: on time. Since 2026-12-06 it follows the corner star's
  pulse, not the star manager's countdown (Frog Hop and Ringside have
  none); to-test. Museum: not checked.
- `mod/keys.py`: the mod's keys. C: the coins, where the game shows them
  (sighted players see them all the time; the user's wish).
  N, M: step through and tap the screen's touch buttons (game/touch.py:
  the shared touch button, and each screen's list; the game list so far).
  The Café and its settings too (a page's buttons from its list, named by
  their words). A tap has no button sound of its own (no finger; memory
  map, "Touch buttons"): fine as is (the user, 2026-11-28). Not wanted (the user, 2026-11-28): the map icon, the museum's
  ending cards slideshow.
- The kit is the installed `retroaccess` package (RetroAccessKit, next to
  this folder). `kit_version.txt`: the kit commit last tested with.
  Research tools: `python -I -m retroaccess TOOL --system mod/system.py`.

## Game file

Found by itself (`mod/paths.py` and the kit's `settings.game_file`: the
file found last time, else the recent games of RetroArch and Azahar,
RetroArch's playlists, the emulators' game folders; any .3ds or .cci whose
product code is a version in `mod/versions/`); never copied here. Not
found: the mod says once "start the game in RetroArch or Azahar" and waits.
Decrypted. Product code CTR-P-BPJP, program 000400000018A500. For Azahar:
a fully decrypted file (Decisions, above).

## Where we stopped (2026-11-28, late night)

- Done today and confirmed by the user: towers (rating, high score, no
  stale game), the endings' skip, the Skill Star beep, the Challenge Train
  list and its start, Azahar (core and on its own). For the user to hear:
  docs/to-test.md (ratings on the game list and results, Super Hard!).
- Done before the release (2026-11-28, late): git checked clean (no ROM,
  save, recording, log or personal path, ever); history rewritten to
  timor398 and the GitHub noreply address (git's global name and email now
  too; backup bundle in `recordings/2026-11-28 git backup before email
  rewrite`); .gitignore covers release builds; replay copes with a fresh
  clone (kit aca912b, tested in a clone); README.md for players written,
  for the user to read through. gh (GitHub CLI) installed, portable, in
  the user's AppData Local Programs "GitHub CLI", logged in as timor398.
  The kit and WarioAccess histories still have the old Gmail address: fix
  the same way before pushing them.
- Next: the exe for players (the user said yes). Plan: PyInstaller (not
  installed yet: the user stopped before it, ask again) builds a small
  launcher exe holding Python; the release zip has it next to mod/, data/
  and README.md in their usual layout, and the kit's `retroaccess` package
  with its DLLs, taken from the installed kit (since 2026-12-28 there is no
  kit/ folder here; the zip in dist/ is older and still has one). The
  launcher runs mod/main.py; hidden imports: every stdlib module mod/ and
  the kit import. Console window kept (Control+C
  stops). A version number; a build script in tools/. Then change the
  README: players use the exe, Python only for developers; mention
  antivirus warnings. The user tests the exe once with the game. Then push
  (repo name RhythmHeavenMegamixAccess, fine; ask public or private) and a
  Release with the zip, only when the user says so.
- README claims to check: Network Commands needed for RetroArch (not tested
  with them off); Python 3.12 or newer (only 3.12 tested).
- Open: the StreetPass reward's icons (coins and turnips, our words agreed:
  `dev view reward` while a reward shows); the Skill Star in the
  museum (no beep there); the Feed Goat counts (turnip pictures).
- Start the mod in the background only when the user says go (2026-12-05:
  "just restart yourself" when a kit change needs a restart). For a new
  screen, `dev record scene --folder "<date> <what>"` (close=KIND for a
  screen looked at closely), then `dev press` the known sequence.
- Ghidra works: `python -I -m retroaccess ghidra --scripts <this game>\ghidra_scripts run Megamix Look.java
  d:ADDR --program code.bin` (r:ADDR: references). `Grep.java START END
  WORD...`: every function in a range whose decompiled C has all the words
  (the whole code: ~5 minutes). capstone (Python) for raw instructions.
- Scripts (Tickflow): `extracted/tickompiler` (lesson, ending, games
  decompiled); memory map, "Tickflow".
- Save backups: `recordings/2026-11-24 save backup`, `recordings/2026-11-28
  save backup before talk skip`.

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
- [ ] Talk choices: the answers are said, then the chosen one as the
  player moves (2026-12-06, seen live); to-test.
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
- [x] Pictures without words: a game's result (Superb, Perfect, OK) on the
  game list and in the towers (game/medals.py; towers confirmed by the
  user), the rating after a game (results.py); to-test. NEW not wanted (the
  user, 2026-11-28: the game doesn't let you move on past a new game, so
  it says nothing a player needs). Still: question marks. A remix's
  prologue (scene 4F1B90) is a picture only ("REMIX" and the remix's
  things, no name; screenshots in recordings/2026-12-06 remix prologue):
  left silent (the user, 2026-12-06: the name was on the page before).
- [ ] Find scenes and screens in the code and the labelled texts, so the user
  needn't visit every screen; own files only where needed.
- [ ] NEXT (the user, 2026-12-15): speech comes late on the game list, the
  towers and the Café; the slot menu is instant. Why, from the code: they go
  through the general reader, which waits for a text to be shown and in view
  (slides), then 5 polls unchanged, and for every text that came with it.
  Plan: a screen file each that speaks on the cursor's change, like the slot
  menu and WarioAccess (cursors in the memory map: game list screen 4F4EF0
  +70 and the place's +128, tower +F8, Café pages). First record a few moves
  (dev record, dev press; ask the user first) to see whether the game writes
  the new name at once or only after its slide. If only after: the name from
  the game's text by the game's number. No speeding up the game (the user,
  2026-12-15). The wait for settled text came from a Switch mod without
  checking that it fits here; the slot menu shows it isn't needed. No settle
  wait in the new screens: read the cursor, then the words, then the cursor
  again; the same cursor = a consistent read, said on that first poll (a
  changed one: read again next poll). Also: polls of 100 to 130 ms in the log; every
  ProcessReader.read does a second read to check the memory (kit
  process.py `_ok`), and `panes.tree` makes thousands of small reads.
- [ ] "... ready" (said by the kit) is still English.
- [x] Sick Beats: a beep per virus laugh, from its direction (confirmed by
  the user 2026-11-28, every colour). Other rhythm games may want the same: find the dash or cue in
  the scene's Tickflow command handler (memory map, "Sick Beats").
- [x] Skill Star: a beep when it comes up, every game (confirmed by the user
  2026-11-28). Not in the museum yet.
- [x] Challenge Train: the chosen challenge and its description, Super
  Hard!, quiet after the question (the user: it even reads the goals).
- [x] Azahar: the core in RetroArch and Azahar on its own (2026-11-28).
- [ ] StreetPass reward: "You got a reward!, 11, 5": the pictures (coins,
  turnips) still to name; memory map, "StreetPass reward".
- [ ] Idea (the user, 2026-11-28): spoken descriptions of what happens on
  screen in the rhythm games, some day (the kit's cutscene way: one line per
  scene, a file the user edits). First find where a game keeps its stage:
  Tickflow (docs/resources.md) is the likely way.

After every change: `python -I tools/replay_all.py`.
