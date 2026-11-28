# To test live (by the user)

Tick off and write down what was heard. Remove an item once the user
confirms it. Start the mod with `python -I mod/main.py` (Claude: in the
background, only when the user says go; it talks over NVDA).

## Now

- [ ] Drum lesson skip: Start or Select during the lesson (first time on a
      new save, or "Play Intro"): the lesson ends on the next A (at once
      during the drumming), and the game goes on: the narration the first
      time, the Café or the menu after "Play Intro". Done by hand once and it
      worked (2026-11-28); now in the mod. In mod.log: "write ... (skip the
      drum lesson)".
- [ ] After the pause menu, a Yes/No question or a talk choice, what is
      still on screen is not said again (Blue Birds said "You" after every
      Continue, 2026-11-28). A real change of screen is still read.
- [ ] "You" (the marker over your character in Blue Birds, Flipper-Flop and
      other group games) is never said; the rest of the screen still is.
- [ ] "Fin." at the end of Blue Birds is never said.
- [ ] Talk skip (2026-11-28; save backed up in "recordings/2026-11-28 save
      backup before talk skip"): in a story talk, Start or Select while a line shows (the game makes them one button).
      Nothing is said by the mod; the talk ends at once the game's way (its
      jingle, then the game list or what comes next). If a line ahead does
      something (a question, coins, a notice), it stops
      there instead: the line before it shows at once, A brings that line,
      a press again ends the rest. The opening talk too (test it on a new
      save; the drum lesson is a scene of its own). In mod.log:
      "write ... (skip LABEL: end)" or "(... to line N of M)", or "SELECT:
      nothing to skip". It goes past lines that start music (the game list starts its own). Check after the talk: the lock opens after an All Clear, the
      next game unlocks, the game saves; and Start or Select outside talks
      does what it did before (pause in a rhythm game).
- [ ] Dialogue: coloured words no longer cut the line ("The Café is open
      now!"); typed lines come in pieces, each once; the name before the line;
      nothing from behind the box.
- [ ] Results: the score is said when it has finished counting up, after
      "High Score" when there is one ("High Score, 93"). Confirmed by the
      user after a new record (2026-11-27). Below the record (Karate Man, 94
      against 95): no "High Score" from the game, "94" said (log, 2026-11-27).
      Now "Score, 94" there (the user's wish); to hear.
- [ ] Back on the list after clearing a land (All Clear, LumBEARjack,
      2026-11-27): "Saving...", the description, the high score, but no
      name; the user moved on a second later. Record it if it happens again.
- [ ] Coming to the game list from the file menu: the name first (it came
      after the description once, 2026-11-27).

- [ ] Back on the game list after a game: nothing from the list while the
      talk after the game plays; the talk is read; then, once the list is in
      your hands, the name first, then the rest (2026-11-27).
- [ ] Talk choices (the Gatekeepers' "ARE YOU PREPARED...?", the coin helper,
      the museum, the Challenges): the answers are said in order when they
      appear (they weren't said at all before). Which one is chosen: not yet;
      start the recorder with 4F3500 when one comes up, press down, up, down.
- [ ] Yes/No questions (Gatekeeper Trio, shop, Challenges, any): the question
      and the answer the arrow is on; up and down say the other answer. Then
      try one away from the game list (shop, Challenges) too: same box, so it
      should work there, not checked (2026-11-27).

## Maybe fix later (the user, 2026-11-24: fine for now)

- Café (scene 4F05E4), coming in: reads everything ("Talk to Barista, B Exit
  Café, Manual, Settings"; the last two are touch screen buttons), then the
  barista's talk cuts it off, then the menu is read again. Find its ready
  signal (recording "2026-11-24 new file/watch.log"). Closed places are "???"
  in the game's own text. The barista's lines (masterT) have no speaker's name.

## Later

- [ ] Another language (console language in Citra): the texts, and our words
      (coins) in that language. Then a native speaker for our words.
- [ ] Another game or version running: "unsupported game or version" after
      about 10 seconds.
- [ ] Button pictures in texts: only A and HOME checked; the others from
      what is known of the 3DS. D-pad and some others have no word yet.
- [ ] Map ("Open Map"), Café, challenges, shop: not seen yet.
- [ ] Change Mii and Delete's question boxes: ask the user first, and back up
      the save (game closed).
- [ ] A controller button for the coins, if wanted.

## Confirmed in the log

- Restarting the game while the mod runs: connected again within a second
  (2026-11-24).

## Confirmed by the user

- File menu slots and the slot list, in, out and back (2026-11-24).
- General reader: "mostly works", before the fixes above (2026-11-24).
- Coming to the game list: the order is good (2026-11-24).
- C says the coins (2026-11-24).
- Pause menu; coins after a reward; B on the file menu to the title
  (2026-11-24; the reward isn't in the logs kept, so listen for it again).
