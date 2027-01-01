@../VerticalBlank/RULES.md

# Heavenfall

Speech for Rhythm Heaven Megamix (Rhythm Paradise Megamix), 3DS, European and US versions. It reads the menus and all text; the rhythm games themselves are played by ear.

`docs/design.md` says what was decided, what is next and what is missing. Read it before starting work.

## Game facts

- Product codes CTR-P-BPJP (Europe, program 000400000018A500) and CTR-P-BPJE (US, 000400000018A400), decrypted. With both on the computer the running one counts (`src/running.py`). Found by itself (`src/paths.py`): any .3ds or .cci whose product code is in `src/versions`.
- The user plays it in RetroArch with the Citra core. The Azahar core, Azahar on its own and BizHawk work too.
- Azahar only loads a fully decrypted file: a copy with only the decrypted game part, marked not encrypted.
- Memory reads are live and cheap: no `BLOCKS`. The research tools take `--system src/system.py`.
- A save state takes 1.7 s to save and 2.3 s to load. Slot 0 is the user's own.

## Hard rules

- Both versions, always: an address goes in every file of `src/versions`. `python -I tests/versions.py` runs the unit tests for each.
- Every language, always. Text comes from the game in the language being played, and is recognized by its label, never by English words.
- Our own words need a line in every language, in `data/strings` (`en/mod.txt` and so on), said with `strings.local`. The kit has its own (settings, key help) in the same languages.
- A description of a picture has its own file in every language, `data/strings/en/pictures/map.txt`; one of a cutscene will go in `cutscenes`. How to write one: `docs/description-rules.md`.
- Bubbles in the rhythm games follow the text bubbles setting, also when the game says them out loud. A line that is never read, or only with a setting on, goes in `data/quiet_lines.txt`: by label, not as a box name in the code. Never a line in which a practice says what to press.
- Never skip a cutscene's talk box itself: it crashed the game. `skip.py` ends story talks, the drum lesson and the endings.
- Never skip the drum lesson when it is played again from the Café.

## Where code goes

- `src/versions`: one file per game version, with its addresses.
- `src/game`: facts, never speaks. The current scene is `scene.py`, what is drawn `layers.py`, boxes and their words `panes.py`, the game's texts `messages.py` and `language.py`, scripts `tickflow.py`, samples out of the game's sound files `samples.py`, finding an object by its kind `heap.py`, the dev server's reports `views.py`.
- `src/screens`: one file per screen. A menu follows its own cursor and builds on `menu.py`; `game_list.py` is the example. `other_text.py` is the general reader for what is no menu, and stays last in `SCREENS`; what it never says, or only with a setting on, is in `left_out.py`.
- `src/screens/parts.py`: the parts of a menu's line a player can turn off (rating, high score, description). A screen wraps such words in `part(...)` and never reads the switch itself.
- `src/cues`: sounds in the rhythm games, and Charging Chicken's timer. They run in `watch`, so they never take a poll from the screens.
- `src/keys.py`: C says the coins, F the Flow Balls, Control+Left and Right step through the touch buttons and Control+Enter taps them, Control+F1 says the keys, Control+M opens the settings. The player can change them in the settings.
- `src/repeats.py` and `repeat_hook.py`: keep the repeats of a held key from the screen reader while Charging Chicken's timer is spoken. Never at any other time.
- `src/update.py`: at the start of the exe, asks for a newer release and puts it in place. It counts on the tag, the zip's name and what is in the zip: change those together.
- `src/settings.py`: every setting, and the menu. The code that obeys one imports it.

## Docs

- `README.md`: for players.
- `changes.md`: what is new, for players. New lines go under "Next version"; how to write one is in the kit's `RULES.md`.
- `.claude/skills/release/SKILL.md`: how a release is made. Only the user starts it, with `/release 1.0.0`.
- `docs/design.md`: decisions, next, gaps.
- `docs/description-rules.md`: how to put a picture or cutscene into words. Read it first.
- `docs/to-test.md`: what the user still has to hear. Add to it with every change they can hear.
- `docs/memory-map.md`: what we know about memory and the game file.
- `docs/research.md`: views, save states, Ghidra.
- `docs/resources.md`: the modding community's documents.
