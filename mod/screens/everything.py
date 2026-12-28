"""The general reader: says every text that appears or changes, on any screen
that has no file of its own. Comes last in SCREENS.

- A text is said once it has stayed the same for SETTLE polls (fewer in the
  menus, but for someone talking). If it then
  grows (dialogue is typed, with pauses), only the new part is said, after
  the part before.
- Texts that appear together are said together, top screen first, from top
  to bottom (so a speaker's name comes before the line).
- Texts that only came in addition wait for the ones before; when something
  said earlier changed or went away, they cut it off.
- While the scene isn't in the player's hands yet (scene.ready: coming in,
  an event playing), only someone talking is said: the story talk box, or
  any box the game's current talk types into (game/talk.py).
- While someone talks, the rest of the screen waits.
- After a box laid over the screen (pause menu, question, talk choice),
  what is still there is not said again (Blue Birds' "You" after every
  pause, 2026-11-28).
- Numbers the game draws as pictures (PICTURES: the score after a game) are
  read from memory and taken as one more text. So is the place in a menu
  ("3 of 4", game/cursor.py), after the name and its result.
- A setting (SAY_BUBBLES) turns off what a rhythm game writes while it is
  played for real: speech bubbles, song words, the song's name. Its practice
  (but for lines the game says out loud) and what the game lays over it ("Go
  for Perfect!") are always said.
- On the Challenge Train the next game's page waits until it is written."""

import paths
from retroaccess.options import Switch
from retroaccess.retroarch import RetroArchError
from retroaccess.screen import Screen

from game import challenge, cursor, layers, medals, results, rhythm, scene, talk
from game.language import LANGUAGE, label_text
from words import local

DIALOGUE = "T_window"       # the box of a talking character
# Said only when it changes, not when it appears: box -> our words for it.
ON_CHANGE = {"moneyT": "coins"}
# Never said (the user, 2026-11-28): the shared marker over the player's
# character in group games (layout cmn_icon, "You"): sighted players need it
# to find their character, by ear it says nothing. Blue Birds' end card
# ("Fin.", only in that game's layout): the end is clear by ear.
NEVER = {"T_icon_you", "T_fin"}
SAY_BUBBLES = Switch("bubbles", True)   # the player's setting, in main.py's MENU


class Lines:
    """The words of a file's labels, in the language played. The files, which
    the user edits: data/not_said.tsv, never said; data/said_aloud.tsv,
    practice lines the game says itself (Flipper-Flop's counts), said only
    with SAY_BUBBLES on."""

    def __init__(self, path):
        from retroaccess.tsv import rows
        self.labels = [row[0].strip() for row in rows(path, 2)]
        self.language, self.words = None, set()

    def get(self, mem):
        language = LANGUAGE.now(mem)
        if language != self.language or not self.words:
            self.language = language
            self.words = {label_text(mem, label) for label in self.labels} - {""}
        return self.words
# A game's name on the game list and in a tower, and a place's in the Café: when
# it changes, the boxes that belong to it are said again even if their words are
# the same (two games with "High Score: 93"; a game's description or the shop's
# price, coming back to it quickly).
SAID_WITH = {"titleT_game1": ("explainT_game", "explainT_gate", "record_scoreT", "practiceT",
                              "info_coinT_01", "info_coinT_02"),
             "titleT": ("record_scoreT", "practiceT")}


def without_name(now):
    """The boxes that belong to a name that isn't there: while the names slide
    they still show the place just left."""
    shown = {k[1] for k in now}
    owned = {}
    for name, boxes in SAID_WITH.items():
        for box in boxes:
            owned.setdefault(box, set()).add(name)
    return {k for k in now if k[1] in owned and not owned[k[1]] & shown}


def in_our_words(read):
    """read(mem)'s name said in our words, or None. Read once: it can go
    between two reads."""
    def words(mem):
        name = read(mem)
        return local(mem, name) if name else None
    return words


# Pictures without words: name -> (function giving our words for them or None,
# the box (or boxes) they belong to, or None). One that belongs to a box is said right
# after it, each time that box is said (a game's result after its name on the
# game list: game/medals.py).
PICTURES = {"score": (results.score, None),
            "rating": (in_our_words(medals.rating),
                       ("titleT_game1", "titleT")),     # the game list's name, a tower's
            "grade": (in_our_words(results.grade),
                      ("T_but", "score"))}      # after "But, just..." or the score


class Everything(Screen):
    name = "general reader"
    SETTLE = 5      # polls a text must stay the same (a quarter second)
    # The same in the menus (scene.MENUS): on the game list the name,
    # description and score of a move are written within 45 ms of each other
    # (measured 2026-12-28), less than a poll.
    MENU_SETTLE = 2
    # A text said, gone and back with the same words within this many polls
    # (a second) only blinked: not said again. The Perfect Campaign's "Go for
    # Perfect!" blinks off for a third of a second twice as a game starts
    # (recordings/2026-12-06 go for perfect repeats). Not a blink if something
    # else was said in between: walking around Challenge Land, a place's name
    # is back within a second too.
    BLINK = 20

    def __init__(self):
        self.texts = layers.Texts()
        self.counts = {}    # ON_CHANGE box name -> its last words, kept over screens
        self.keep = False   # left for a box over the screen: keep what was said
        self.not_said = Lines(paths.NOT_SAID)
        self.said_aloud = Lines(paths.SAID_ALOUD)
        self.reset()

    def reset(self):
        self.seen = {}      # (screen, box) -> [words, polls it was the same]
        self.said = {}      # (screen, box) -> words said
        # (screen, box) -> [words said, polls left, nothing else said since]: gone, may blink back
        self.away = {}
        self.gone = True    # something said is no longer there: cut it off
        self.ready = 0      # polls the scene has been ready

    def detect(self, mem):
        return True

    def on_enter(self, ctx):
        if not self.keep:
            self.reset()
        self.keep = False

    def on_exit(self, ctx):
        # Back from a box laid over this screen (pause, a question, a talk
        # choice: overlay = True): what is still there was said already.
        self.keep = getattr(ctx.active, "overlay", False)

    def add(self, now, name, words, after):
        """now with words that are in no box of the game (a picture's, the
        place in a menu), right after the box they belong to (said again
        whenever that box changes), else at the end. No words: now as it is."""
        if not words:
            return now
        key = ("no box", name)
        if not after:
            return {**now, key: words}
        after = (after,) if isinstance(after, str) else after
        box = next((k for k in now if k[1] in after), None)
        if box is None:
            return now          # their box isn't there: neither are they
        if (self.said.get(box) or self.away.get(box, [None])[0]) != now[box]:
            self.said.pop(key, None)
            self.away.pop(key, None)        # not a blink: it comes with another name
        out = {}
        for k, w in now.items():
            out[k] = w
            if k == box:
                out[key] = words
        return out

    def dress(self, mem, now, ctx):
        """For a screen that is read like this but needs other words or
        another order (shop.py): the texts showing, as they are to be said."""
        return now

    def update(self, mem, ctx):
        try:
            now = self.texts.read(mem)
            typing = talk.box_name(mem)
            # the game is about to leave for an event (a tower's ending
            # talk): what shows meanwhile is not the player's
            leaving = medals.tower_ending_coming(mem)
            left_out = set(NEVER)
            if challenge.page_is_old(mem):
                left_out |= challenge.PAGE
            if not SAY_BUBBLES.value and rhythm.playing(mem):
                left_out |= rhythm.BUBBLES
            place = cursor.position(mem)
            if place:
                now = self.add(now, "position", "".join(ctx.position(*place)), cursor.NAMES)
            for name, (read, after) in PICTURES.items():
                now = self.add(now, name, read(mem), after)
            now = self.dress(mem, now, ctx)
        except RetroArchError:
            return          # a screen is being built or torn down
        quiet = self.not_said.get(mem)
        if not SAY_BUBBLES.value:
            quiet = quiet | self.said_aloud.get(mem)
        now = {k: w for k, w in now.items() if k[1] not in left_out and w not in quiet}
        if scene.names_slide(mem):
            sliding = without_name(now)
            now = {k: w for k, w in now.items() if k not in sliding}
        for key in [k for k in self.seen if k not in now]:
            del self.seen[key]
            words = self.said.pop(key, None)
            if words:       # said again when it comes back, unless it only blinked
                self.away[key] = [words, self.BLINK, True]
        # names that changed, at once or after a slide that hid them
        renamed = [k for k in now if k[1] in SAID_WITH
                   and (self.said.get(k) or self.away.get(k, [None])[0]) not in (None, now[k])]
        for key in list(self.away):
            if key in now and now[key] == self.away[key][0] and self.away[key][2]:
                self.said[key] = now[key]       # blinked: still said
                del self.away[key]
            elif key in now or self.away[key][1] <= 1:
                # back changed, or gone for good; what was said since cut it off already
                self.gone = self.gone or self.away[key][2]
                del self.away[key]
            else:
                self.away[key][1] -= 1
        for name in renamed:
            # on any screen: in a tower the high score is on another screen than the name
            for known in (self.said, self.away):
                for other in [k for k in known if k[1] in SAID_WITH[name[1]]]:
                    del known[other]
        # Someone talking: the story talk box, or whatever box the game's
        # current talk types into (the Perfect Campaign notice, campaignT).
        talking = {key[0] for key in now if key[1] in (DIALOGUE, typing)}
        if talking:
            now = {k: w for k, w in now.items() if k[0] in talking}
        settle = self.MENU_SETTLE if scene.is_menu(mem) and not talking else self.SETTLE
        moving = False
        for key, words in now.items():
            old = self.seen.get(key)
            if old and old[0] == words:
                old[1] += 1
            else:
                old = self.seen[key] = [words, 1]
            moving = moving or (old[1] < settle and self.said.get(key) != words)
        # ready for a moment first: a box may come in just after (the list's name)
        self.ready = self.ready + 1 if scene.ready(mem) and not leaving else 0
        if moving or not (talking or self.ready >= settle):
            return          # wait for the others that appeared with it
        parts, names = [], []
        for key, words in now.items():
            before = self.said.get(key)
            if before == words:
                continue
            self.said[key] = words
            if key[1] in ON_CHANGE:
                last, self.counts[key[1]] = self.counts.get(key[1]), words
                if last is not None and last != words:
                    names.append(key[1])
                    parts.append(local(mem, ON_CHANGE[key[1]]).format(words))
                continue
            names.append(key[1])
            if before and words.startswith(before):
                words = words[len(before):].strip()
            elif before:
                self.gone = True
            if words and words not in parts:    # outlines and shadows repeat a text
                parts.append(words)
        if parts:
            said = ", ".join(parts)
            ctx.log("TEXT %s: %s" % (" ".join(names), said))
            # something said is no longer there (or not yet back): cut it off
            ctx.say(said, interrupt=self.gone or any(known[2] for known in self.away.values()))
            self.gone = False
            for known in self.away.values():
                known[2] = False
