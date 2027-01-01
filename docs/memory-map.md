# Memory map

Europe version (CTR-P-BPJP), Citra core. Each entry: confirmed live, from
code, or guess. Game addresses. A recording named here is only where it was seen: most are deleted.

- Emulated memory: the block of 10001000 (hex) bytes in retroarch.exe, from
  +40 (confirmed live after a RetroArch restart, 2026-11-24).
- 00100000 code, 0039A000 read-only data (both equal the game file), 00521000
  data and bss (confirmed live).
- 08000000 heap, at 2C00000 in the emulated memory (confirmed by reading
  message files and pointers there). Its size F22000 is a guess.
- 30000000 linear memory, at 0 (guess, from pointers).

## What is on screen: layout panes (seen live on the file menu, 2026-11-24)

The game uses Nintendo's layout system: every picture, text box and group is
a pane in memory, with its name from the layout file. A pane (offsets):

- +00 its kind (vtable): 4F8000 plain (RootPane: seen), 4F81AC and 4F8150
  picture and window (guess), 4F820C text box (seen).
- +04 and +08 links to its neighbours, +0C parent (seen).
- +14 list of children (links at child +4), +10 how many (seen). +1C position,
  +34 scale, +3C size (floats). +44 flags (lowest bit: on), own opacity, opacity
  with the parents' fading. +48 place on screen, 3x4 floats: x at +54, y at +64,
  middle 0.
- +80 name, up to 24 bytes. Text box: +A4 pointer to its words, UTF-16 (seen).
- A pane shows if it and all parents are on, with own opacity above 0, it has
  a size and is within its screen, and its screen object is drawn (below).
- Names repeat between screens: look inside one screen's tree.
- 4F806C: a fifth kind, parts (the A icons).
- File menu: T_file_top, T_name_00..03, T_nori_00..03 (Flow), T_button_00..02
  (Start, Change Mii, Delete).
- Texts in the message file are labelled layout name + pane name
  (select_file_T_file_top).

## From the code (Ghidra, 2026-11-24; 9557 functions)

- 0054EFE4-0054F04C: pointers to 27 objects, probably the game's main systems
  (each starts with its own vtable, seen in two dumps; what each one is: not
  known).
- 0028A46C makes a screen object (base vtable 4F43D4); 0011C6B0 makes a Layout
  (vtable 4F8104).
- 26 layouts in the heap: 5 are parts inside others, 21 belong to a screen object.
- Found live on the title screen (2026-11-24): 21 screen objects in the
  linear memory, in chained lists. +00 kind (vtable: each screen its own),
  +04 previous, +08 next, +0C layout (its +10 is the RootPane), +34 order
  (pause 3E6, message 1, system 64...), +38 to +3B one byte each.
  The lists' last objects are pointed at from the object at 0054EFFC
  (833F7E0 then) +F4, +FC, +100. Fixed pointers to some screens: 0052F3F4-
  0052F5AC (pause 0052F4F0). Title, file menu and title's bottom screen are
  held by one object (892ABB4, 892ABB8, 892ABBC then).
- Byte +38 of a screen object: drawn (confirmed live and in the drawing code,
  001C0A74, which goes through four lists: +F4, +F8, +FC, +100). +30: 1 top
  screen, 2 bottom. +3A: not known.
- The pause menu is always "drawn", but shrunk to nothing or off screen while
  closed.
- Pause screen (kind 4F04C4; its code at 0018EE78; cursor seen in the log): +5C number
  of items, +60 cursor, +58 on what each item is. +64: 1 for the frame in
  which an item is chosen. [+10] on: its animations; the first opens it, and
  its +14 is 0 from the moment the menu closes, about three frames before it
  is gone (seen live 2026-12-29). The menu takes no buttons then.
- Quit from the pause menu: a Yes/No question opens over it (the pause menu
  stays up), in its own dialog [0052F4F4] (kind 4F3BC8; the shared question
  layout: confirmT, confirmUT No, confirmDT Yes, menuU_arrow; seen live
  2026-11-28). The text by case (0018EE78): pause_exit_confirm_gate_not_clear
  or _gate_clear at a gate, _perfect, _challenge_... (common.msbt).

## The current scene (confirmed live, 2026-11-24)

- [0054EFDC] + 4: pointer to the current scene object; its first word says
  which scene. 4F02D4: title screen and file menu.
- Title scene: +A4 byte, state: 0 title, 2 to the slots, 4 slots, 5 to the
  list, 6 list (Start / Change Mii / Delete), 3 back to the slots, 1 back to
  the title. From its update (00183820): 7 a new save's Mii is chosen, 8 and 9
  Change Mii, 11 and 12 how to delete (X and Y held; +C0 counts the frames), 13
  deleted (the message goes with A or B), 14 a new save's questions, such as
  sharing data with Nintendo (001833E0, its step at +A5), 10 the game starts.
  Messages are in the system box: T_system_cmn, with two buttons T_system_cmn_00. +AC slot 0-3, +B0 list cursor 0-2. +B4 title screen object, +B8
  file menu, +BC title's bottom screen.
- Scene kinds seen (recording "2026-11-24 game list"): 4F2B20 game list (+21C
  goes 5, 4, 1, 0 as it comes in, but is 0 too while the scene is still being
  built; +200 (word): 0 only while the player has the list in hand, 1 while
  it comes in, 101 while an event plays, such as the talk after a game; the
  name shows only then; confirmed in "2026-11-27 yes no and back from a
  game"; +220 frames since the last move), 4F1B90 after choosing a game (X play, A practice),
  4F22FC the tutorial / game. 4EFD10 a tower's game list: +FC (half word)
  1 while it comes in, 101 while an event plays (the new high score), 100
  while it moves on to the next game, 0 in hand; +114 frames since the last
  move (recording "2026-11-28 back to the tower", watch.log); +A4 the
  tower's number (8 Lush, 4 Barbershop), +A5 its five games. Each tower's
  progress in the save file: a byte per tower at +2C74 (1 or 2 flow not
  fixed, 3 fixed); the map (001F2E44) starts a tower's ending talk once all
  its games are OK or better, then sets 3. After the remix that does it, the
  tower shows the remix's page for a second with +FC at 0, then leaves
  ("2026-12-06 remix clear and tower talk", screenshots). 4F1DAC the
  Challenge Train: its list is a wheel of name boxes T_c_stage_00 to 05,
  all rewritten on a move; the chosen one is always T_c_stage_02 (its
  description, explainT, on another screen; seen live 2026-11-28). Each
  box's "Super Hard!" (T_Hard_06 to 11 for boxes 00 to 05) is hidden through
  its icon (icon_c_hard_00..05, flag bit 1 off) when the challenge isn't.
- Yes/No questions: one shared layout, cmn_dialog_wdw in EUlayout/common.zlib
  (confirmT the question, confirmUT the upper answer, confirmDT the lower,
  menuU_arrow the arrow; wdwT a plain message, then without the arrow). On
  the game list its screen kind is 4F3BC8. No number for the choice in the
  scene or the screen's first 400 (hex) bytes; the arrow stands level with
  the chosen answer (its y equals the answer's: -26 upper, -56 lower; its x
  pulses). Confirmed in "2026-11-27 yes no up and down".
- Talk choices: cmn_select_talk (select_talk_00T..02T the answers, blank for
  "cancel"; cursor_00P..02P). Seen live after the Gatekeeper Trio's "ARE YOU
  PREPARED FOR THIS CHALLENGE?" (recording "2026-11-27 yes no and back from a
  game", 248 s): screen kind 4F3500 on the top screen, byte +46: 1 opening,
  2 waiting, 3 closing. Which answer is chosen: the answers' screen's +48,
  0 the first (the talk's +104 points at that screen; seen live 2026-12-06
  in Challenge Land's "Do you dare?", save state 92). In the text,
  a line offering them holds code group 2 kind 1 with the answers' labels:
  the gates (map_gate_0N_branch), the coin helper (map_retry_help), the
  museum (museum_talk_branch), the Challenges (treasure_talk_branch,
  treasure_talk_campaign).
- Another choice layout, not seen live: platform in treasure_common (T_ok1P..4P,
  cursor_ok1P..4P).
- 4F05E4 Café: titleT_game1 the place ("Talk to Barista", "???" when closed),
  operationT help, masterT the barista's line (seen in the log, 2026-11-24).
- Game list screen 4F4EF0: +70 low byte, the selected game: 59 (hex) Karate
  Man, 05 Fillbots, 07 Air Rally.

## Practice or real game (from the code and all scripts, 2026-12-28)

- Scene object +98: the scene's number (resources.md). 00 to 43 hex are the
  rhythm games, remixes and endless games. Seen in the recording "2026-11-27
  score": 17 Rhythm Rally, 26 Flipper-Flop, 49 prologue, 4A results, 47 list.
- [0054F024] + A30 (byte): 1 while the pause menu offers Skip. Script command
  6F sets it (00288D50), the pause menu reads it (002810F8). A practice turns
  it on before its first line, and the script that ends a practice (004CC894)
  turns it off.
- Checked in every game script: all 762 text lines fit (275 of a practice, 468
  of a real game, the rest rules and advice, which count as practice). In the
  recording it is 1 in both practices and 0 from the skip on.
- Not usable: the mode (command 2B, table at 0055084C) stays 0 in Karate Man,
  Sick Beats, Coin Toss and Clap Trap. +A6 only says a game has a practice.
- Frog Hop's bubble in the song is ntrFrogL_voice_turn, in window_T: the same
  box as the practice talk.

## The Challenge Train between two games (from the code, 2026-12-28; seen live before the first game)

- Scene kind 4F3410, number 5A (made at 0029BABC, update 00298E4C). Before it
  comes Challenge Land with the list of challenges: 4F1DAC, number 59.
- Challenge Land's entrance (update 001D3B64): left and right choose between
  Perfect Campaign (+F7 is 1, titleT_game1) and Challenges Entrance (+F7 is
  0, titleT_game2). The name is swapped at once.
- +A8 (word), the step: 2 the player chooses, 3 and 4 leaving for the game, 5
  the "Clear!", 6 and 8 the train moves on, 7 a life lost, 9 the goal, 10 and
  up game over.
- +34C (byte): not 0 just after a game, until its result is handled
  (00298C50). The step is 2 at that moment.
- +344 (byte): the stop the train is at, FF before the first. +345: which game
  of a stop with several.
- The page of the next game is titleT_game1, explainT, ruleT, aimT, practiceT
  and T_tempo. It is written (00226670) at the end of step 8, just before step
  2. Until then it holds the game just played.

## The shop (from the code and live, 2026-12-28)

- Scene kind 4EFD7C, number 52, update 00164714. +A8 the category: 0 items, 1
  music, 2 rhythm games. +A4 the step: 2 choosing a category, at the shelves
  5, 8 or 0B (by category). Seen live: rhythm games.
- The money that counts: coins for items and music, Flow Balls for games (the
  update shows one counter or the other as it opens a category, 0025816C).
- +AC, +B0, +B4: the shelves of each category. There +18 is the shelf and +1C
  the place on it, both from 0. Seen live: both 0 at shelf 1 of 6, first game.
  +20 points to the shelf itself, whose +0C is how many things it holds (3 live).
- A move (001E72C0) changes the place, name and price at once. While the
  shelves slide, the name's screen is off, but the shelf's number (coutT) is
  already the new one.
- Code group 4 kind 2 in a text means "no text": it is all there is in
  money_unit and coin_unit. So "You want to buy Bouncy Road for 5 ?" is what
  the game itself shows; no picture is left out.

## Where the cursor is (from the code, 2026-12-28)

Read by `src/game/cursor.py`, the museum by `museum.py`. All count from 0, in the scene object unless it says otherwise. All checked live.

- Game list 4F2B20: +1E8 the rows. There +218 how many, +21C which, +204 a list of pointers to them. In a row: +0C its kind, +124 how many places, +128 which. In a row of kind 1, +11C is a list with the order, and +128 is a number in that list (00166B60, 00253C50, 001679A4).
- Tower 4EFD10: +F8 the floor, 0 the lowest, five floors (002590E0).
- Café 4F05E4: +D4 the counter, 0 to 4 from the left. +D8 its left or right half, only at counters 1 and 4. The right half of 4 needs byte +2D98 of the file played (001929EC, 0038B8A0).
- Museum 4F0728: +AC the step (1 choosing), +B0 the row, +BC the place in it. The rows are at 4C920C, 1C hex bytes each, first how many games (00198094).
- Badges 4F0124: +104 the column, +108 the row. 543F5C holds how many of each: 5 and 4 (001811D4).
- Mascots 4F06BC: +100 the column, +104 the row. 5482E0: 5 and 4 (0019692C).
- Memories 4F0268: +B0, three of them (001829C4).
- Challenge Land 4F1DAC: +F4 the step (3 at the entrance), +F7 0 the challenges (right), 1 the Perfect Campaign (left).
- Its wheel of challenges: +310 the wheel. There +24 the world, +14 + 4 per world the place in it, +26 on a byte per challenge number: is it open. The wheel passes by closed ones (003634E8, 003633EC, 00204874). The challenges of each world: the object at [54F048], +7B28 + 4 per world how many (10, 15 and 15 live), +7B34 + 28 hex per world their numbers. The same object holds the 40 challenges, 314 hex each: +9 the label of the name, +49 of the description (both in treasure.msbt, the text itself and no pointer), +89 1 if it is Super Hard (00232F80, 00228658, 00228638; the same in two recorded memories). The worlds' names: labels at 54CB78. In a file: +319F a byte per challenge, 1 once it is cleared (0036B52C sets it, 0024B188 reads it for the picture icon_c_clear; from the code). Left, right, up and down change the numbers at the press (003634E8, 00204CC0).
- The steps with the wheel (+F4): 21 coming in, 22 choosing, 25 to 28 the question to pay, 29 going, 2A on the sign of the chosen challenge.

## The words of the game list and the towers (from the code, 2026-12-28; checked on a copy of the list and in a recording)

Read by `src/game/places.py`. 00229E94 writes the list's page every frame from the cursor, 00258EF4 a tower's.

- Both cursors of the list change at the press, before the slide: the place by 00166B60, 00253C50 or 001679A4, the row by 00253ED8. A tower's floor too (002590E0).
- The rows' +22C, what the list is doing: 1 in hand, 2 and 3 to another land, 4 and 5 to another place, 6 chosen, 8 to the sign to the other world, 9 at it, 10 back from it.
- Scene +1F4: the world, 0 earth, 1 heaven. In a row: +114 pointers to its places, +12C and +130 where its state is in the file: +2C34 + 10 hex per world + the row. 0: can't go there. Below 4: only the name shows. From 4 on: open.
- What A may enter: place table +14. Games and gates always (0037AB9C, 0037ABC8), a tower when its byte at +2C74 of the file isn't 0 (0037ABD0, 002538E4). Otherwise the refusal sound, and the list stays at step 1.
- In a place: +108 its kind (0 game, 1 tower, 2 gate), +10C its number.
- Tables of labels (texts in game_info.msbt). Games 52B498, 34 hex each: +14 name, +18 description, +32 0 if it has no practice. Gate trials 52E488, 24 hex each: +10 name, +14 description, +18 how hard, +20 the cost. The gates' four games 52E6C8. Towers 52E708, C hex each. Lands 52EF80, 200 hex per world, 20 hex per row.
- In a file: +2234 two bytes per game, the high score times a hundred (FFFF: none). +2C84 a byte per gate trial, from 2 on it is free.
- In a file: +2434 eight marks of two bytes per game (00258558). The Skill Star's is number [[0054F034] + 5] (7), and it is won from [0054D2D0] (9000) on (00255364). Karate Man won: 10000. The game's word for it: epilogue_commonD_sub_star_T in layout.msbt.
- The sign to the other world: its name map_cursor_to_sky or map_cursor_to_ground (map.msbt), its description warp_info_gr or warp_info_sk. No land shows there.
- Numbers in a text are codes of group 1, filled in by 0029C4DC: kind E the high score, 17 the gate's cost.

## The words of the other menus (from the code and live, 2026-12-28)

Read by `src/game/cafe.py`, `shop.py`, `museum.py` and `collection.py`. In all of them the cursor changes at the press.

- Café (update 001929EC, names 00243254, coffee.msbt). +DC the step (D hex: the player moves), +EC counts down to a talk, +E4 counts up from coming in (no press before 6), +111 who is at the bar (up to 6 a customer). The step stays D while the curator talks: then there is a talk box at [0054D044]. Before that box opens and after it closes, one of the animations 12 to 15 hex of the screen at +A4 is on (its +14): no press is taken then either (002444EC). The first visit begins with such a talk. +D8 keeps the half of the counter before at one without halves. +12C picked turnips still to be added, one every 0.15 s.
- Café, in the file played: +2D99, +2D95 and +2D96 say if the darts, the goat and the shop are open. +3011 turnips to pick.
- Shop, rhythm games: 54C528 three numbers per shelf. 5296E4, C hex each: +4 the game's number, +8 the price. Their states are at +2FFC of the file.
- Shop, items and music: the shelves are the museum's rows. Items 528CC4, 18 hex per game: +4 the label of the name (bonus.msbt), +10 the price, +14 the number of its music. Music 5297BC, 18 hex each: +14 the price. States at +2DF8 (items) and +2EFC (music) of the file.
- Shop, a state: 0 "???", 1 and 2 for sale, 3 and up sold out (0018C294). A bought game went from 2 to 3. Neither "???" nor a sold one shows a price.
- Museum (update 00198094, names 00241FC8). +AC the step: 1 choosing, 2 to 5 a game's page, 6 and 8 leaving. Coming to a shorter row, +BC is put right only after the slide.
- Museum, a game's page (step 4, written by 0024166C): +C0 the choice, three or four (00240FB4: paper, a gate's second paper, music, epilogue, Play Game; only those there are). +A4 the page: +38C which it wrote (0 paper, 1 music, 2 epilogue, 3 Play Game), +38F a gate's second paper, +10, +14 and +C what the first three open. Of those, animation 0 at its end is open, 1 closed (00241148, 00241268). In the open epilogue (page +C): +78 the card in front, +79 the highest the player has: 0 Try Again, 1 OK, 2 Superb. It doesn't go round.
- Feeding the goat (scene 4F10E8, update 001B0F88): +FC the step (2 playing), +164 turnips left, normal, silver, gold, then the coins, 4 bytes each, +17C the kind chosen, +1A4 the level, [+1A0]+1C the experience, [+198]+4 the launcher (0 and 1 no turnip on it, 3 ready, 4 pulled). +17E if coins can be used, +190 Turnip Fever (0 none). [+14C]+C the turnip on the launcher (0 normal, 1 silver, 2 gold). [+1A0]+20 points still being added, [[+1A0]+8]+60 how full the gauge is. Pull the Circle Pad down and let go to launch; Left and Right change the kind. A coin gives 10% gold, 40% silver, else normal; a normal turnip 20 points, silver and gold 40 (parameters at 549750). A gold one that is eaten starts the draw for the fever. Seen live 2026-12-30.
- Museum, a row (4C920C): +4 two bytes per game, +10 the label of its name, +14 its world and +18 its land. The numbers 68 to 6B hex are the gates' four games. A game shows its name from state 2 on, a gate when the state of its land is 5 or more.
- Badges: +100 (on) and +101 (off) while the player chooses. 4C747C the number per place. In the file +2DCC a byte each: 0 hidden, 1 how to get it (labels at 52B06C), from 2 on won (52B01C).
- Mascots: +FC and +FD the same. 4C8BA0 the numbers, file +2DE0: 0 hidden, else names 52B0BC and descriptions 52B10C.
- Memories: +B4 and +B5 the same, +B6 a byte per film: is it open. Names 548304, descriptions 548310 (coffee.msbt).
- Challenge Land's entrance: the box of the name is written at the press.
- Challenge Train: [54F028] +108 a byte per stop, how many games it has (00226E80).

## The Café's counters (from the code, 2026-12-28)

- Filled by 00335760 and 00244928, by the game's own labels: info_coinT_00 and
  info_coinT_02 coins (coffee_money), info_coinT_01 Flow Balls
  (coffee_coin_num), info_goatT_00 the goat's level (coffee_goat_lv),
  info_goatT_01, 02 and 03 normal, silver and gold turnips
  (coffee_goat_food_num_normal, _silver, _gold).

## The talk box (from the code, Ghidra 2026-11-28; seen live 2026-12-28)

- Reading a line: at the end of step 2 the game writes the whole line, goes
  to step 3 and adds one to +48. When +4C is 1 the box types: it is emptied,
  and the next frame (6 to 16 ms) the whole line is back with a code that
  hides what isn't typed yet, +58 being 1 by then. So the line is there from
  its first letter: step 3 or 4, not paused, and +4C not 1 or +58 over 0.
- Between two lines (step 2) the box is empty for 0.15 to 0.2 s.
- A while a line is typed sets +58 to 999: all of it shows.
- The practice of a rhythm game uses this box as well, but its script writes
  the lines itself: +5A is 1 and the step stays 1 (rvlGoma_tutorial_a, in the
  recording "2026-11-27 score"). `talk.boxes` leaves those to the general
  reader.
- Boxes seen: T_window (story), masterT (Café), talkT (Challenge Land),
  campaignT (the notice). The speaker is in T_name on the same screen.
- The name is right when the line is ready. The command for the speaker runs
  as the whole line is written, at +58 = 0 (live, state 97). For another
  speaker the story screen (kind 4F3B60, update 002AB630) first slides the
  picture, writes the name when that ends (00223408), and doesn't run the
  talk box until the slide is over, so +58 stays 0. Then the line starts at
  once, while the name fades in over ten frames (animation change_after of
  map_common: N_name_act from 0 to 255). For a speaker without a name
  N_name_act is off. From the code; a change of
  speaker was only seen in the recording "2026-11-27 score". On that screen
  +50 is the talk box and +54 the speaker's number (names at 0052AFBC).

- [0054D044]: the talk box last started (set by 003577F4, which starts a
  talk). Its update is 00357A50; 003572CC types the line out.
- Started by 002593B8(holder, part, label): the opening scene (00292A70)
  calls it with "map_gr_opening" and waits for the box's +4 = 0 and +5 = 6.
- +04 step: 1 opening, 2 next line coming, 3 line shown (A goes to 4),
  4 waiting for A to be let go (then: last line? close through vtable +14,
  else step 2), 6 closing, 0 done, 7 a talk choice. +05 the step last poll.
- +08 the text box it types into (its maker 00242E3C stores it there, for
  all six places that make one): T_window for story talks, campaignT for
  the Perfect Campaign notice (seen live 2026-12-06).
- The Perfect Campaign notice ("Right now, Challenge Land is hosting the
  Perfect Campaign, ...!", talk map_campaign2, started by 0025A36C) is such
  a talk in a box of its own, campaignT, in the screen made by 001E6A34
  (kind 4F2518, the talk at its +50). Meanwhile a tower's +FC is 101 (an
  event playing). Save state 91 holds it on screen (Barbershop Tower).
- +18 the talk's label (map_stage_gr00_intro...); lines are label_00,
  label_01... (counted by 0022564C, up to 100). +3C, +40 which message file.
- +44 number of lines, +48 lines shown so far (goes up as each line comes:
  in step 3, line +48 minus 1 is on screen).
- +58 letters typed so far; +5A paused (no update).
- Cutscene talks (labels map_demo_..., the endings and their credits): run
  by a Tickflow script (the label is in the script data, 00406084), lines in
  time without A. Ending the box there (lines shown = all, step 4) crashed
  the game (Lush ending, 2026-11-28), so the mod doesn't skip them that way.
- The endings' scripts (from the code; their list at 00342970, scenes 56 hex
  on, handler 00342610): 406020 Lush Tower (103: the talk box, 0 start, 1
  hold, 2 next line; 104 the credits' texts; then a loop waiting on 101<1>,
  the fade 7C 7,1,A0 at 004062A4, return), 4062BC the last ending (staff
  credits after Songbird Tower, same loop, return at 00406788; right behind
  it, at 0040678C, is the script that calls Lush Tower's and then its letter). Nothing saved on the way. The
  mod's skip sends the script to the fade / the return (ENDINGS).
  Decompiled in extracted/tickompiler/ending.
- The picture after the last talk of the story (scene 4E, kind of runner
  4FB7E8): 40AF54, "...And that's how Heaven World got its prince back.",
  music 010000F7, a loop waiting on 103<1> ("The End" shows), at 0040AFA0 on to
  the narrator's goodbye (narration_TED) with a song of its own, the fade 7C 7,0,60 at 0040AFF4, that song's stop (48, 47), and on to
  the game records.
- The game records (scene 4D, "Game Records", kind of runner 4FA65C): 406BB0,
  after the last ending: every game with how often it was played, a loop
  waiting on 105, the fade 7C 7,0,C0 at 00406C90, return at 00406CAC; then
  the title (406CB0).
- To reach these for a test: start Play Intro from the Café, then clear
  its runner's places to go back to and set its script to a loading script:
  405D14 Lush Tower's ending, 405D8C the last, 40692C the game records.
  From test state 90 (the drum lesson, which runs such a script) it works
  without the Café. The runner's address changes in the first seconds after
  loading: look it up and write to it in one go (`dev py --file`).
- How far the story is: a byte at +2CFC of the file (00259270; 12 with all
  done). 001F18A8 starts the story's talks by it as the map comes in: at 10,
  in the Heaven World's last row, with Mamarin Palace cleared, Tibby's talk
  with his mother (map_stage_skTED_endA). Before that 30 frames of fade end
  the map's music (00256A2C). To see it again: write 10 there, go into the
  Café and out.
- Talk choice (step 7): +FC number of answers, +104 the choice box (its +48
  the cursor), +108 the answer taken (99 cancel).
- Buttons: [0054EFC8] + 4, then +4 held, +8 pressed this frame (1 A, 2 B, 8 Start or Select (one bit; seen live),
  40 up, 80 down), +10 repeat.
- Commands inside a line (code group 2, run by 0029BEA4 as the line is
  typed): kind 0 go on with another talk, 1 a talk choice, 2 a branch, 3 and
  4 the speaker's face and pose, 5 pay coins, 6 and 7 flags on the map
  scene, 8 the towers of the row wake up (001F4798, animations only; just in
  Tibby's talk with his mother, line 33), 9 a notice (Café, Challenge Land open). Group 3
  (0029BD78 and the typing): 1 box style, 2 a pause, 3 the speaker's voice
  (002259E4 sets the box's +50 from a list at 00225AEC: SE_MAP_VOICE_TEBIRI,
  _BEE, _BIRD_ANGRY, _GATE_ALL...), 4 starts or stops the talk's music
  (002AB8E0, 002AB960; the list is at 0054D030 + 2C, filled while the game
  runs: 0 STRM_KAIWA_1, 1 and 2 KAIWA_MAMA, 3, 4, 6 KAIWA_2 to 4, 5 none
  (stop), 7 SE_MAP_TALK_ENV_CLOUDY_SKY, 8 SE_MAP_TALK_MAMA_PUHA, 9
  STRM_KAIWA_GATE, 10 STRM_AISATU, 11 SE_KETTEI_SMALL; read live
  2026-11-28). Sound names: the string table and name tree of
  sound/ctr_tengoku.bcsar (sections 2000, then 2400 and 2401).
- The lock after an All Clear ("I'll open the lock now"): not in the line.
  The map's event code (00166E24) waits for the talk to end, then plays
  map_keyBreak01 itself.
- The mod's skip (screens/skip.py): in step 3, all lines count as shown and
  the step goes to 4, so the game closes the talk itself. With a line ahead
  that has a group 2 command other than 3 and 4, +48 goes to that line's
  number instead: the game brings that line at once. Commands run as a line
  is written (end of step 2), so none is lost on the line that was left. A line
  with a choice goes from step 2 to 7, not 3, and is typed there.

## Tickflow, the game's scripts (2026-11-28)

- Read with the community's Tickompiler (docs/resources.md; in
  extracted/tickompiler, not in git): `java --add-opens
  java.base/java.lang=ALL-UNNAMED -jar tickompiler.jar g -d ../code.bin
  ADDRESS out.bin` reads one script. Its list of game scripts (extract)
  stops at ntrShooting on our version: the US tables match at 0052B498
  (games) and 0052E488 (gates), but not everything else.
- An instruction: one word (number in the low 10 bits, how many words of
  arguments in the next 4, a variant above), then the arguments.
- The drum lesson (scene 4F): its parts are listed at 00337F68: 406ECC
  (unused), 406ED0 (first time: the lesson, then the narration), 406EE8
  (replays: the lesson, then the Café), 406F1C, 406F50 (the lesson itself,
  shared). The lesson ends with a return at 004080E0 (word 464 of it); it
  sets nothing on the way (texts, drums, the star).
- All runners at work are in the manager's list, [[0054F024]+74] on ("Sick Beats"),
  the drum lesson's and the endings' too (seen live 2026-12-30).
- A script runner (kind 004F9EA0, or 004FA5AC in the endings: the same layout,
  seen live 2026-11-28; in the heap; confirmed live in "Play
  Intro"): +0C the script it runs now, +14 its position in words; +68 on,
  8 bytes each, the places to go back to (script, position after the
  call). In the lesson's first text: now 004CC284 (a helper waiting for the
  text) at 3, going back to 406F50 at 2C, then 406ED0 at 2. Writing 464
  into the lesson's place ended the lesson on the next A (2026-11-28).
  A replay (Play Intro) is told from the first time by the scene before it:
  the Café, not the file menu (the mod skips only the first time).

## Sick Beats (scene 40 hex; from the code, 2026-11-28)

- Confirmed live (first try): the scene kind, the viruses, their steps
  changing. But the dash (below) is not the cue the player goes by.
- The cue is the laugh, a beat before each press: command 103 (003565F8)
  sets the virus's picture to VirusUp0/1/2 (by colour; animations 3, 4, 5
  in the order of cellanim/agbVirus_v0, virus.bccad; 3, 4 and 5 confirmed
  live with the beep, 2026-11-28, as were VirusMove0 to 2 as 0 to 2), tells the input code which direction (place 1 right,
  2 up, 3 left, 4 down, at that moment), and plays SE_AGB_VIRUS_USHISHI
  (01000B43) in the middle. A hit (00206C20) takes one off +18 (the hits
  left: blue 1, pink 2, black 3) and moves +1C on by one.
- A picture: +0C which animation file, +0E the animation playing (u16, set
  by 002895E0 by name), +6C and +70 its place on screen.
- The script (from 003BDE90, the Tickflow commands with 28<40>): a blue
  virus is 100, 101 0, two beats, 102, two beats, then 103 30 (the press a
  beat later), a beat, 104, a beat, 105, and again.

- Scene kind 004F1974 (its vtable holds the scene's own code, 001C41FC to
  001C5294). Its Tickflow commands (100 to 10C, docs/resources.md) are
  handled by 003567B0, in a script runner of kind 004FAE5C whose +108 is
  the scene and +10C the virus being set up.
- The scene: +A4 on, 8 pointers, one per virus (00206D80). A virus: +04 its
  picture, +18 its colour (0 blue, 1 pink, 2 black; below -3B (hex): free,
  taken by 001C3FAC), +1C its step: 0, then 1 in the pipe (command 101,
  00356564), then one step per dash (command 102, 00206828): 2 right, 3
  up, 4 left, 5 down (the picture moves that way), 6 it goes in
  (SE_AGB_VIRUS_IN).
- Each dash plays SE_AGB_VIRUS_DASH (01000B3F) with 002860FC(player, sound,
  handle), the game's usual way to play a sound, with no left/right: the
  sound is in the middle whatever the step. The laugh too; the mod turns it.
- The laugh is a sequence in sound file 54 (hex; group GROUP_AGB_VIRUS, all
  the sounds of this game), at 77C in its data (data at +48 of the file). It
  goes to one of two versions by chance, at 79E and 7B4, 16 (hex) bytes each:
  C7 00, 81 07 (instrument 7), 3B or 39 (the note) 64 (how loud) 18 (how
  long), then waits (80 06) with moves to a side (C0 28, C0 58, C0 40; 0
  left, 40 middle, 7F right), FF the end. No other sound uses it. The game
  reads it from memory when the laugh starts. Turning the sound itself once it
  plays is a frame late: heard as a jump from the middle.
- The endless scripts (phrases from 003C16B4 on, virus scripts from 003BE0FC)
  start a virus while another is still there, and each laughs every 2 beats.
  With every virus hit, only right and up ever laugh together (worked out from
  the scripts, taking numbers 56 to 5F in their calls as the ten virus scripts
  in order). A missed virus stays longer, so then other pairs come too, four
  at once at the very most. So the mod writes a score with four turns, 7CA to 80D in the
  file: a variable counts the laughs, and each takes the side and half steps
  of its number. Seen live 2026-12-29: two laughs at once on two tracks, left
  with right and up with down.
- The score language (00388284, 00387D14): F0, a command, a variable, 2
  bytes. 80 set, 81 add, 87 and, 90 is equal; A2 before a command: only if
  so; A0: the last number by chance between two; C0 side, C3 half steps, C4
  bend (80: two half steps down). Variables 16 to 31 are shared by all
  scores, at 005B66C0, 2 bytes each. 29 is only used by See-Saw. 20 (hex) on
  belong to the track, FFFF at its start.
- A track of a score, in linear memory: +20 where it reads, +99 the side
  (0 the middle), +A5 the bend, +F4 the half steps.
- Which virus laughs next: every virus has its own runner. [[0054F024]+74] is
  the last runner, and +04 in each points to the one before it, 0 in the
  first (the game follows them so, 0028BB54); +08 to the one after it. A
  script is past command 103 a moment before the game reads the score: a side
  written right then is heard in the laugh that starts (worked out from the
  log). In a runner +0C the script, +14 the position in words, +18 (float) the
  ticks it still waits, counting down (30 hex a beat), +10C (u16) which virus.
  The wait before command 103 is two beats for a new virus and one after a
  press; the virus is at its next place about 0.4 s before the laugh (seen
  live, also with two at once).
- Sound numbers: the sound archive's name tree (sound/ctr_tengoku.bcsar,
  section 2401): leaves give string number and item number (01 sounds, 02
  wave sets, 03 banks, 06 groups).

## Charging Chicken (from the code, 2027-01-01; not seen live)

- Scene kind 4F2A24, update 001ED938, its Tickflow commands 00165744.
- +644 the step: 2 waits for the button, 3 charging (001EF75C), 4 on let go.
- +645 the blocks of the road, four for each beat. +648 how long the button is
  held, +64C how long is right: floats, 48 a beat.
- The timer is a picture, "number", at +2B8: the beats less the whole beats
  held (001EDAC0), from the press until a beat after zero. Its size (+5C) goes
  to 0 where the player has to count alone. +800: 0 when it doesn't show at all.
- Let go: step 4, and +648 stays as it was (001EFB08). Too early to drive: step 9
  and +648 is 0 again.
- The music: [0054F024] + 10C the ticks each frame, +110 all of them so far
  (00116880), floats. The charge grows by +10C too.
- Flow Balls in a file: +2DC6, two bytes (00257AFC), after the coins at +2DC4.

## Touch buttons (from the code, confirmed by hand 2026-11-28)

- The touch: [0054EFC8] + 8 (the input object's second part): +18 and +24
  the finger's place (two copies, +69 picks one), +68 finger down, +69 and
  +0C let go. Screens pass it to their buttons each frame (00255808 on the
  game list: x minus 160, 120 minus y; -9999 when no touch counts).
- A touch button (0017B6CC; the game list's icons are kind 004F14B4, made by
  00255418): +0C its picture (pane), +1C its looks, +20 its sounds, +24
  switched on, +28/+2C where the finger went down, +30 state (0 idle, 1
  finger down, 2 slid off, 3 tapped), +31 the state before this frame. Its
  update is 001BBFB0 (finger down, let go). From 3 back to 0 once its pressed
  look has played, at once without one. "Just tapped" 001FFDE0, "tap
  finished" 0024AB7C (+31 is 3, +30 not).
- The game list (001F26EC): the Café icon (lower screen +64) finished:
  step 6 (the Café); Challenge Land (+68): step 7; only while +20C is -1 and
  the map is in hand. Lower screens: scene +234 (drawn now) and +238.
- The map (screen at the list's scene +23C, map_stage_mapDR in map_common; read
  by `src/game/world_map.py`): a picture without texts. Beside it a touch wheel
  (screen at +240, map_drum) with the names of the lands around this one, T_bar_00
  to 06; turning it does what Up and Down do, and those work with the map open. Its button is at +4C in
  the screen at scene +230; its words are map_btn_open and map_btn_close. The
  picture's animations: 1 icon_pos (the player's figure), 2 stage_step (how far
  it is drawn), 3 map_in and 4 map_out (3 on: open). +48 the world, +4C the row
  of the land, +50 on the way to the other world (0022B654). stage_step's frame
  (0022CA70): 0 to 9 the highest open land on earth, the clouds above it still
  there; 10 the rainbow too; 11 to 15 heaven's five lands, the palace dark at
  14; 16 all golden.
- A tap by the mod: +30 set to 3. Tried by hand on the Café icon: the
  scene's +20C began its countdown with +210 = 6 and the Café opened.
- Screens built from their layout (the Café's pages) keep their buttons in a
  list: screen +48 the first, each button +04 the next; button +10 its
  picture (pane named btn_..., with its words), +0C the touch area. The
  Café (scene 004F05E4), seen live 2026-11-28: page kinds 004F9D60 (its
  own icons: +70 manual, +74 English, +78 Japanese, +7C the one shown),
  004F9DA8 (the Settings / Close icon), 004F9DCC (the settings: Play
  Intro, Return to Title, timing, play log, StreetPass, control type),
  004F9E14 (one setting's page: back, and its two choices). All are drawn
  all the time; a page that isn't open has its touch areas shrunk to
  nothing (layers.in_view), or, once it has been open, is faded out with its
  touch areas left in place (layers.shows on the button's picture). Pages behind the one open are ignored: the
  voice icon tapped while the settings were open did nothing.
- Tapped by hand: the voice icon (switched to Japanese), the settings icon
  (the settings opened).
- A button's sounds (001BBFB0, its update(button, finger down, let go)):
  +20 points to two sound numbers, [0] on finger down (state 0 to 1), [1]
  on let go over it (1 to 3); FFFFFFFF none. The mod's tap (straight to 3)
  skips both. Only the screen's own sound plays (the game list's icons).
  The area check (00238B58) uses the touch place the screen passes in
  (-9999 when no finger), so a finger can't be faked in the button alone.
- The touch object [[0054EFC8]+8] is rewritten every frame from the
  emulator's input: a place written there was gone within 50 ms (tried
  2026-11-28, game running). No fake finger through memory.
- The sound player [0054EFE8] (kind 4F14D8; play: 002860FC(player, sound,
  handle), with a delay in s0) keeps 32 waiting sounds at +D4, 34 (hex)
  bytes each: +00 in use, +04 sound, +20 delay (below 0, counted up by the
  player's +760 each frame), +24 handle (0: the player's own). 001158C0 goes
  through them every frame, plays those at 0 or more and puts the defaults
  back. So a sound number and "in use" in a free place play a sound of the
  game's on the next frame: `src/game/sound.py` (from the code, 2026-12-29;
  free places seen live with the defaults in them).
- The Café's buttons have a let-go sound of their own (00343358, 00360424,
  00332EB4, 00336BC8): SE_KETTEI_SMALL (010002C6), SE_KETTEI_MIDDLE (C5) or
  SE_CANCEL_BIG (C7), the sounds of A and B in the menus. On finger down
  SE_SKIP_ON (B8). The game list's icons have none for letting go: the list
  plays one itself.

## Sounds that play (from the code, seen live 2026-12-29)

- [[0054EFE8]+5C] is the sound library (kind 004F8420); its +20 points to 64
  sounds (kind 004F8570), 2D8 (hex) bytes each, one after another, always
  there. +B0 the sound number (FFFFFFFF once it ended), +B8 volume, +CC side
  (-1 left to 1 right), +D0 pitch (1 as it is). A sound that starts gets
  0 and 1 there again (0020E2C8).
- The game changes them with 0027BA08(player, which, .., handle), value in
  s0: 0 volume, 1 pitch, 2 side. The Tickflow commands 41 to 44 use it. A
  waiting sound ("Touch buttons") has them too: +14 pitch, +18 side.
- Seen live: SE_KETTEI_SMALL put in the waiting list with side -1 and 1
  played with -1 and 1 at +CC.

## Samples in a group file (from the game file, 2027-01-01)

- A sound effect's name leads to a short score, that to a bank, and the bank to
  a sample in a wave archive. The archives are in sound/group/*.bcgrp.
  `src/game/samples.py` takes one sample out, by group, archive and number.
- GROUP_COMMON_VOICE_EN, archive 1373, the same in both versions: 0 to 3 the
  practice woman's "one" to "four" (SE_WOMAN_COUNT1_EN to 4), 4 and 5 a high and
  a low "hai". SE_WOMAN_HAI_EN picks one of those two at random.
- The versus game counts with the same recordings (SE_VS_EN_COUNT), the first
  and third a semitone higher.

## Sound files (seen live 2026-12-29)

- [[0054EFE8]+6C]: how many sound files there are (88E hex), then a pointer
  to each by its number in the sound archive, 0 while it isn't loaded. The
  game loads a rhythm game's files again each time it starts.

## The results after a game (confirmed, recording "2026-11-27 score")

- One scene, number 4A (kind 4F0794), from the first comment to the closing
  line ("Let's roll!"), after a remix too.
- The score is kept in hundredths and shown without its decimals: 9362 is
  93, 9190 is 91 (the user heard 91: dropped, not rounded).
- Screen kind 4FA068 counts it up: +DC the number shown (FFFFFFFF before),
  +E0 the score, +E4 6000 (the gauge's 60 line, guess). Done when +DC = +E0.
- The game's own copy: [0054F008] + 36 (u16, FFFF outside the results), +38
  the coins earned, +30 a counter of games played, +34 (byte) maybe the game.
- The score is digit pictures in the layouts (epilogue_common: P_figure_0..3
  by T_hiscore; coin_score_00..07 by coin_scoreT); the rank (Try again, OK,
  Superb) is a picture too: the user tells it by ear, so not said.
- "High Score" (T_hiscore) shows only after a new record (Karate Man, 94
  against 95: not shown; log 2026-11-27). Without it the mod says the game's
  word "Score" first: layout.msbt museumU_paper_scoreT (Score, Punktzahl,
  Punteggio, Puntuación). Not coin_scoreT: in German that one says "Münzen".
- A screen object can be rebuilt at the same address with new panes (the
  results, second game): a remembered pane is checked for its name first
  (panes.named), or garbage pointers are followed.

## Texts and coins

- Coins: text box moneyT (screen kind 4F0458; seen 6, then 12 after a game).
  That screen counts them up or down one by one (0018DA6C): +50 the number
  shown, +54 how many are still to be counted, below 0 when paying. The same
  for the Flow Balls (noriT) at +60 and +64. Done when that is 0.
- After a game the coins fall one by one (00338CA8, screen kind 4FA044, at +A8
  of the results scene; from the code): +160 how many, +98 their panes, 4 bytes
  each. Bit 0 of a pane's +44 goes off as the coin lands, and then 1 is added to
  the counter above. That is 0 again between two coins.
  The game list: titleT_game1 name, explainT_game, record_scoreT, stageT.
  Dialogue: T_name (who), T_window (the line, typed).
- In a text: 0E, group, kind, size in bytes, then that many bytes is a code
  (they hold zeros); 0F, group, kind ends one. Group 0 kind 3 colour, group 3
  kind 2 a pause in typing. E000-F8FF: button pictures, from
  Nintendo's own font for the 3DS. E000 A, E073 HOME: seen. E079 the control pad
  with Up lit: its picture is in the game's font FotSura24px. E006 the control pad,
  E07A Down, E07B Left, E07C Right, E042 the A of a Wii remote: from 3dbrew's
  "System Font" page, and they fit the sentences in every language.
- The language: no name of it was found in memory; `src/game/language.py` looks
  for one text from the game file.

## The game file

- Text: /EU{EN,FR,GE,IT,SP}message/pajama.zlib: 4 bytes of size, zlib, SARC
  archive of MSBT files, UTF-16. 5715 texts in each language, same order.

## StreetPass Terrace (live, 2026-12-31)

- Scene 58 hex, kind 4F2B8C, reached from the Café. No StreetPass is needed:
  the game has 15 people of its own (Dieter and Boondog came first).
- +B0 what goes on: 1 the question and the first message, 2 the list, 3 the
  duel. +A8 the list, +AC the duel.
- The list: +2140 the place, +2164 and +2168 begin and end of all shown (a
  pointer each). +44 and +48 the real people (A0 hex each, name at +80, none
  seen). +1FA4 the game's own (18 hex each): +0C the Flow, +0E the favorite
  game, +0F the number, +10 a 2 while there is a chest, 1 once beaten, +14 a 1
  for "NEW" (the pictures new_02 and, for the chest, muscleU_present_07; the chosen one is
  always row 02).
- On a move the place changes first, the words within the same frame.
- The question before it ("Activate StreetPass for this software?") is the
  game's shared message box with two buttons: animation 2 on is the first
  button chosen, 5 the second (002B2890, read by the game at 002B2FEC).
- The duel is a script. To see the reward quickly: once "Ready?" comes, send
  the second runner to 408E30 (the player wins).

## StreetPass reward (from the code, 2026-11-28; seen live, 2026-12-31)

- "You got a reward!" after a won duel: two numbers (T_value00, T_value01),
  each after a picture and "×". The picture is one of four (the layout's
  pattern_icon animation, muscleDuel layout): frame 0 coin, 1 copper
  turnip, 2 gold turnip, 3 silver turnip. The game has no names for them.
- Set up by 001743C0(screen, reward): reward +4 and +5 the two types (-1:
  none), +8 and +C the counts. Type 0 copper (frame 1), 1 silver (3), 2
  gold (2), 3 coins (0). Its caller 0016EED0 adds them: types 0-2 to the
  turnips (00253430, kind 0 normal, 1 silver, 2 gold), 3 to the coins
  (00258424). The reward itself is on the stack: only the screen's
  animations keep the picture. The screen object: +10 a list of its
  animations (00283294), 1 and 2 the icons. Function table near 004F5280.
- The frame is a float at +10 in the animation. The screen is kind 4F527C.

## Sounds playing (from the code, 2026-11-28)

- 0027BA08(player, what, value, handle) changes a sound (what: 0 volume, s0
  the volume, value the frames; 4 stop with a fade (00271820)). Handle 0:
  the player's own (+7C). For a sound playing, the sound object (handle
  +4): +B0 its number, volume slide +B8 from, +BC to, +C0 frames, +C4
  frames gone. 00276338(player, sound, handle) stops a sound.
- The endings' songs (play_sfx 010011C1, 010011C2 in Lush Tower's, 010011C3
  in the last) are never stopped by their script, and neither is the music
  under them.
- The music's handle: [[0054F024] + 100], set up like the player's own.
- A sound can end by itself: +9A 1 and +A4 the frames left; at 0 the game
  stops it (001304F4). The mod's skip writes that and a volume slide to 0
  (sound.stop_writes). Live, 2026-12-30: the handles are empty afterwards
  and the next songs play at full volume.
- The list of waiting sounds can't stop a song: each entry starts a sound on
  the handle first, which lets go of the song.

## Results per game (from the code, 2026-11-28; values read live)

- The save data: [0054D448] (from the code, 0024DB14). +7560 the file
  played (0-3); a file is 2C9 x 8 bytes. In a file, one byte per game
  (0 to 67 hex, the game list's number, e.g. 59 Karate Man): +1CB4 the
  result: 4 OK (icon_clear), 5 Superb (gold frame, icon_medal), 6 Perfect
  (platinum frame, icon_perfect); others no picture (seen: 0 and 1). Read
  by 002619C4; the icon is set up by 0024D6EC. The Rhythm Heaven Wiki
  ("Medal"): gold frame and medal = Superb, platinum and P = Perfect.
- "NEW" (icon_new) shows when +301C is 2, or +2DF8 or +2EFC is 3, or two
  more checks (0024D5E0, 0024D518). Live, +301C is 2 on nearly every game
  played: not understood. Not needed: the user doesn't want NEW said
  (2026-11-28; the game won't let you move past a new game anyway).
- The rating is said after the name on the game list (titleT_game1) and in
  a tower (titleT). A tower (scene 4EFD10; confirmed live in Lush Tower,
  2026-11-28): +A5 on, one byte per floor, the games' numbers (0F Spaceball,
  25 Dog Ninja, 34 Hole in One, 4A Sumo Brothers, 5E Lush Remix); +F8 the
  floor it stands on (0 Spaceball, Up: 1 Dog Ninja). The map's places
  (scene 4F2B20 +1E8: +204 list, +21C the one open; a place +114 its
  games, +124 how many, +128 the cursor, a game +10C its number) hold the
  lands' games; their towers hold other numbers.
- The rating after a game (layout epilogue_common): groups N_grading_hi,
  _ok, _ng are always on; the logo N_logo_hi / _ok / _ng shows only for the
  rating given (replay of "2026-11-27 score": N_logo_hi with 93 and 91).
  "But, just..." (T_but) is the game's own line before it.

## Animations (from the code and live, 2026-12-28)

- A screen object: +10 a pointer to its list of animations, +40 how many
  (00255E08; 00283294 gives one by number). An animation: +10 the frame
  (float), +14 (byte) is it on, +24 the speed (float, 0 once it has ended;
  it stays on and holds its last picture).
- "Go for Perfect!" (TextBox_00, made by 0034209C): animation 0 plays twice
  and hides the text's parent for 0.32 s each time; 1 takes it away and
  ends. The text's own flags don't change.
- The corner star (screen 4F3BA4): 0 star_non, 1 star_get, 2 star_miss, 3
  star_ready. 3 goes on when the chance starts, about half a second before
  the first pulse, and off when the star is got or missed (Frog Hop, live;
  Karate Man's recordings show the same three pulses). Its speed goes with
  the game's tempo.
- Steps for coming in: museum +AC 0; Café +DC 0 or 28 hex, then +E4 under 6;
  shop +A4 0 or 1. Challenge Land's +F4 is 3A hex for a few frames as it is
  left.

## Skill Star (from the code and live, Karate Man, 2026-11-28)

- The script's "star" command (0xAE, e.g. "star 0xC0" in Clap Trap) runs
  001E78D8 on the star manager [0054F018]: +10 goes from 7 (waiting) to 0-5,
  +14 a countdown (float) for the press. Live: +10 3, +14 162 counting down
  over 1.7 s, then +10 7 again and the corner star (screen 4F3BA4, pane
  P_star_00) pulses three times (got or missed). Its +4: the star screen
  (+38 on while a game runs). The star picture shows in the top-left corner
  the whole game (grows in at the start). Its animations (0054F07C):
  star_non, star_get, star_miss, star_ready.
- Not every game uses the countdown (2026-12-06): in Frog Hop the
  manager never leaves 7 (its whole first 64 bytes watched), yet the
  corner star pulses all the same. Ringside the same, by the user's ear.
  So the beep follows the picture: P_star_00 (on the manager's +4 screen)
  rests at scale 0.90 (its matrix's first float) and jumps to about 1.95
  as it pulses; in Karate Man that is the very poll the countdown ends.
  Save state 94 is Frog Hop's start. The game's code for Frog Hop's own way: not
  found (the star command 001E78D8 has one caller, the command handler
  0025C3A0).

## The map's towers (confirmed live, 2026-12-05)

- Screen object 4F4F34 (drawn on the map, scene 4F2B20): +70 is the tower
  cursor, 1 Machine Tower, 3 Donut Tower, 5 Songbird Tower (the text box
  towerT shows the name). Right at Songbird Tower does nothing: the cursor
  stays 5 and nothing is said. Recording "2026-12-05 map right right left
  left/scene.log": the first recording made by Claude alone, with the dev
  server (dev record scene, dev press).

## The US version (compared on 2026-12-30, tried live on 2026-12-31)

- CTR-P-BPJE. Of the 681,655 words of code only one differs besides addresses
  (00101190: 18A5, there 18A4). So offsets in objects are the same.
- Read-only data is at the same place up to the script 004062BC. That script is
  38 hex shorter there, so nearly all after it is 38 lower. From 00543F5C on
  (the badge grid, the pointers) they are F8 lower; the tables from 00521000
  on, before that, and 005B66C0 are not moved.
- The second page of code (00101000), by which the kit knows a 3DS game, is the
  same in both: the European mod would read the US game and speak nonsense. So
  the mod looks at 00101180 to 001011C0, which differs (`src/running.py`).
- For a test the progress of a European save fits: the save file from byte 8 on
  goes to [SAVE] + 10 hex. Write it into memory only, with the saves locked.
- Texts: one folder, USmessage, English, the same 5715 labels; 37 texts differ.
- Addresses in these docs are the European ones.
