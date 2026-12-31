# Rhythm Heaven Megamix Access

Speech for Rhythm Heaven Megamix (Rhythm Paradise Megamix in Europe) on the
3DS, for blind and visually impaired players. It runs next to the emulator and
reads the game's menus and text aloud through your screen reader (NVDA, JAWS)
or the Windows voice.

The rhythm games themselves are played by ear, as the game intends. The mod
reads what a sighted player sees and the sound doesn't tell: menus, story talk,
questions, scores and results. All text comes from the game itself, in the
language you play in.

This is a test version. What is still missing is under "Not done yet". Reports
are very welcome.

## What you need

- Windows (64-bit).
- The European version of the game (Rhythm Paradise Megamix, product code
  CTR-P-BPJP) or the American one (Rhythm Heaven Megamix, CTR-P-BPJE), as a
  decrypted .3ds or .cci file. You need to dump this from your own cartridge or
  console. The mod doesn't include the game and can't help you get it. The
  Japanese and Korean versions are not supported yet.
- One of these emulators:
  - RetroArch with the Citra core or the Azahar core.
  - Azahar on its own.
- Python 3 (3.12 or newer), 64-bit, from python.org.
- Vertical Blank, the part all these mods share (see "Getting the mod"). No
  other packages are needed.

### For RetroArch

Use the Citra or the Azahar core. No settings are needed.

### For Azahar

Azahar refuses a game file that is only partly decrypted (the game part is
decrypted, but the file's other parts are still marked as encrypted). If it
won't load your file, make a fully decrypted copy of it. RetroArch's Citra core
loads either kind.

## Getting the mod

On this page, open Code, then Download ZIP, and unpack it anywhere. Or, with
git:

    git clone https://github.com/timor398/RhythmHeavenMegamixAccess

Then install Vertical Blank. This gets it from GitHub. Run it again when you
update the mod:

    python -I -m pip install --force-reinstall https://github.com/timor398/VerticalBlank/archive/main.zip

## Starting it

1. Start the game in RetroArch or Azahar.
2. Open a command prompt in the mod's folder and type:

       python -I mod\main.py

3. You hear "Rhythm Heaven Megamix Access ready". Switch back to the emulator
   and play.

To stop the mod, go back to the command prompt and press Control+C, or close
it.

The mod finds the game file by itself: the game you played last in RetroArch or
Azahar, RetroArch's playlists, or the folders the emulators look for games in.
If it can't find it, it says once "start the game in RetroArch or Azahar, then
I will find it", and waits.

If the mod runs already, a second start only says "is already running".

You can start the mod before or after the game. It finds the game again if you
restart it or the emulator.

If you have both the European and the American version, the mod takes the one
that is running. To change to the other, stop the mod and start it again.

Until it knows the game's language, the mod speaks the language of Windows
(English, if the game doesn't have that one).

## Keys

### Keyboard

The mod's keys work only while the emulator's window is in front, and only as
written here: not with an extra Shift, Control, Alt or the NVDA key. The
emulator gets the key press too, so these keys should not be set to anything in
your emulator. If one is, the mod says so once at the start. You can give the
mod other keys in its settings, also with Control, Shift or both. Those are
safe: the mod keeps them from RetroArch and Azahar. But if Shift itself is a
button in your emulator, the game still gets that. RetroArch has Select on the
right Shift at first, so use the left one.

- Control+F1: says which buttons the game shows on this screen, then the mod's
  keys that work now.
- Control+M: opens and closes the mod's settings.
- C: says your coins, on screens where the game shows them.
- Control+Right arrow and Control+Left arrow: step through the touch-screen
  buttons, on the game list, in the Café and in its settings, and say each
  one's name. The game doesn't get the arrows then.
- Control+Enter: taps the touch button that was said last on that screen, also
  when you come back to it later. The game doesn't get this Enter either.

### Controller

On a controller, hold the left trigger and press a button. The game gets
nothing from the controller while you hold it. This works in RetroArch and
Azahar. If it can't work in your emulator, the mod says so.

- Left trigger and Start: says which buttons the game shows on this screen,
  then the mod's buttons that work now.
- Left trigger and Select: opens and closes the mod's settings. There you need
  no trigger: the directional pad moves and changes, A chooses, B goes back.
- Left trigger and Up: says your coins.
- Left trigger and Right or Left: step through the touch-screen buttons.
- Left trigger and A: taps the touch button that was said last.

You can give the mod other buttons in its settings, with the left trigger, the
right trigger or both. The game doesn't get a trigger that the mod uses.

A is the right one of the four buttons and B the bottom one, as on a 3DS and as
emulators have it at first. On a PlayStation controller A is Circle and B is
Cross. To have them the other way round, turn on "swap face buttons" in the
mod's settings, under "controller". Then A and B change places, and X and Y,
both in the game and in the mod. The game has its own back when the mod stops.

### Skipping

Start or Select, the game's own buttons, skip these with the mod running:

- A story talk. If it has a question in it, or news such as the Café opening,
  you go straight to that. Press again to skip the rest.
- The drum lesson at the start of the story. Not when you play it again from
  the Café.
- An ending with its credits.
- The picture after the last talk of the story. The narrator who speaks after
  it takes a press of its own.
- The Game Records after that, which list how often you played each game.

The game carries on and saves as usual.

### Before a rhythm game

When a rhythm game shows its name before it starts, X plays it at once and A
starts with the practice. In a game without a practice both play it.

## What it reads

- The file menu and the save slots.
- Story talk, with the speaker's name, and questions with their answers.
- Every Yes/No question, and the pause menu.
- The game list: the game's name, your result (Superb, Perfect or OK), "Skill
  Star" if you have it, its description and your high score. The towers the
  same way.
- The map: where you are, and what the picture looks like.
- The touch-screen buttons, which you can press with the keyboard (see "Keys").
- After a game: your score ("High Score" when it is a new record) and your
  rating.
- Challenge Land and the Challenge Train: the chosen challenge, "Clear" once
  you have cleared it, and its goal.
- The Café: each counter, and the coins, Flow Balls or turnips you have for it.
- The shop: what each thing is and costs, the shelf you are at, and the coins
  or Flow Balls you have.
- The museum: each game with your result and Skill Star, and on its page your
  score and what you can open.
- The badges, the mascots and the memories.
- Feeding the goat: what you launch and how much is left, how full the goat's
  gauge is, and its level. Pull the Circle Pad down about two thirds and let go
  to launch; Left and Right change what you launch.
- The StreetPass Terrace in the Café: who you can have a duel with, their Flow
  and favorite game, and what you win. The game has people of its own there, so
  you don't need to meet anyone.
- What you don't have yet is said as "locked", where the game shows "???".
- Other screens: any text that appears or changes is read.

Sounds the mod adds in the rhythm games:

- Sick Beats: each virus laughs from where it comes from, just before you
  press: left, right, higher for up, lower for down. Not reliable in the
  emulator's fast forward.
- The Skill Star: a short rising beep when the Skill Star chance comes up, in
  every game.

In the settings you can turn off much of this, set how loud the beep is, and
change the mod's keys.

## Settings

Control+M opens the settings. While they are open, the emulator gets no keys
and nothing from the controller. The game itself is not paused.

- Up and Down: another setting.
- Left and Right: change it. Enter turns it on or off, or opens a submenu.
- Escape: back from a submenu, or close the settings.
- Control+M: close the settings from anywhere.

In "speech":

- Ratings in menus: your result (OK, Superb or Perfect) after a game's name, on
  the game list, in the towers and in the museum. On at first. Right after you
  play a game, its result is always said.
- Skill Stars in menus: "Skill Star" after the name of a game where you have
  it, in the same places. On at first.
- Your flow: the number in the museum and in the file menu. On at first.
- High scores in menus: on the game list, in the towers and on a game's page in
  the museum. On at first. The score right after a game is always said.
- Descriptions: what a game, a thing in the shop, a mascot or a memory is
  about. On at first. The goal of a challenge is always said.
- Description of the map: what the picture on the map looks like, when you open
  it. On at first. Where you are is always said.
- Text bubbles in games: what a rhythm game writes on screen while you play it,
  such as speech bubbles, song words and the song's name. On at first. The
  practice before a game is always read, except for lines the game says out
  loud itself (Flipper-Flop's counts): those follow this setting.
- Button hints: which button does what, where the game shows it, such as "X:
  Play game, A: Practice" before a rhythm game and "B Exit Café". On at first.
  What a practice tells you to press is always read. When this is off,
  Control+F1 still says them.
- Touch buttons: the words on the lower screen's buttons, such as "Café,
  Challenges, Open Map" on the game list and "Manual, Settings" in the Café. On
  at first. When this is off, the keys that step through them still say them.
- Saving: "Saving..." each time the game saves. On at first.
- Positions: where you are in a menu, such as "3 of 4" after a game's name.
  Also the shop's shelves ("shelf 1 of 6") and this menu. On at first.

In "sounds":

- Skill Star beep: the short rising beep just before the press that earns the
  Skill Star. On at first.
- Skill Star beep volume: only there while the beep is on. You hear the beep
  when you change it. From off to 100 percent, in steps of 5. 50 percent at
  first.
- Sick Beats laughs from the side: each virus laughs from where it comes from.
  Off, all laughs are the game's own, in the middle. On at first.

The rest:

- Keys: opens a list of the mod's keys. Press Enter on one, then the new key;
  Escape leaves it as it was. If another action has that key, the mod says
  which one, and you press another key. A key that RetroArch or Azahar uses
  itself can't be chosen either, except with Control or Shift: then only the
  mod gets it. Escape goes back to the settings. The last line restores all
  keys, after a question.
- Controller: the same list for a controller's buttons. Press Enter or A on
  one, then hold one or both triggers and press the new button; Escape or B
  leaves it as it was. A button that another action has is refused too. "Swap
  face buttons" is here too.
- Restore default settings: asks if you are sure, and starts on No. Your keys
  and buttons stay.
- Close settings.

A change is saved at once, in settings.txt in the mod's folder.

## Not done yet

- The Japanese and Korean versions.
- In a tower, the keys for the touch buttons don't find Café and Challenges.
- No position is said yet on the Challenge Train, when you play with friends,
  and on the Café's settings pages.
- The Skill Star beep doesn't sound in the museum yet.
- Games installed into Azahar (rather than opened as a file) are not found yet.
- The mod's own words (coins, the result names, the settings and the key help)
  are not checked by native speakers. They are in data\strings, a folder per
  language, and you can change them there.

## Reporting a problem

When a part of the mod makes a mistake, you hear it once ("Mod error in shop"),
and the rest of the mod goes on. The mod also says when it loses the game, and
when the game that runs is one it doesn't know.

Everything the mod says is written to mod\mod.log, fresh each time it starts.
The two runs before are kept as mod.1.log and mod.2.log. When you report
something, please say what you did and what you heard or expected, and attach
mod.log from that run. Open an issue on this GitHub page.

## For developers

The mod is Python, built on Vertical Blank. To fix something in the mod, change
it here and start the mod again. To change the kit too, clone it next to this
folder and install that copy (its README says how). The game's facts are in
`mod/game`, what is said in `mod/screens` and `mod/cues`, and what we know
about the game's memory in `docs/memory-map.md`. Run the tests with `python -I
-m unittest discover -s tests/unit`, or with `python -I tests/versions.py` for
every version of the game you have.

## Thanks

Speech and sound by Loadstar, which uses Prism (both in Vertical Blank's
`verticalblank/lib`, with their licences). The Rhythm Heaven modding
community's documents on Tickflow and the game's scenes helped a lot (see
`docs/resources.md`). The rules for describing pictures come from Stormwatcher
and Non-Visual Calculus by Rashad Naqeeb (MIT license).

## License

The zlib license: see [LICENSE](LICENSE). The game and its texts are Nintendo's
and are not part of this mod.
