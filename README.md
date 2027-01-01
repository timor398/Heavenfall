# Heavenfall

Heavenfall is a screen reader mod for Rhythm Heaven Megamix on the 3DS, called Rhythm Paradise Megamix in Europe. It runs next to the emulator and reads the menus, the story, the questions and your results through your screen reader (NVDA, JAWS) or SAPI.

The rhythm games themselves you play by ear, as they were made to be played. The mod adds a sound only where the game shows something you can't hear.

**I have completed the whole game with this mod.** You can do everything in the story, the Café, the shop, the museum and the challenges. A few things are still missing: see [What doesn't work yet](#what-doesnt-work-yet).

Lost in the game? Press Control+F1, or the left trigger and Start on a controller. It says which buttons the game shows on this screen, then the mod's keys that work there.

## Installing

### What you need

- Windows, 64-bit.
- The game as a decrypted .3ds or .cci file, dumped from your own cartridge or console. The European version (product code CTR-P-BPJP) and the American one (CTR-P-BPJE) both work. The mod doesn't include the game and can't help you get it.
- An emulator: RetroArch with the Citra or the Azahar core, Azahar on its own, or BizHawk. RetroArch is tested most and needs no special settings. BizHawk is new here and hardly tested, so tell me how it goes.

### Getting the mod

1. Download `Heavenfall.zip` from the [latest release](https://github.com/timor398/Heavenfall/releases/latest).
2. Unpack it into a folder of its own, anywhere. "Extract all" in Windows makes that folder for you. Keep everything in the folder together: the exe needs the files next to it. You never have to open the `_internal` folder.

To uninstall, delete the folder.

### Updating

When the mod starts, it asks GitHub if there is a newer version. If there is, you hear "Heavenfall 1.2.0 is available, you have 1.1.0. Update now? Y or N". Answer in the mod's console window.

- Y: the mod downloads the new version, checks it, puts it in place and starts again by itself. Your settings and your own sound stay.
- N: the mod starts as usual, and asks again next time.

Version 1.0.0 can't update itself: do that one by hand, once.

If the update fails, the version you have starts, and `update.log` in the mod's folder says why. The mod sends GitHub nothing about you, only the question. To turn it off: "check for updates" in the settings.

Updating by hand: unpack the new ZIP somewhere else, and copy `settings.txt` and `skill_star.wav` from the old folder to the new one, if they are there.

What is new in each version: [the list of changes](https://github.com/timor398/Heavenfall/blob/main/changes.md).

### Starting

1. Start the game in your emulator.
2. Open `Heavenfall.exe` in the mod's folder. A console window opens and stays open while the mod runs.
3. You hear "Heavenfall ready". Switch back to the emulator and play.

You can also start the mod before the game, and it finds the game again when you restart the emulator. To stop the mod, close its console window, or press Control+C there.

### If it doesn't start

- Windows warns that the file is unrecognized: the exe isn't signed. Choose More info, then Run anyway.
- Your antivirus blocks or removes it: the mod reads the emulator's memory, listens for its own keys, and puts a small piece of code in the emulator to keep the controller from the game while you hold the trigger. Some antivirus programs distrust that. Please report it, with the name of your antivirus. You can also run the mod with Python: see [For developers](#for-developers).
- "start the game in RetroArch, Azahar or BizHawk, then I will find it": the mod can't find your game file yet. Start the game, and the mod goes on by itself: it sees which file the emulator has open. If it keeps waiting while the game runs, check that it is the European or American version, and that the emulator doesn't run as administrator. A game installed into Azahar, rather than opened as a file, is not found yet.
- "unsupported game or version": the emulator runs another game, or a version of this one that the mod doesn't know. It works with the European and the American version.
- "is already running": the mod was started before, so you don't need this second one.
- Azahar won't load the game: your file is probably only partly decrypted. Renaming it to .cci doesn't help. Make a fully decrypted copy, or use RetroArch's Citra core, which loads either kind.
- You have both versions of the game and changed to the other one: stop the mod and start it again.

## Playing

### Menus

Move through the game's menus with its own buttons, and the mod says what you are on. On the game list that is the game's name, your result (OK, Superb or Perfect), "Skill Star" if you have it, where you are in the list, what the game is about and your high score. Something you don't have yet, where the game shows "???", is said as "locked".

Press C to hear your coins, on any screen where the game shows them. Press F to hear your Flow Balls, anywhere once you have chosen your file.

### Touch buttons

Some buttons are only on the 3DS's touch screen, such as Café, Challenges and Open Map on the game list. Control+Right and Control+Left step through them, and Control+Enter taps the one you heard last. This works on the game list, in the Café and in the Café's settings.

Open Map says where you are and describes what the map looks like.

### Rhythm games

When a game shows its name, press A to start with the practice, or X to play it at once. In a game without a practice, both play it.

The practice is read to you, with the buttons to press. Afterwards you hear your score, "High Score" if it is a new record, and your rating.

The mod adds two sounds:

- The Skill Star: a short rising beep just before the press that can earn you the star, in every game.
- Sick Beats: each virus laughs from the side it comes from, just before you press. Left and right are where you hear them, a higher laugh is up and a lower one is down. This is not reliable in the emulator's fast forward.

In Charging Chicken you hear the timer count down while you hold the button. In the settings you choose speech, sounds or off.

### Skipping

With the mod running, the game's own Start or Select button skips:

- A story text. If it has a question or news in it, such as the Café opening, you go straight to that. Press again to skip the rest.
- The drum lesson at the start of the story, but not when you play it again from the Café.
- An ending with its credits.
- The picture after the last text of the story, then the narrator (a second press), then the Game Records.

The game carries on and saves as usual.

### The Café and beyond

- The shop: what each thing is and costs, the shelf you are at, and the coins or Flow Balls you have.
- The museum: each game with your result, and on its page your score and what you can open. The badges, mascots and memories are read too.
- The goat: what you launch and how much is left, how full its gauge is, and its level. Left and Right change what you launch. To launch, pull the Circle Pad down about two thirds and let go.
- The StreetPass Terrace: who you can have a duel with, their Flow and favorite game, and what you win. The game has people of its own there, so you don't need to meet anyone.
- Challenge Land and the Challenge Train: the challenge, its goal, and "Clear" once you have done it.

## Keys

The mod's keys work only while the emulator's window is in front. You can change them all in the mod's settings.

- Control+F1: the buttons the game shows on this screen, then the mod's keys that work now
- Control+M: open or close the mod's settings
- C: your coins
- F: your Flow Balls. In RetroArch F also turns full screen on and off: change one of the two
- Control+Right and Control+Left: next and previous touch button
- Control+Enter: tap the touch button you heard last on this screen

The emulator gets a plain key such as C too, so don't use that key for a button in your emulator. If you do, the mod warns you once at the start. Keys with Control or Shift are safe: only the mod gets them. But if Shift itself is a button in your emulator, the game still gets that. In RetroArch the right Shift is Select at first, so use the left one.

## Controller

Hold the left trigger and press a button. While you hold it, the game gets nothing from the controller. If this can't work in your emulator, the mod says so.

- Left trigger and Start: the buttons the game shows, then the mod's buttons that work now
- Left trigger and Select: open or close the mod's settings
- Left trigger and Up: your coins
- Left trigger and Down: your Flow Balls
- Left trigger and Right or Left: next and previous touch button
- Left trigger and A: tap the touch button you heard last

A is the right one of the four buttons and B the bottom one, as on a 3DS. On a PlayStation controller, A is Circle and B is Cross. If you want them the other way round, turn on "swap face buttons" in the settings, under "controller". It swaps A with B and X with Y, in the game and in the mod, for as long as the mod runs.

Every button you press cuts off what is being said, as a key does.

You can choose other buttons in the settings, with the left trigger, the right trigger or both. The game doesn't get a trigger that the mod uses.

## Settings

Control+M opens the settings. The emulator gets no keys or buttons while they are open, but the game is not paused.

- Up and Down: move through the settings
- Left and Right: change one
- Enter: turn it on or off, or open a submenu
- Escape: back, or close
- On a controller: the directional pad moves and changes, A chooses, B goes back. You don't need the trigger here.

A change is saved at once, in settings.txt in the mod's folder. Everything under speech and sounds is on until you turn it off.

### Speech

- Ratings in menus: OK, Superb or Perfect after a game's name. Your result right after a game is always said.
- Skill Stars in menus: "Skill Star" after the name of a game where you have it.
- Your flow: the number in the museum and the file menu.
- High scores in menus. The score right after a game is always said.
- Descriptions: what a game, shop item, mascot or memory is about. The goal of a challenge is always said.
- Description of the map: what the place where you are looks like, when you open the map. The place's name is always said.
- Text bubbles in games: what a game writes while you play, such as speech, song words and the song's name. The practice is always read, except for lines the game says out loud itself, such as the counts in Flipper-Flop.
- Times left in a practice: how many times you still have to do it, such as "4 more times!", and "Clear" when you are done.
- Charging Chicken timer: the number that counts down while you hold the button. Speech says every number. Sounds plays the game's own voices for 3, 2 and 1 and a low one at 0, and nothing before those. Or turn it off.
- Button hints: which button does what, where the game shows it, such as "X: Play game, A: Practice". What a practice tells you to press is always read, and Control+F1 always says the buttons.
- Touch buttons: the words on the lower screen's buttons. The keys that step through them always say them.
- Saving: "Saving..." each time the game saves.
- Positions: where you are in a menu, such as "3 of 4", and the shop's shelves.

### Sounds

- Skill Star beep.
- Skill Star beep volume: from off to 100 percent, 50 at first. You hear the beep as you change it.
- To use a sound of your own as the beep, name it `skill_star.wav`, put it in the mod's folder, next to the exe, and start the mod again. It has to be a WAV file, and a short one works best. Delete it to get the beep back.
- Charging Chicken sounds volume: only here when the timer is set to sounds.
- Sick Beats laughs from the side. When this is off, you hear the game's own laughs, in the middle.

### Check for updates

Asks GitHub for a newer version when the mod starts: see [Updating](#updating).

### Keys and controller

- Keys: press Enter on an action, then its new key. Escape leaves it as it was. The mod refuses a key that another action has, or that your emulator uses itself, unless it has Control or Shift. The last line restores all keys.
- Controller: press Enter or A on an action, then hold one or both triggers and press the new button. Escape or B leaves it as it was. "Swap face buttons" is here too.

Restore default settings asks if you are sure. It leaves your keys and buttons alone.

## Languages

The mod speaks the language you play the game in: English, French, German, Italian or Spanish. The game's texts come from the game itself. Until the mod knows the game's language, it speaks the language of Windows, or English if the game doesn't have that one.

The mod's own words, such as its settings, have not been checked by native speakers yet. They are in `data\strings`, a folder per language, and corrections are very welcome. An update replaces those files, so send me what you change.

## What doesn't work yet

- Cutscenes are not described.
- The Japanese and Korean versions are not supported.
- Your position in the list is not said when you play with friends, or on the Café's settings pages.
- Games installed into Azahar are not found: open the game as a file.

## Reporting a problem

Open an issue on [the issues page](https://github.com/timor398/Heavenfall/issues). Say where you were, what you did, what you heard, and what you expected. Attach `mod.log` from the mod's folder: it holds the mod's version and everything it said. It starts fresh each time you start the mod, and the two runs before are kept as `mod.1.log` and `mod.2.log`.

If a part of the mod makes a mistake, you hear it once, such as "Mod error in shop", and the rest goes on. Those are worth reporting too.

## For developers

The mod is written in Python, on top of [Vertical Blank](https://github.com/timor398/VerticalBlank), the part my retro game mods share. To run it without the exe, you need 64-bit Python 3.12 or newer. In a command prompt:

    git clone https://github.com/timor398/Heavenfall
    cd Heavenfall
    python -I -m pip install --force-reinstall https://github.com/timor398/VerticalBlank/archive/main.zip
    python -I src\main.py

To change Vertical Blank too, clone it next to this folder and install your copy, as its README explains.

- `src/game`: the facts about the game
- `src/screens` and `src/cues`: what is said and played
- `docs/memory-map.md`: what we know about the game's memory

Run the tests with the first command, or with the second for every version of the game you have:

    python -I -m unittest discover -s tests/unit
    python -I tests/versions.py

## Thanks

- Rashad Naqeeb, whose Stormwatcher and Non-Visual Calculus (MIT license) gave this mod its rules for describing pictures.
- The Rhythm Heaven modding community, for its documents on Tickflow and the game's scenes. They are listed in `docs/resources.md`.
- ChipsAhoiMcCoy, whose Arcana (zlib license) gave this mod the idea for its updates.
- Loadstar, for speech and sound, and Prism, which it uses. Both come with Vertical Blank, with their licenses.

## License

The zlib license: see [LICENSE](LICENSE). The game and its texts are Nintendo's and are not part of this mod.
