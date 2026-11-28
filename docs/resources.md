# Resources from the Megamix modding community

From the RH Modding Discord's list (the user, 2026-11-28):
https://rhmodding.github.io/resources-and-guides/

Read on 2026-11-28 (only the index pages and about 10 of the archive's pages
so far). Nothing there says which game version an ID or address is for:
check against our European version before using it.

## Most useful for us

- Documentation archive: https://rhmodding.github.io/rhm-docs-archive/
  About 100 pages, one per scene of the game (0x00 to 0x62), plus the
  common Tickflow commands ("Common WIP") and the sound list (play_sfx).
  - Tickflow is the game's script language: every rhythm game, and the
    story scenes, are scripts of it. A script sets the scene (command 0x28:
    which game or screen) and the mode (0x2B: practice, the real game,
    long or short, remixes). That is the way to know which game, and which
    part of it, is running: for descriptions of what happens on screen,
    and maybe sound cues.
  - Scene numbers (command 0x28), examples: 0x46 title screen, 0x47 game
    select (land), 0x48 game select (tower), 0x49 prologue, 0x4B opening,
    0x4F introduction ("Play Intro": the drum lesson), 0x51 Café, 0x53
    museum, 0x59 Challenge Land. The indexes page uses other numbers (asset
    names): don't mix the two.
  - Text boxes (commands 0x65 to 0x68) pick a message file by number:
    0 common, 1 game_info, 2 layout, 3 map, 4 coffee, 5 bonus, 6 treasure,
    7 agb, 8 ntr, 9 rvl, 0xA ctr, 0xB remix, 0xC to 0x10 the results. Our
    talk box takes such a number too (its +3C, +40).
  - Sounds: names for the sound numbers (play_sfx), the same ones we read
    from the sound archive.
  - No memory map, no code addresses, no file formats there (2026-11-28).
- RHM Modding Chart (internal data such as tempos and audio file names):
  https://docs.google.com/spreadsheets/d/1j-eAUBCojDQ8_qMJu83AK3MguMJpKu5go6_kYWWY5xY/edit
- Guide to the Tickflow Template (Tickflow's basic ideas):
  https://docs.google.com/document/d/1njBPpXbBdqtcXCZxIqeS7xSVlbWxOuBX9VLXWiDDRHY
- Tickompiler (turns Tickflow into the game's own form and back):
  https://github.com/rhmodding/Tickompiler
- Rupert Tools (Python tools for Megamix): https://github.com/rhmodding/rupert-tools

- Beginner's Modding Guide, section "How to Make Text Mods":
  https://docs.google.com/document/d/1FvCB0bL-Zt17wuOThXy-P8lObFSMogl_kftN87PyLaI/edit
  (read as text: the same address with /export?format=txt instead of /edit).
  Editing the texts: the message file (US: USmessage/pajama.zlib; ours:
  EUENmessage and the other languages) opened with Karameru, its .msbt
  files edited with Kuriimu. What each .msbt holds (matches what we found):
  common (common texts), game_info (lands, towers, shops, game names and
  descriptions, characters, badges, mascots), layout (texts of the screens'
  layouts), map (all the story), coffee (the Café), bonus (rhythm items,
  music titles), treasure (Challenge Land), agb, ntr, rvl, ctr (the GBA,
  DS, Wii and 3DS games: practice texts, pop-ups), remix (remix titles and
  artists), and the *_result files. No list of the commands inside the
  texts (ours: docs/memory-map.md, the talk box). Playing mods needs the US
  version, so the guide's paths are US ones.
- For descriptions of what happens on screen (an idea for later): the
  animations (cellanim folder, BCCAD files) have a name for every animation
  (seen in the code: girl_body_blow_end, samurai_roll_end, map_keyBreak01).
  The community's editors read that format, and their code is public:
  toast https://github.com/rhmodding/toast and Bread
  https://github.com/rhmodding/bread. With Tickflow (when each cue comes),
  the way would be: which animation a character plays now, by name, then
  our own line for it (a file the user edits).
- Tox's docs (Google Drive folder, not read yet):
  https://drive.google.com/open?id=1gfrX1GJZhQfz4vR8HyQBV56OqO_rYHGG

## Others on the list
- Cue modding on Citra:
  https://docs.google.com/document/d/1mgOLuh2a0SLVNQYjxSVR8O8zkWz83eUgotgjY67ZaAc/edit
- toast and Bread (animation editors), RHMPatch (runs Tickflow mods),
  EndlessPatch, QuickLaunch Patch: links on the list page.
- The DS game's Tickflow byte code (may differ from Megamix's) and a
  decompilation of Rhythm Tengoku (GBA): on the list page.
- Save files for every game in the series (for testing): on the list page.
  Never put one in git.

## Touch-only parts of the game (from a players' menu guide)

"Rhythm Heaven Megamix menu guide" by Threeblacknoises (2016, a guide for
blind players; the user pasted it 2026-11-28). What it says is touch only,
in our words:

- The game list (world view): three icons at the bottom: the Café (left),
  the map (middle, opens or closes a map), Challenge Land (right).
- The Café: its choices work with buttons, but its three icons at the
  bottom don't: the manual (left), the settings (middle), the voice
  language, Japanese or English (right).
- The settings: all of it. Control type (top left: buttons or simple tap),
  replay the intro (bottom left), return to title (bottom right), back (where
  the settings icon was); the rest is data sharing, StreetPass, resetting
  high scores, the timing display.
- Challenge Land: getting there is touch only (its icon on the game list),
  but its menu works with buttons (the user, 2026-11-28; the guide says
  touch only).
- The museum's ending cards: tapping the picture starts a slideshow.
