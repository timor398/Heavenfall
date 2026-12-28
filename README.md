# Rhythm Heaven Megamix Access

Speech for Rhythm Heaven Megamix (Rhythm Paradise Megamix in Europe) on the
3DS, for blind and visually impaired players. It runs next to the emulator
and reads the game's menus and text aloud through your screen reader (NVDA,
JAWS) or the Windows voice.

The rhythm games themselves are played by ear, as the game intends. The mod
reads what a sighted player sees and the sound doesn't tell: menus, story
talk, questions, scores and results. All text comes from the game itself,
in the language you play in.

This is a test version. Some screens are not read yet (see "Not done yet"
below). Reports are very welcome.

## What it reads

- The file menu and the save slots.
- Story talk, with the speaker's name, and the answers when you get a
  choice.
- Every Yes/No question, and the pause menu.
- The game list: the game's name, its description, your high score, and
  your result (Superb, Perfect or OK). The towers the same way.
- After a game: your score ("High Score" when it is a new record) and your
  rating.
- The Challenge Train: the chosen challenge and its goal.
- Other screens: any text that appears or changes is read.

Sounds the mod adds in the rhythm games:

- Sick Beats: a short beep for each virus, panned left or right by where it
  comes from, just before you press.
- The Skill Star: a short rising beep when the Skill Star chance comes up,
  in every game.

## What you need

- Windows (64-bit).
- The European version of the game (Rhythm Paradise Megamix, product code
  CTR-P-BPJP), as a decrypted .3ds or .cci file. You need to dump this from
  your own cartridge or console. The mod doesn't include the game and can't
  help you get it. Other versions (US, Japan, Korea) are not supported yet.
- One of these emulators:
  - RetroArch with the Citra core or the Azahar core.
  - Azahar on its own.
- Python 3 (3.12 or newer), 64-bit, from python.org.
- RetroAccessKit, the part all RetroAccess mods share (see "Getting the
  mod"). No other packages are needed.

### For RetroArch

Turn on Network Commands: in RetroArch, Settings, Network, Network Commands,
set to On. (Or, with RetroArch closed, set `network_cmd_enable = "true"` in
retroarch.cfg.) The mod reads the game's memory straight from RetroArch's
process, and uses Network Commands to ask RetroArch what it is playing.

### For Azahar

Azahar refuses a game file that is only partly decrypted (the game part is
decrypted, but the file's other parts are still marked as encrypted). If it
won't load your file, make a fully decrypted copy of it. RetroArch's Citra
core loads either kind.

## Getting the mod

On this page, open Code, then Download ZIP, and unpack it anywhere. Or, with
git:

    git clone https://github.com/timor398/RhythmHeavenMegamixAccess

Get RetroAccessKit the same way. Then open a command prompt in the
RetroAccessKit folder and install it, once:

    python -I -m pip install .

## Starting it

1. Start the game in RetroArch or Azahar.
2. Open a command prompt in the mod's folder and type:

       python -I mod\main.py

3. You hear "Rhythm Heaven Megamix Access ready". Switch back to the
   emulator and play.

To stop the mod, go back to the command prompt and press Control+C, or
close it.

The mod finds the game file by itself: the game you played last in
RetroArch or Azahar, RetroArch's playlists, or the folders the emulators
look for games in. If it can't find it, it says once "start the game in
RetroArch or Azahar, then I will find it", and waits.

You can start the mod before or after the game. It finds the game again if
you restart it or the emulator.

## Keys

The mod's keys work only while the emulator's window is in front, and not
together with Shift, Control, Alt or the NVDA key. The emulator gets the key
press too, so these keys should not be set to anything in your emulator.

- C: says your coins, on screens where the game shows them.
- N: steps through the touch-screen buttons on the screen (the game list,
  the Café and its settings), and says each one's name.
- M: taps the touch button that N said last.

Start or Select also skips a story talk, the drum lesson (only on the
story path, not as a replay from the Café) or an ending with its credits.
The game carries on and saves as usual.

## Not done yet

- Only the European version.
- The StreetPass reward's pictures (coins, turnips) are not said yet.
- In talk choices, the answers are read, but not which one is chosen.
- The Skill Star beep doesn't sound in the museum yet.
- Feed Goat's counts (drawn as pictures) are not said.
- Games installed into Azahar (rather than opened as a file) are not found
  yet.
- "... ready" is said in English, whatever the game's language.
- The mod's own words (coins, the result names) were taken from the game's
  own sentences but are not checked by native speakers. They are in
  data\words.tsv, one line per language, and you can change them there.

## Reporting a problem

Everything the mod says is written to mod\mod.log, fresh each time it
starts. The two runs before are kept as mod.1.log and mod.2.log. When you
report something, please say what you did and what you heard or expected,
and attach mod.log from that run. Open an issue on this GitHub page.

## For developers

The mod is Python, built on RetroAccessKit, an installed package (its README
says how to install it; `kit_version.txt` here names the kit version the mod was last
tested with). The game's facts are in
`mod/game`, what is said in `mod/screens` and `mod/cues`, and what we know
about the game's memory in `docs/memory-map.md`. Run the tests with
`python -I tools/replay_all.py`.

## Thanks

Speech by Prism, sound by Loadstar (both in RetroAccessKit's
`retroaccess/lib`, with their licences). The
Rhythm Heaven modding community's documents on Tickflow and the game's
scenes helped a lot (see `docs/resources.md`).
