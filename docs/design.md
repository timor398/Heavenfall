# Design

What was decided for Megamix, what is next, and what is missing. "The user" is the player this mod is made with. What still has to be heard is in `to-test.md`.

## Decisions

- European version first, in all its languages from the first day. The US version before the release (the user, 2026-12-30): a new file in `src/versions`. Compared on 2026-12-30: the same code but for one number, the same text labels, English only; the places the mod uses are all found, most moved by 38 or F8 hex.
- Few or no sound cues: the rhythm games are played by ear.
- Citra core in RetroArch. Since 2026-11-28 also the Azahar core and Azahar on its own, for players who only have that. All three confirmed by the user. The Azahar core keeps its own save.
- BizHawk before the first release (the user, 2026-12-31). Its Encore core keeps the memory as Citra does, so the mod found the US version at once in 2.11.2. Not played with yet.
- The game file is found without being played first. If it is nowhere, the mod says once "start the game in RetroArch, Azahar or BizHawk" and waits.
- Our own words, because the game has no clean text for them: the coins, and a game's result (Superb, OK, Perfect; from the game's own longer lines). The user agreed. Not checked by native speakers.
- Lines the game says out loud (Flipper-Flop's counts, Frog Hop's "Spin it, boys") follow the text bubbles setting (the user, 2026-12-28; before, the counts were never read). Those in a practice are listed by label, because the rest of a practice is always read.
- `data/quiet_lines.txt` is the one list of lines that are not always read, each with when it is quiet: never read (only Challenge Land's Download Play button), or with a setting off. One file and not one per setting (the user, 2026-12-29).
- Button hints are one setting, for every line in which the game shows what a button does ("B Exit Café", "X: Play game"), and "Saving..." is another (the user, 2026-12-30). Both on by default. They cover only the exact lines marked hints and saving in `data/quiet_lines.txt`: what a practice says to press is always read, or the practice can't be played (the user). "Press A!" on the title screen is always read too. The key help says the hints on the screen first, whatever the setting.
- A settings menu, Control+M, the kit's own (2026-12-28, the user asked). It has the submenus speech and sounds (the user, 2026-12-30). The descriptions of what happens on screen get their setting in speech once they exist.
- Text bubbles in games is on by default, so nobody misses text without knowing it. Off, it leaves out everything a rhythm game writes while it is played for real: bubbles, song words, the song's name and artist. Practices are always read (but for the lines the game says out loud), and so are "Go for Perfect!", the pause menu and the results. It is practice as long as the game offers Skip in the pause menu (memory map, "Practice or real game").
- On the Challenge Train the next game's page is read once the game has written it, not while the train moves on (2026-12-28).
- The shop says what its numbers are (the user agreed, 2026-12-28): "shelf 1 of 6", "Bouncy Road, 5 Flow Balls", the description, "you have 3 Flow Balls". Our own words, because the game shows a picture or a bare number. The question before buying stays as the game writes it ("for 5 ?"). The Café the same way: "Shop, you have 3 Flow Balls, 522 coins", and at the goat the turnips, silver turnips and gold turnips.
- Positions in every menu, on by default, with one setting for all of them (the user, 2026-12-28): "Fillbots, Superb, 2 of 4", then the description. The shop's shelf number follows the same setting. The place comes right after the name (in the shop after the price), before a long description, so a quick move still says it. Both numbers come from the game (`src/game/cursor.py`); where they aren't known, nothing is said. On the game list it is the place in the row, in a tower the floor from the bottom. On the wheel of challenges only the open ones count. In the file menu "2 of 4" takes the place of the slot's number.
- The coins are on a key (C), because sighted players see them all the time. By themselves they are only said when they change, once the game has counted them all (the user, 2026-12-30).
- The Flow Balls are on F, and on the left trigger with Down (the user, 2027-01-01). Said everywhere, from the save data, because only the Café and the shop show them. F is also RetroArch's full screen key: the user knows and changes that themselves.
- Charging Chicken's timer is speech, sounds or off; speech at first. Speech says each number, cutting off the last. Sounds are the game's own: the recordings of the versus game's count for 3, 2, 1, at their own pitch (the versus game plays two of them higher), and the low "hai" of the practices at 0, silent above 3. The last one is always in rhythm, also when the button is let go a little early (the user, 2027-01-01). They come out of the player's game file, never with the mod. What a practice counts ("4 more times!", "Clear") has a setting too, on by default (the user, 2027-01-01).
- While Charging Chicken's timer is spoken, and at no other time, the repeats of a held key don't reach the screen reader (`src/repeats.py`), because NVDA stops talking at each one. Not in the kit (the user, 2027-01-01).
- In a land reached for the first time only the land is said, not its first game, until the talk there is over (the user, 2027-01-01).
- Every page of touch buttons keeps its own chosen button, and Control+Enter taps it at once when the player comes back there, without saying it first (the user, 2026-12-29). Where no button was said yet, it does nothing: it only ever taps (the user, 2026-12-29).
- The map says only the place where the player is, and what that looks like (the user, 2027-01-01). The whole picture, from the bottom up, was too much at once. The towers on the game list have no description yet.
- A tap on a touch button plays the sound the button makes when a finger lets go of it (the user, 2026-12-29). The game plays it itself: the mod puts it in the game's list of waiting sounds (memory map, "Touch buttons"). Not the soft sound of the finger going down: a key has no such moment.
- Sick Beats: the game's own laugh comes from the virus's direction, a beat before the press; up is 7 half steps higher, down 7 lower (the user, 2026-12-29: better than the beep the mod played before). Its score is changed before it starts: turning the sound while it plays was heard as a jump from the middle. It no longer sways around the middle, so its side stays clear. In the endless game right and up can laugh at the same moment, and after a miss other pairs too, so the score holds four turns and each laugh takes the next one by itself (the user heard two from the same side, 2026-12-29).
- Skill Star: a short rising beep when the corner star starts to pulse, in every game. A beep and not speech, so it never covers the beat. It follows the star's own pulse, because Frog Hop and Ringside have no countdown. At the script's star command it came far too early. It has a switch, and a volume that is only in the menu while it is on, as Stormwatcher's footsteps do (the user, 2026-12-30). The volume starts at 50 percent like every volume of the mods. Both play the beep when changed. Sick Beats stays on or off: those are the game's own laughs. No master volume, with one sound of our own.
- Skipping an ending with Start or Select, the picture after the story's last talk, or the game records after it (how often each game was played): the song fades out and stops.
- The first time a tower is cleared, the cleared game isn't said before the next one.
- A skip goes straight to a question or news in the talk, without an A in between (the user, 2026-12-31).
- Start and Select both skip, because the game has them as one button. Every story talk, the opening too, because on a second playthrough the story is filler. Not the drum lesson from the Café: whoever plays it again wants to hear it.
- Never said: "You", the marker over the player's character in group games, and "Fin." after Blue Birds. Both only help the eye.
- A screen that can't be read for a moment, while the game builds it, is only noted in the log. After a second it counts as a mistake and is spoken.
- The general reader says every text that appears on a screen without a file of its own. Keep box names out of it unless they are general: the user dislikes hacks. `scene.ready` keeps it quiet while a scene comes in.
- What cuts off speech (2026-12-28): a move in a menu, the next line of a talk, a Yes/No question (it answers A: waiting would mean hearing the whole description first), and the bubbles in the rhythm games, which come too late when they wait. What waits: everything in the results of a game (scene 4A) and the first text after them, the answers of a talk choice, and the sign of a chosen challenge.
- The mod reads the game 60 times a second, the game's own pace (the kit's default; the user, 2026-12-28). It was 20, from the days when every read went over the network. Measured: 4 to 9 ms a poll, 12 at most, and the game keeps its 60 frames.
- No timers (the user, 2026-12-28): what the mod waits for is something the game does. The only wait left before speaking is one more frame: a value must be the same on two polls, so that one caught halfway through a change isn't said. A blinking text is told from one that is gone by the screen's animations (`game/animations.py`), a chance at the Skill Star by its animation "star_ready", and a menu's other texts wait for its name by the game's own step for coming in. Three counts are left, none before speech: how long a screen may be unreadable before it counts as a mistake, how often a screen's boxes are looked up again, and how often the language is looked for when it wasn't found.
- Texts are written whole; only the talk printer shows one bit by bit, and talk has its own file. Not checked live: the endings' credits, and the badges, mascots and memories at 60 polls.
- In the Café a counter says its numbers with its name. Stay there, and only a number that changed is said, once it is counted up: picking turnips says "No Turnips", then "27 turnips".
- Every menu has its own file that follows its cursor, so that a move is said at once and not after the slide (the user, 2026-12-28). The general reader is not split, and stays for what is no menu.
- The Challenge Train between two games (`challenge_train.py`, not the wheel of challenges) is the one exception: its file is a general reader, because only what shows tells which texts of the page count. The game writes the page at the press, so it is as fast.
- The signs "Sold Out" over the shop's shelf are not said: each thing says it itself.
- A menu reads its cursor again just before it speaks: a move can be read halfway, with the shelf changed and the place not yet (heard in the shop, a wrong name for a moment).
- The pause menu is said from the moment the game opens it, not once it has slid into view (2026-12-30). A skip looks for its script in the game's own list of running scripts: searching the heap at each press of Start held all speech up for 0.1 s.
- Someone talking has a file too, `screens/talk_line.py` (the user, 2026-12-28). It follows the game's own printer and says a line at its first letter, not once it stopped changing. Only talk is said meanwhile; a menu says its place again afterwards. The practice in the rhythm games stays with the general reader: the game's script writes those lines itself.
- Such a menu is built on `screens/menu.py`. It says the chosen place itself, with words looked up by number in the game's tables. All else on its screen (notices, the touch buttons) is said by a general reader of its own, after the menu's words, so that nothing goes silent. Measured in the game: the name comes 0.1 s after the press, also to another land.
- "Skill Star" is said after the result of a game whose star is won: a picture, but the game has its own word for it (the user, 2026-12-28).
- "Clear" is said after the name of a challenge that is cleared (the user, 2026-12-29). On the wheel it is a picture without a word, so it is the game's word from the end of the drum lesson: the one on the train's own result page means "goal" in French, Italian and Spanish.
- What a place is part of comes first, before its name, and only when it changed: the land on the game list, the land, gate, tower or shelf in the museum, the shelf in the shop, the world on the wheel of challenges (the user, 2026-12-29). `screens/menu.py` does this for every menu: a menu only gives its `row` and `row_words`, and never puts them in its own line.
- The page of a game in the museum is a row in `screens/museum.py` too, by the page's own cursor (2026-12-30): the general reader said the name twice, and nothing on a move from one "???" to the next.

- "locked" is said for the game's "???" in the Café, the museum, the shop, the badges, the mascots and the memories (the user, 2026-12-30). On the game list it comes after the name of a tower that can't be entered yet, where A only gives the refusal sound; a game in a closed land can't be reached at all. On a game's page in the museum it says what is locked, in the game's own words: "Rhythm Item, locked" (its name in the shop), "Play Music, locked". The game has no word for it: it writes "???" everywhere, each with a label of its own but the same words. So `or_locked` in `src/strings.py` does it for every menu.
- Feeding the goat (`screens/goat.py`, the user, 2026-12-30): what is launched and how much is left at each launch and change, then the gauge in percent, and the level when it is new. A coin also says which turnip it gives. Nothing during Turnip Fever, when nothing is used up.

- A gate is said in the order of its page (the user, 2026-12-30): the trial, its place, the game, the description, then how hard it is and what it costs.
- What a player can turn off in a menu's line is a part (`screens/parts.py`, the user, 2026-12-30), after Darkvision and Stormwatcher: a screen says what a part is, one function decides if it is spoken. The order is fixed, as in those mods. No settings per screen: with so few, that only makes the settings longer.

- Control+Left and Right step through the touch buttons, Control+Enter taps, so Control can stay held (the user, 2026-12-30). The kit keeps those keys from the emulator while Control is held.
- What the mod says before it knows the game's language ("ready", "is already running", "start the game") is in the language of Windows, English if the game doesn't have it (2026-12-30): the game's own is only known once a menu has been read.
- Our own words are strings, a folder per language, and the kit has its part in the same languages (the user, 2026-12-30), after Stormwatcher, Darkvision and Non-Visual Calculus. Dragon Warrior and WarioWare stay in English only.
- Keys that RetroArch uses by default get Control, so F1 became Control+F1 (2026-12-30).
- All settings are in `src/settings.py`, and the player can change the mod's keys (the user, 2026-12-30): the kit's `strings-and-keys.md`.

- The StreetPass list's pictures (the user, 2026-12-31): "new", our own word, and the game's own "Reward" for the chest.

## Decided against

- The slideshow of ending cards in the museum (2026-11-28).
- Saying NEW on the game list: the game doesn't let you move past a new game, so it tells a player nothing (2026-11-28).
- Describing a remix's prologue (scene 4F1B90): only a picture, and the name was on the page before (2026-12-06).
- Speeding up the game (2026-12-15).

## Releases

- `/release 1.0.0` does all of it (the user, 2026-12-31), as in Stormwatcher: `.claude/skills/release/SKILL.md`. Upload only when the user says so.
- The first version is 1.0.0, and Heavenfall and Vertical Blank are both public (the user, 2026-12-31). The user completed the whole game with the mod.
- `VERSION` in `src/main.py` is the version number. It is in the first line of the log, for reports.
- Players get an exe, not Python (the user, 2026-12-31), and no code files (the user, 2027-01-01). It is made with PyInstaller, by the kit's `pack/pack.py`: fine as long as Windows Defender doesn't complain (the user). If it ever does: Python's own portable version, signed by the Python Software Foundation, with a small .cmd file to start it, loaded the whole mod in a try.
- The console window stays, and Control+C stops the mod.
- It is called Heavenfall (the user, 2027-01-01): "Access" sounds like a mod for motor disabilities, and the name should be more mysterious. A few small games on itch.io have that name too, no mod for screen readers was found.
- Updates (the user, 2026-12-31): `src/update.py` asks at the start, in the console window, and the player answers Y or N. The mod waits for the answer, so nobody misses it. It is Arcana's idea, but Arcana runs in the game and has no window, so it has a page in its settings and installs at the next start. "Check for updates" in the settings turns it off.
- The updater is this game's own, never the kit's (the user, 2026-12-31): each mod has its own address, files and releases. The next game copies it.
- GitHub gets 3 seconds to answer. That is for the network only, never for speech.
- The zip has no folder in it (the user, 2027-01-01): unpacking made Heavenfall inside Heavenfall. 1.0.0 still expects that folder, so its players update by hand once; it had 3 downloads then.
- Known gap: when the computer stops in the moment the files are moved, the mod has to be unpacked again.
- Decided against: a file for the Loadstone mod manager, as Stormwatcher has. This mod is a program of its own that can be unpacked anywhere.
- To check: Python 3.12 or newer, for developers (only 3.12 tested).

## Later

- Find more scenes in the code and the labelled texts, so the user needn't visit every screen.
- The drum cue of other rhythm games, as in Sick Beats: find it in the scene's Tickflow command handler (memory map, "Sick Beats").
- Some day (the user, 2026-11-28): spoken descriptions of what happens on screen in the rhythm games, one line per scene. First find where a game keeps its stage; Tickflow is the likely way (`resources.md`).

### Audio descriptions

Audio descriptions come after the release (the user, 2026-12-30), and how is still open. Claude's proposal: the kit's `docs/cutscenes.md` for the timing, Megamix's `docs/description-rules.md` for the words, Arcana's `src/ad.cpp` for short lines between the talk and a setting. Where they go (the user agreed, 2026-12-30): each cutscene its own file in every language's strings folder (`data/strings/en/cutscenes/<name>.txt`), a name and the sentence on each line, as Non-Visual Calculus does. The strings loader and the check of the languages already take such files. When each line is said stays apart, once for all languages, so a translator can't break it; the kit's cutscene files have both on one line, so its reader must learn this. The first line of a file can tell a translator which style to use. Start with one cutscene. The user (2026-12-30): read by the screen reader only, no recorded voice; they need not be short, except maybe while playing a rhythm game, which is to be tested. To find out: can a scene that runs by itself wait until a longer description is done.

### The Japanese and Korean versions

Last of all, after everything else, or earlier if someone asks for it (the user, 2026-12-31): the Japanese and Korean versions. What is known:

- We need both game files first. The mod found none on this computer (2026-12-31), and which product codes they have is to be checked.
- The letters are no problem: the 3DS stores text as UTF-16, which holds Japanese and Korean, and the mod already reads that. No Shift-JIS.
- To find out: whether Japanese text has the small reading aids above kanji (furigana), so nothing is said twice.
- Each gets a file in `src/versions`, found by comparing the programs, as for the US version. The Japanese one came first, so it may differ more.
- Our own words get a folder each, `ja` and `ko`, in the game and in the kit. The other mods do the same: Arcana, Non-Visual Calculus and Stormwatcher keep one plain UTF-8 text per language, with one form for every number, and let the language use its own punctuation. A native speaker has to check them.
- The player needs a Japanese or Korean voice in their screen reader.

## Known gaps

- StreetPass: real people met that way were never seen, only the game's own. Turnips as a reward weren't seen live.
- In the emulator's fast forward some Sick Beats laughs come from the wrong side (3 of 9 in one round, 2026-12-29; none of 46 at normal speed): the game goes through several frames between two polls. Not checked again since the score holds four turns.
- Question marks (pictures).
- Only checked by tests, not seen live: the wheel of challenges on the menu base (2026-12-29), a "???" in the shop, and the position at a stop of the Challenge Train with several games.
- No positions yet: the menus for playing with friends, the Café's settings pages (the touch buttons do have them).
- Mii faces don't draw on the Citra core: a plain square.
