# Memory map

Europe version (CTR-P-BPJP), Citra core. Each entry: confirmed live, from
code, or guess. Game addresses.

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
- +04 and +08 list links (guess), +0C parent (walked up to RootPane: seen).
- +20 position x, y (guess, floats). +44 flags: lowest bit visible (the cursor).
- +80 name, up to 24 bytes. Text box: +A4 pointer to its words, UTF-16 (seen).
- Hidden screens stay in memory (Pause! was there on the file menu): which
  ones really show is not known yet.
- File menu: T_file_top, T_name_00..03, T_nori_00..03 (Flow), T_button_00..02
  (Start, Change Mii, Delete).
- +44, three bytes: flags (lowest bit visible), own opacity, and a third
  that follows the parents' fading (seen: 12 hex while the menu faded out).
- File menu cursor (recording "2026-11-24 file menu"; pictures checked at
  slot 1 and slot 4, the other slots from the order of the presses):
  P_cursor_00..03, the one with the visible bit is the slot. Left on the
  first slot goes to the fourth. For a moment none may be visible.
- Group N_file: opacity FF on the file menu, 0 after B (fading out, then
  title screen). A pane whose parent has opacity 0 is not shown.
- Not solved: whole layouts stay "visible" when not shown (Pause!, the
  title's Press A, Start / Change Mii / Delete, all "visible" on both the
  file menu and the title screen). A layout object (kind 4F8104 at root
  pointer - 10 hex) has no flag that changed. So: who draws the layouts?
- Texts in the message file are labelled layout name + pane name
  (select_file_T_file_top).

## From the code (Ghidra, 2026-11-24; 9557 functions)

- 0054EFE4-0054F04C: pointers to 27 objects, probably the game's main systems
  (each starts with its own vtable, seen in two dumps; what each one is: not
  known).
- 0028A46C makes a screen object: vtable 4F43D4, +0C its Layout (made by
  0011C6B0, vtable 4F8104), and single-byte switches from +30 on (+30, +38,
  +39, +44, +45 start as 1). Which switch means "drawn": not known yet.
- 26 layouts in the heap: 5 are parts inside others, 21 belong to a screen object.
- Found live on the title screen (2026-11-24): 21 screen objects in the
  linear memory, 3 chained lists. +00 kind (vtable: each screen its own),
  +04 previous, +08 next, +0C layout (its +10 is the RootPane), +34 order
  (pause 3E6, message 1, system 64...), +38 to +3B one byte each.
  The lists' last objects are pointed at from the object at 0054EFFC
  (833F7E0 then) +F4, +FC, +100. Fixed pointers to some screens: 0052F3F4-
  0052F5AC (pause 0052F4F0). Title, file menu and title's bottom screen are
  held by one object (892ABB4, 892ABB8, 892ABBC then).
- Byte +38 of a screen object: drawn (confirmed live and in the drawing code,
  001C0A74, which goes through four lists: +F4, +F8, +FC, +100). +30: 1 top
  screen, 2 bottom. +3A: not known.
- Pane +48: its place on screen, 3x4 floats (x at +54, y at +64, middle of the
  screen is 0). +3C width and height. The pause menu is always "drawn" but
  shrunk to nothing or off screen while closed.
- Pause screen (kind 4F04C4; its code at 0018EE78, not seen live): +5C number
  of items, +60 cursor, +58 on what each item is.
- Pane names repeat between screens: look inside one screen's tree. Pane +10
  number of children, +14 list of children (links are at child +4).
  4F806C: a fifth kind, parts (the A icons).

## The current scene (confirmed live, 2026-11-24)

- [0054EFDC] + 4: pointer to the current scene object; its first word says
  which scene. 4F02D4: title screen and file menu.
- Title scene: +A4 byte, state: 0 title, 2 to the slots, 4 slots, 5 to the
  list, 6 list (Start / Change Mii / Delete), 3 back to the slots, 1 back to
  the title. +AC slot 0-3, +B0 list cursor 0-2. +B4 title screen object, +B8
  file menu, +BC title's bottom screen. Seen in "2026-11-24 states/watch.log".
- "2026-11-24 file menu" recordings lack the linear memory (kept in
  recordings/without linear memory); the second one's pictures are also older
  than their dumps.

- 26 layouts in the heap: 5 are parts inside others, 21 belong to a screen object.
- Found live on the title screen (2026-11-24): 21 screen objects in the
  linear memory, 3 chained lists. +00 kind (vtable: each screen its own),
  +04 previous, +08 next, +0C layout (its +10 is the RootPane), +34 order
  (pause 3E6, message 1, system 64...), +38 to +3B one byte each.
  The lists' last objects are pointed at from the object at 0054EFFC
  (833F7E0 then) +F4, +FC, +100. Fixed pointers to some screens: 0052F3F4-
  0052F5AC (pause 0052F4F0). Title, file menu and title's bottom screen are
  held by one object (892ABB4, 892ABB8, 892ABBC then).
- Guess, to check on other screens: drawn = byte +38 and byte +3A both 1.
  On the title: title, its bottom screen and the system layout (3119A100);
  file menu has +38 = 0; pause has +3A = 0. +3A alone or +38 alone don't fit.
- Scene kinds seen (recording "2026-11-24 game list"): 4F2B20 game list (+21C
  goes 5, 4, 1, 0 as it comes in; 0 ready, the name appears at 1; +220 frames
  since the last move), 4F1B90 after choosing a game (X play, A practice),
  4F22FC the tutorial / game.
- Game list screen 4F4EF0: +70 low byte, the selected game: 59 (hex) Karate
  Man, 05 Fillbots, 07 Air Rally.
- Pause cursor and items confirmed in the log (Continue, then Quit, 2026-11-24).

## Texts and coins

- Coins: text box moneyT (screen kind 4F0458; seen 6, then 12 after a game).
  The game list: titleT_game1 name, explainT_game, record_scoreT, stageT.
  Dialogue: T_name (who), T_window (the line, typed).
- In a text: 0E, group, kind, size in bytes, then that many bytes is a code
  (they hold zeros); 0F, group, kind ends one. Group 0 kind 3 colour, group 3
  kind 2 a pause in typing. E000-F8FF: button pictures (E000 A, E073 HOME seen).
- The language: no name of it was found in memory; `mod/game/language.py` looks
  for one text from the game file.

## The game file

- Text: /EU{EN,FR,GE,IT,SP}message/pajama.zlib: 4 bytes of size, zlib, SARC
  archive of MSBT files, UTF-16. 5715 texts in each language, same order.
