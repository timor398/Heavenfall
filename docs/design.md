# Design

What was decided for Megamix, what is next, and what is missing. "The user" is the player this mod is made with. What still has to be heard is in `to-test.md`.

## Decisions

- European version first, in all its languages from the first day. The US version maybe later: a new file in `mod/versions`, nothing else.
- Few or no sound cues: the rhythm games are played by ear.
- Citra core in RetroArch. Since 2026-11-28 also the Azahar core and Azahar on its own, for players who only have that. All three confirmed by the user. The Azahar core keeps its own save.
- The game file is found without being played first. If it is nowhere, the mod says once "start the game in RetroArch or Azahar" and waits.
- Our own words, because the game has no clean text for them: the coins, and a game's result (Superb, OK, Perfect; from the game's own longer lines). The user agreed. Not checked by native speakers.
- Lines the game says out loud are not read: `data/not_said.tsv`. So far Flipper-Flop's counts.
- The coins are on a key (C), because sighted players see them all the time. By themselves they are only said when they change.
- A tap on a touch button makes no button sound (no finger; memory map, "Touch buttons"). Fine as it is.
- Sick Beats: a beep per virus laugh, a beat before the press, from its direction. Confirmed for every colour.
- Skill Star: a short rising beep when the corner star starts to pulse, in every game. Since 2026-12-06 it follows the star's own pulse, because Frog Hop and Ringside have no countdown.
- Skipping an ending with Start or Select: the song plays on until the next music. Fine.
- The first time a tower is cleared, the cleared game isn't said before the next one.
- The general reader says every text that appears on a screen without a file of its own. Keep box names out of it unless they are general: the user dislikes hacks. `scene.ready` keeps it quiet while a scene comes in.

## Decided against

- The map icon, and the slideshow of ending cards in the museum (2026-11-28).
- Saying NEW on the game list: the game doesn't let you move past a new game, so it tells a player nothing (2026-11-28).
- Describing a remix's prologue (scene 4F1B90): only a picture, and the name was on the page before (2026-12-06).
- Speeding up the game (2026-12-15).

## Next: faster speech on three screens

The user, 2026-12-15: speech comes late on the game list, the towers and the Café. The slot menu is instant.

Why, from the code: these three go through the general reader. It waits until a text is shown and in view, then for 5 polls without a change, and for every text that came with it. That wait came from a Switch mod, and nobody checked that it fits here. The slot menu shows it isn't needed.

1. Record a few moves first (`dev record`, `dev press`; ask the user first). Does the game write the new name at once, or only after its slide?
2. Give each a screen file that speaks when the cursor changes, like the slot menu. The cursors are in the memory map: the game list's screen 4F4EF0 +70 and the place's +128, the tower's +F8, the Café's pages.
3. No waiting: read the cursor, then the words, then the cursor again. The same cursor means a good read, said at once. A changed one is read again at the next poll.
4. If the name only comes after the slide, take it from the game's text by the game's number.

Also slow: some polls take 100 to 130 ms in the log. Every direct read does a second read to check the memory (the kit's `process.py`, `_ok`), and `panes.tree` makes thousands of small reads.

## Then: an exe for players

The user said yes. PyInstaller is not installed: the user stopped before it, so ask again.

1. A small launcher exe that holds Python and runs `mod/main.py`. The console window stays, and Control+C stops it. It needs every part of Python's own library that the mod and the kit use, named by hand.
2. The zip has the exe next to `mod`, `data` and `README.md`, and the kit's `retroaccess` package with its DLLs. The zip in `dist` is older and still has a kit folder.
3. A version number, and a build script in `tools`.
4. README: players use the exe, Python only for developers. Mention antivirus warnings.
5. The user tests the exe once with the game.
6. Upload only when the user says so. The name RhythmHeavenMegamixAccess is fine; ask whether it is public or private.

Done for this (2026-11-28): git checked clean of ROM, saves, recordings, logs and personal paths; its history rewritten to timor398 and the GitHub noreply address (backup in `recordings/2026-11-28 git backup before email rewrite`); the replay works in a fresh clone; the README is written, for the user to read through.

To check in the README: that RetroArch needs Network Commands (not tested with them off), and Python 3.12 or newer (only 3.12 tested).

## Later

- Find more scenes in the code and the labelled texts, so the user needn't visit every screen.
- The drum cue of other rhythm games, as in Sick Beats: find it in the scene's Tickflow command handler (memory map, "Sick Beats").
- Some day (the user, 2026-11-28): spoken descriptions of what happens on screen in the rhythm games, one line per scene. First find where a game keeps its stage; Tickflow is the likely way (`resources.md`).

## Known gaps

- The StreetPass reward says "You got a reward!, 11, 5": its pictures (coins and turnips, our words agreed) have no names yet. Look with `dev view reward` while one shows. Memory map, "StreetPass reward".
- No Skill Star beep in the museum when it was last checked (2026-11-28).
- The Feed Goat's counts (turnip pictures), and question marks.
- "ready", said by the kit, is always English.
- Mii faces don't draw on the Citra core: a plain square.
