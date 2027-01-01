---
name: release
description: Make and publish a Heavenfall release from start to finish - version number, changes.md, tests, the exe and its zip, a Defender scan, a start of the exe, commit, tag, upload of Vertical Blank and Heavenfall, the GitHub release, and a check of what is online. The argument is the new version, e.g. /release 1.0.0.
argument-hint: <version>
disable-model-invocation: true
---

# Make a release

The argument is the new version as X.Y.Z, without a "v". Stop if it is missing or looks different.

Work through the phases in order. When a step fails, stop and tell the user: publish nothing, and don't fix anything silently. Nothing leaves this computer before phase 4. Run slow steps that don't depend on each other side by side.

The game is this folder, the kit is `../VerticalBlank`. Both are on `main`, and go to `timor398/Heavenfall` and `timor398/VerticalBlank`.

## Phase 1: is everything ready

1. `git status --short` is empty in the game and in the kit, and both are on `main`.
2. `gh auth status` shows timor398 as the active account.
3. Does each project exist on GitHub (`gh repo view`)? If it does: `git fetch origin`, and `main` is not behind `origin/main`. If it doesn't, phase 4 makes it.
4. The version is higher than the newest `v*` tag, and `v<version>` exists neither here nor on GitHub.
5. What was never uploaded holds no game file, save, recording, log, name, email address or path of this computer: search `git log -p` in both, from `origin/main` on, or all of it the first time. Print counts and short lines only. A sentence that only mentions such a thing is fine.

## Phase 2: version, changes and tests

6. Set `VERSION` in `src/main.py`.
7. In `changes.md`, call the heading "Next version" `<version>`. If it has no lines, stop and ask. Compare them with `git log v<previous>..HEAD` for changes players notice (the first time: with the README). Check each line against the rule for `changes.md` in the kit's `RULES.md`. From the second release on, the lines are under `### New features` and `### Bug fixes`. Show the user the exact text and wait for a yes.
8. Side by side: `python -I check.py` in the kit, and `python -I tests/versions.py` in the game. Both must pass. Then test live what is new in this version, through the dev server with the speech muted (the kit's `docs/dev-server.md`): each new thing, each of its settings, and a press that goes wrong. Save the player's game first and give it back after. Say what couldn't be tested this way, such as how something sounds. Also read the README's player parts against the changes.

## Phase 3: the download

9. If `dist/Heavenfall` has a `settings.txt` or `skill_star.wav`, copy them out first: the user made them, and packing clears the folder. Then, in the kit's folder: `C:\pack-python\Scripts\python.exe -I pack/pack.py ../Heavenfall --name Heavenfall`. Pack again after every change.
10. The zip holds `Heavenfall.exe`, `data`, `README.md`, `LICENSE` and `_internal` directly, with no folder `Heavenfall` around them, and no log, settings, game file or recording. Unpacking already makes a folder, so one inside gives players two. The updater (`EXE` in `src/update.py`) counts on this too. List the top level of the zip to check it.
11. Scan the zip and the folder with Defender: `"C:\Program Files\Windows Defender\MpCmdRun.exe" -Scan -ScanType 3 -File <full path> -DisableRemediation`. Exit code 0 is clean. Anything else stops the release.
12. Write down the sha256 of the zip. Don't ask the user for a test: they test while the mod is made, and the live test in step 8 is Claude's. Start `dist\Heavenfall\Heavenfall.exe` yourself for a moment and stop it again. Go on only when `dist/Heavenfall/mod.log` says "Heavenfall <version> started" in its first line and holds no error.

## Phase 4: upload

13. Commit `src/main.py` and `changes.md` as "Release <version>".
14. Write the notes to a file in the scratchpad:
    - "**I have completed the whole game with this mod.**"
    - `## What's changed`, then the part of `changes.md` for this version, word for word, without its heading.
    - `## Installing`, as a numbered list: download `Heavenfall.zip` below and unpack it into a folder of its own (the "Source code" downloads are not the mod); start the game in your emulator, with your own copy of the game; open `Heavenfall.exe`. From the second release on, first: "Do you have the mod already? Start it and press Y." In the first release after 1.0.0 add: "From 1.0.0 this update doesn't work by itself: download it once by hand, and copy `settings.txt` and `skill_star.wav` from the old folder, if they are there." 1.0.0 expects a folder in the zip; it says the update failed and starts as always.
    - Links to the README, https://github.com/timor398/Heavenfall#readme, for the keys, and to its part "What doesn't work yet".
15. Ask one question that names everything that goes online: which projects, public, the version, and the notes. Wait for a yes.
16. `git tag v<version>` in the game.
17. The kit first, because the game's README installs it from GitHub. New: `gh repo create timor398/VerticalBlank --public --source . --remote origin --push`. Otherwise `git push origin main`.
18. The game the same way, as `timor398/Heavenfall`, then `git push origin v<version>`.
19. `gh release create v<version> dist/Heavenfall.zip --repo timor398/Heavenfall --verify-tag --title "Heavenfall <version>" --notes-file <notes>`

The zip is always called `Heavenfall.zip`: the README names it so.

## Phase 5: check

20. Download the zip from https://github.com/timor398/Heavenfall/releases/latest/download/Heavenfall.zip into a new folder in the scratchpad. Its sha256 is that of step 12.
21. `gh release view v<version> --repo timor398/Heavenfall --json tagName,assets,isDraft` shows the tag and only that zip, with a sha256 `digest`, and no draft. The updater (`src/update.py`) needs all of these: the tag `v<version>`, the zip's name and its digest.
22. Put a heading "Next version", with empty "New features" and "Bug fixes" under it, on top of the versions in `changes.md` again, commit it as "Changes: the next version", and push it.
23. Tell the user the address of the release and what was checked.

## When it goes wrong

- The upload stopped halfway: find out what is online, then go on from the step that failed.
- A mistake in a version that is out: make a higher version. Never put another zip in the same release, because then two players with one version number have different mods.
- Delete a release, a tag or a project on GitHub only when the user asks for it.
