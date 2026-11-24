# To test live (by the user)

Tick off and write down what was heard. Remove an item once the user
confirms it. Start the mod with `python -I mod/main.py` (Claude: in the
background, only when the user says go; it talks over NVDA).

## Now

- [ ] C on the game list says the coins ("12 coins"); nothing where the game
      doesn't show them. Try a real key press; also with NVDA running.
- [ ] Coins are said after a reward, with the word, once.
- [ ] Pause menu: "Pause!" and the item, then each item. The cursor's place was
      right in the log (2026-11-24); does it sound right?
- [ ] Dialogue: coloured words no longer cut the line ("The Café is open
      now!"); typed lines come in pieces, each once; the name before the line;
      nothing from behind the box.
- [ ] Back from the file menu to the title: only the title is read.
- [ ] Coming to the game list: the game's name comes first, then the
      description (it waits until the list says it is ready); moving to another game does cut off the old one.
- [ ] Results screen: stop on it for Claude to look. The score's number
      wasn't read (a picture?).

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
- [ ] PS5 controller: a button for the coins, if wanted (2026-11-24: paired,
      seemed not connected).

## Confirmed in the log

- Restarting the game while the mod runs: connected again within a second
  (2026-11-24).

## Confirmed by the user

- File menu slots and the slot list, in, out and back (2026-11-24).
- General reader: "mostly works", before the fixes above (2026-11-24).
