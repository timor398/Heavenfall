# To test live (by the user)

Tick off and write down what was heard. Remove an item once the user
confirms it. Start the mod with `python -I mod/main.py` (Claude: in the
background, only when the user says go; it talks over NVDA).

## Now

- [ ] Quitting a game from the pause menu: its question ("Your coins will be
      lost. Do you still want to quit?" at a gate), then No or Yes as the
      arrow moves; back on the pause menu after No. Was silent (the user,
      2026-11-28): the pause menu stays open under it and took the poll.
- [ ] Sick Beats: a short beep with each virus laugh, from where it must be
      hit a beat later: from the right for right, from the left for left, a
      high beep in the middle for up, a low one for down. First try
      (2026-11-28): the beep came with the dash and the hit, a beat late;
      now it is on the laugh. The laughing animation's number is from the
      game file, not yet seen live: if nothing beeps, the log lists the
      animations seen ("Sick Beats: animation ..."). Up to about a tenth of
      a second after the laugh. Pitches and loudness: cues/sick_beats.py,
      BEEPS.
- [ ] After the pause menu, a Yes/No question or a talk choice, what is
      still on screen is not said again (Blue Birds said "You" after every
      Continue, 2026-11-28). A real change of screen is still read.
- [ ] "You" (the marker over your character in Blue Birds, Flipper-Flop and
      other group games) is never said; the rest of the screen still is.
- [ ] "Fin." at the end of Blue Birds is never said.
- [ ] Skip, what is left to hear (confirmed by the user on a new save,
      2026-11-28: the narrations, the drum lesson, the opening talk and the
      first stage's talk each end in one press of Start or Select; a talk
      after a game too; the game goes on and saves; everything up to clearing
      a stage, the lock and the new games too). Still to check: the gates (a
      talk that stops early at a line that does something: a question such as
      the Gatekeepers', coins, a notice: the line before it shows at once, A
      brings it, a press again ends the rest); the drum lesson skipped during
      the drumming itself.
      Save backup: "recordings/2026-11-28 save backup before talk skip".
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
