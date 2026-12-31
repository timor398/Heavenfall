"""Updates of the download: when the exe starts, before anything else, it asks
GitHub for a newer release. If there is one, the player answers Y or N in the
console window. Y downloads it, puts its files in place and starts it.

- Only files the new version brings, and the old ones in their folders, are
  replaced. So settings.txt, the player's own sound and the logs stay.
- What it does is in update.log. When something fails, the version that is
  there starts as always.
- The idea is Arcana's (ChipsAhoiMcCoy, zlib license)."""

import hashlib
import http.client
import json
import msvcrt
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile

import paths
from settings import UPDATES
from verticalblank.options.settingsfile import read
from verticalblank.speech import Speech
from verticalblank.windows.onlyone import is_running

NEWEST = "https://api.github.com/repos/timor398/Heavenfall/releases/latest"
ZIP = "Heavenfall.zip"
EXE = os.path.join("Heavenfall", "Heavenfall.exe")      # in the zip
WORK = os.path.join(paths.ROOT, "update")       # the download, and what it replaced until the next start
LOG = os.path.join(paths.ROOT, "update.log")
ANSWER = 3          # seconds GitHub gets to answer, so a bad connection doesn't keep the player waiting
STALLED = 15        # seconds without any data that end a download


def log(text):
    line = "%s  update: %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), text)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print("update.log can't be written: %s" % e, flush=True)


# Is there a newer version?

def numbers(version):
    """"v1.10.0" -> (1, 10, 0); None when it is no version number."""
    found = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", version)
    return tuple(int(part) for part in found.groups()) if found else None


def newer(release, version):
    """(its version, the address of its zip, the zip's sha256) of a release as
    GitHub describes it, or None when it is not newer than this version."""
    new = numbers(release["tag_name"])
    if new is None:
        raise ValueError("the release has no version number: %r" % release["tag_name"])
    if new <= numbers(version):
        return None
    for asset in release["assets"]:
        if asset["name"] == ZIP:
            kind, _, digest = (asset["digest"] or "").partition(":")
            if kind != "sha256":
                raise ValueError("release %s has no sha256: %r" % (release["tag_name"], asset["digest"]))
            return ".".join(map(str, new)), asset["browser_download_url"], digest
    raise ValueError("release %s has no %s" % (release["tag_name"], ZIP))


def ask_github(version):
    """What newer() gives, or None, also when GitHub can't be reached in time."""
    answer = []

    def ask():
        try:
            with urllib.request.urlopen(NEWEST, timeout=ANSWER) as reply:
                answer.append(newer(json.load(reply), version))
        except (OSError, http.client.HTTPException, ValueError, KeyError) as e:
            log("the check failed: %r" % e)
            answer.append(None)

    # a thread, because looking up the address has no time limit of its own
    thread = threading.Thread(target=ask, daemon=True)
    thread.start()
    thread.join(ANSWER)
    if not answer:
        log("no answer from GitHub in %s seconds" % ANSWER)
        return None
    return answer[0]


# The question

def pressed():
    """The next key in the console window, in small letters; "" for one that is no letter."""
    key = msvcrt.getwch()
    if key == "\x03":
        raise KeyboardInterrupt
    if key in "\0\xe0":         # an arrow or function key: a second code follows, which can look like a letter
        msvcrt.getwch()
        return ""
    return key.lower()


def wanted(question, yes, no, say):
    """Y or N, asked again after any other key."""
    while msvcrt.kbhit():       # keys from before the question are no answer to it
        msvcrt.getwch()
    while True:
        say(question)
        key = pressed()
        if key in (yes, no):
            return key == yes


# Putting it in place

def download(address, digest):
    """The new version's folder, unpacked in WORK."""
    os.makedirs(WORK)
    file, seen = os.path.join(WORK, ZIP), hashlib.sha256()
    with urllib.request.urlopen(address, timeout=STALLED) as reply, open(file, "wb") as f:
        while part := reply.read(1 << 16):
            seen.update(part)
            f.write(part)
    if seen.hexdigest() != digest:
        raise ValueError("the download is damaged: sha256 %s, not %s" % (seen.hexdigest(), digest))
    new = os.path.join(WORK, "new")
    with zipfile.ZipFile(file) as z:
        z.extractall(new)
    if not os.path.isfile(os.path.join(new, EXE)):
        raise ValueError("the download has no " + EXE)
    return os.path.join(new, os.path.dirname(EXE))


def files(folder):
    """Every file in a folder and those inside it, as paths from there."""
    return [os.path.relpath(os.path.join(where, name), folder)
            for where, _folders, names in os.walk(folder) for name in names]


def install(new, root, old):
    """Move the files of new into root, and those they replace into old. All
    of it or nothing. One by one: Windows lets files that are in use be
    moved, but not their folder."""
    fresh = files(new)
    folders = {file.split(os.sep)[0] for file in fresh if os.sep in file}
    gone = [file for file in fresh if os.sep not in file and os.path.exists(os.path.join(root, file))]
    gone += [os.path.join(folder, file) for folder in folders for file in files(os.path.join(root, folder))]
    moves = [(os.path.join(root, file), os.path.join(old, file)) for file in gone]
    moves += [(os.path.join(new, file), os.path.join(root, file)) for file in fresh]
    done = []
    try:
        for source, target in moves:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            os.rename(source, target)
            done.append((source, target))
    except OSError:
        for source, target in reversed(done):
            os.rename(target, source)
        raise


def start_new():
    """Start the new exe in this window, and end this one. At once: Python
    would look for its own files in the new exe."""
    # without this the new exe takes the folder of this one for its own
    subprocess.Popen([sys.executable], env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})
    os._exit(0)


def clean():
    """Take away what the last update left."""
    if os.path.exists(WORK):
        try:
            shutil.rmtree(WORK)
        except OSError as e:
            log("the last update's files can't be deleted yet: %s" % e)


def look(mod, version, strings):
    """Everything above, in order. Comes back when this version is to start."""
    if not getattr(sys, "frozen", False) or is_running(mod):
        return      # from the code there is nothing to replace; and never under a mod that runs
    clean()
    if read(paths.SETTINGS).get(UPDATES.name) == UPDATES.saved(False):
        return
    found = ask_github(version)
    if not found:
        return
    new, address, digest = found
    log("%s is there, waiting for the player's answer" % new)
    speech = Speech()
    if not wanted(strings["update_question"].format(mod=mod, new=new, old=version),
                  strings["update_yes"], strings["update_no"], speech.say):
        log("the player said no")
        speech.close()
        return
    speech.say(strings["update_downloading"])
    try:
        install(download(address, digest), paths.ROOT, os.path.join(WORK, "old"))
    except (OSError, http.client.HTTPException, ValueError, zipfile.BadZipFile) as e:
        log("%s was not installed: %r" % (new, e))
        speech.say(strings["update_failed"].format(mod=mod, old=version))
        speech.finish()
        speech.close()
        return
    log("%s is installed in place of %s" % (new, version))
    speech.finish()
    start_new()
