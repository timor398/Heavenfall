"""The general reader: says every text that appears or changes, on any screen
that has no file of its own. Comes last in SCREENS.

- A text is said once it has stayed the same for a few polls. If it then
  grows (dialogue is typed, with pauses), only the new part is said.
- Texts that appear together are said together, top screen first, from top
  to bottom (so a speaker's name comes before the line).
- Texts that only came in addition wait for the ones before; when something
  said earlier changed or went away, they cut it off.
- In the results of a game everything waits, and so does the first text after
  them: the game goes on by itself there, faster than the words.
- While the scene isn't in the player's hands yet (scene.ready: coming in,
  an event playing), only someone talking is said.
- While someone talks, the rest of the screen waits.
- After a box laid over the screen (pause menu, question, talk choice),
  what is still there is not said again.
- Numbers the game draws as pictures (PICTURES) are taken as one more text.
  So is the place in a menu ("3 of 4").
- A setting (SAY_BUBBLES) turns off what a rhythm game writes while it is
  played for real, and the practice lines the game says out loud."""

import paths
from retroaccess.options import Switch
from retroaccess.retroarch import RetroArchError
from retroaccess.screen import Screen

from game import challenge, cursor, layers, medals, results, rhythm, scene, talk
from game.language import Lines
from words import local

DIALOGUE = "T_window"       # the box of a talking character
# Said only when it changes, not when it appears: box -> our words for it.
ON_CHANGE = {"moneyT": "coins"}
# Never said: "You", the marker over the player's character in group games,
# which is only there to find it by eye; "Fin.", Blue Birds' end card, when the
# end is clear by ear.
NEVER = {"T_icon_you", "T_fin"}
SAY_BUBBLES = Switch("bubbles", True)   # the player's setting, in main.py's MENU

# A game's name on the game list and in a tower, and a place's in the Café: when
# it changes, the boxes that belong to it are said again even if their words are
# the same (two games with "High Score: 93").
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
    """read(mem)'s name said in our words, or None."""
    def words(mem):
        name = read(mem)
        return local(mem, name) if name else None
    return words


# Pictures without words: name -> (function giving our words for them or None,
# the boxes it belongs to: said right after the one that shows, each time that
# is said. None: a text by itself).
PICTURES = {"score": (results.score, None),
            "rating": (in_our_words(medals.rating),
                       ("titleT_game1", "titleT")),     # the game list's name, a tower's
            "grade": (in_our_words(results.grade),
                      ("T_but", "score"))}      # after "But, just..." or the score


class Everything(Screen):
    name = "general reader"
    SETTLE = 5      # polls a text must stay the same (a quarter second)
    MENU_SETTLE = 2     # in the menus, where a move writes all its texts at once
    # A text said, gone and back with the same words within this many polls (a
    # second) only blinked, like "Go for Perfect!" as a game starts: not said
    # again. Not a blink if something else was said in between: that is the
    # player going to another place and back.
    BLINK = 20
    # Polls in a row that reading may fail while the game builds a screen or
    # takes it down (a second). Longer is a mistake in the mod.
    BUILDING = 20

    def __init__(self):
        self.texts = layers.Texts()
        self.counts = {}    # ON_CHANGE box name -> its last words, kept over screens
        self.keep = False   # left for a box over the screen: keep what was said
        self.not_said = Lines(paths.NOT_SAID)
        self.said_aloud = Lines(paths.SAID_ALOUD)
        self.unread = 0     # polls in a row that reading failed
        self.reset()

    def reset(self):
        self.seen = {}      # (screen, box) -> [words, polls it was the same]
        self.said = {}      # (screen, box) -> words said
        # (screen, box) -> [words said, polls left, nothing else said since]: gone, may blink back
        self.away = {}
        self.gone = True    # something said is no longer there: cut it off
        self.ready = 0      # polls the scene has been ready
        self.results = False    # in a game's results, or nothing said since: the next text waits

    def detect(self, mem):
        return True

    def on_enter(self, ctx):
        if not self.keep:
            self.reset()
        self.keep = False

    def on_exit(self, ctx):
        self.keep = getattr(ctx.active, "overlay", False)

    def update(self, mem, ctx):
        try:
            now = self.showing(mem, ctx)
            typing = talk.box_name(mem)
            # leaving for a tower's ending talk: what shows meanwhile is not the player's
            ready = scene.ready(mem) and not medals.tower_ending_coming(mem)
            self.results = self.results or scene.is_results(mem)
        except RetroArchError as e:
            self.failed_read(ctx, e)
            return
        self.unread = 0
        self.compare(now)
        # Someone talking: the story talk box, or whatever box the game's
        # current talk types into (the Perfect Campaign notice).
        talking = {key[0] for key in now if key[1] in (DIALOGUE, typing)}
        if talking:
            now = {k: w for k, w in now.items() if k[0] in talking}
        settle = self.MENU_SETTLE if scene.is_menu(mem) and not talking else self.SETTLE
        settled = self.settled(now, settle)
        # ready for a moment first: a box may come in just after (the list's name)
        self.ready = self.ready + 1 if ready else 0
        if settled and (talking or self.ready >= settle):
            self.speak(ctx, *self.news(mem, now))

    def failed_read(self, ctx, error):
        """Nothing to say this poll. The first in a row is logged; one that
        lasts goes on, to be reported as a mistake."""
        self.unread += 1
        if self.unread > self.BUILDING or not ctx.game_there():
            raise error
        if self.unread == 1:
            ctx.log("%s: a screen can't be read yet: %s" % (self.name, error))

    # What is on the screen

    def showing(self, mem, ctx):
        """{(screen, box): words} of what is to be said, in order."""
        now = self.texts.read(mem)
        place = cursor.position(mem)
        if place:
            now = self.add(now, "position", "".join(ctx.position(*place)), cursor.NAMES)
        for name, (read, after) in PICTURES.items():
            now = self.add(now, name, read(mem), after)
        now = self.dress(mem, now, ctx)
        boxes, lines = self.left_out(mem)
        now = {k: w for k, w in now.items() if k[1] not in boxes and w not in lines}
        if scene.names_slide(mem):
            sliding = without_name(now)
            now = {k: w for k, w in now.items() if k not in sliding}
        return now

    def left_out(self, mem):
        """The boxes and the lines not said now."""
        boxes, lines = set(NEVER), self.not_said.get(mem)
        if challenge.page_is_old(mem):
            boxes |= challenge.PAGE
        if not SAY_BUBBLES.value:
            lines = lines | self.said_aloud.get(mem)
            if rhythm.playing(mem):
                boxes |= rhythm.BUBBLES
        return boxes, lines

    def add(self, now, name, words, after):
        """now with words that are in no box of the game (a picture's, the
        place in a menu), right after the box they belong to (one of after),
        and said again whenever that box changes; at the end if after is None."""
        if not words:
            return now
        key = ("no box", name)
        if not after:
            return {**now, key: words}
        after = (after,) if isinstance(after, str) else after
        box = next((k for k in now if k[1] in after), None)
        if box is None:
            return now          # their box isn't there: neither are they
        if self.last_said(box) != now[box]:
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

    # What was said

    def last_said(self, key):
        """The words last said of a box, also when it may only have blinked."""
        return self.said.get(key) or self.away.get(key, [None])[0]

    def compare(self, now):
        """Keep what was said in step with what shows: gone, only blinked, or
        to be said again with a new name."""
        for key in [k for k in self.seen if k not in now]:
            del self.seen[key]
            words = self.said.pop(key, None)
            if words:
                self.away[key] = [words, self.BLINK, True]
        # names that changed, at once or after a slide that hid them
        renamed = [k[1] for k in now if k[1] in SAID_WITH and self.last_said(k) not in (None, now[k])]
        for key, (words, left, silence) in list(self.away.items()):
            if silence and now.get(key) == words:
                self.said[key] = words          # blinked: still said
                del self.away[key]
            elif key in now or left <= 1:       # back changed, or gone for good
                self.gone = self.gone or silence
                del self.away[key]
            else:
                self.away[key][1] -= 1
        for name in renamed:
            # on any screen: in a tower the high score is on another screen than the name
            for known in (self.said, self.away):
                for key in [k for k in known if k[1] in SAID_WITH[name]]:
                    del known[key]

    def settled(self, now, polls):
        """Has every text not said yet stayed the same for so many polls?"""
        moving = False
        for key, words in now.items():
            old = self.seen.get(key)
            if old and old[0] == words:
                old[1] += 1
            else:
                old = self.seen[key] = [words, 1]
            moving = moving or (old[1] < polls and self.said.get(key) != words)
        return not moving

    def news(self, mem, now):
        """(the boxes, the words) not said yet; they count as said from here."""
        names, parts = [], []
        for key, words in now.items():
            name, before = key[1], self.said.get(key)
            if before == words:
                continue
            self.said[key] = words
            if name in ON_CHANGE:
                last, self.counts[name] = self.counts.get(name), words
                if last is not None and last != words:
                    names.append(name)
                    parts.append(local(mem, ON_CHANGE[name]).format(words))
                continue
            names.append(name)
            if before and words.startswith(before):
                words = words[len(before):].strip()
            elif before:
                self.gone = True
            if words and words not in parts:    # outlines and shadows repeat a text
                parts.append(words)
        return names, parts

    def speak(self, ctx, names, parts):
        # something said is no longer there (or not yet back): cut it off
        cut_off = self.gone or any(silence for _words, _left, silence in self.away.values())
        if not ctx.announce(parts, "TEXT %s: {}" % " ".join(names),
                            interrupt=cut_off and not self.results):
            return
        self.gone = self.results = False
        for known in self.away.values():
            known[2] = False
