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
  an event playing), nothing is said.
- Someone talking is said by talk_line.py, and the rest waits meanwhile.
- After a box laid over the screen (pause menu, question, talk choice),
  what is still there is not said again.
- Numbers the game draws as pictures (PICTURES) are taken as one more text.
- A setting (BUBBLES) turns off what a rhythm game writes while it is
  played for real, and the practice lines the game says out loud. Another
  (HINTS) turns off the lines about buttons ("B Back"), and SAVING "Saving...".
  Which lines: data/quiet_lines.txt."""

import paths
from verticalblank.screen import Screen
from verticalblank.systems import EmulatorError

from game import animations, layers, medals, results, rhythm, scene, talk
from game.language import QuietLines
from screens.after_results import AFTER_RESULTS
from screens.parts import off
from settings import BUBBLES, HINTS, SAVING
from words import local

# Said only when it changes, not when it appears: box -> our words for it.
ON_CHANGE = {"moneyT": "coins"}
# Never said: "You", the marker over the player's character in group games,
# which is only there to find it by eye; "Fin.", Blue Birds' end card, when the
# end is clear by ear.
NEVER = {"T_icon_you", "T_fin"}
# When a line in data/quiet_lines.txt is quiet: always, or while its setting is off
WHEN = {"never": None, BUBBLES.name: BUBBLES, HINTS.name: HINTS,
        SAVING.name: SAVING}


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
            "grade": (in_our_words(results.grade),
                      ("T_but", "score"))}      # after "But, just..." or the score


class OtherText(Screen):
    name = "general reader"
    # Polls a text must be the same: read again one frame later, so that a page
    # written halfway, or a number still counting, isn't said.
    SETTLE = 2
    # Polls in a row that reading may fail while the game builds a screen or
    # takes it down (a second). Longer is a mistake in the mod.
    BUILDING = 60

    PARTS = {}      # box name -> which part it is (screens/parts.py), for those the player can turn off
    counts = {}     # ON_CHANGE box name -> its last words, one for all readers: kept over screens

    def __init__(self, without=(), waits=False):
        """without: names of boxes that a menu says itself (screens/menu.py).
        waits: never cuts off speech, but waits for the menu's words."""
        self.texts = layers.Texts()
        self.without, self.waits = frozenset(without), waits
        self.hold = False   # a menu is about to say its place: that comes first
        self.keep = False   # left for a box over the screen: keep what was said
        self.quiet = QuietLines(paths.QUIET_LINES)
        self.unread = 0     # polls in a row that reading failed
        self.reset()

    def reset(self):
        self.seen = {}      # (screen, box) -> [words, polls it was the same]
        self.said = {}      # (screen, box) -> words said
        # (screen, box) -> [words said, animations.Hidden, nothing else said since]: gone, but an
        # animation may bring it back, like "Go for Perfect!", which blinks as a game starts.
        # Then it isn't said again, unless something else was said in between: that is the
        # player going to another place and back.
        self.away = {}
        self.gone = True    # something said is no longer there: cut it off
        self.ready = 0      # polls the scene has been ready

    def detect(self, mem):
        return True

    def watch(self, mem, ctx):
        AFTER_RESULTS.watch(mem)

    def on_enter(self, ctx):
        if not self.keep:
            self.reset()
        self.keep = False
        for when in set(self.quiet.labels) - set(WHEN):
            ctx.log("%s: quiet_lines.txt: unknown word %r, so these are read: %s" % (
                self.name, when, " ".join(self.quiet.labels[when])))

    def on_exit(self, ctx):
        self.keep = getattr(ctx.active, "overlay", False)
        self.gone = self.gone or getattr(ctx.active, "talks", False)    # what comes after a talk cuts it off

    def update(self, mem, ctx):
        try:
            now = self.showing(mem, ctx)
            # leaving for a tower's ending talk: what shows meanwhile is not the player's
            ready = scene.ready(mem) and not medals.tower_ending_coming(mem)
            self.compare(mem, now)
        except EmulatorError as e:
            self.failed_read(ctx, e)
            return
        self.unread = 0
        settled = self.settled(now, self.SETTLE)
        # ready for a moment first: a box may come in just after (the list's name)
        self.ready = self.ready + 1 if ready else 0
        if settled and self.ready >= self.SETTLE and not self.hold:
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
        now = {key: words for key, words in self.texts.read(mem).items() if key[1] not in self.without}
        for name, (read, after) in PICTURES.items():
            now = self.add(now, name, read(mem), after)
        now = self.dress(mem, now, ctx)
        boxes, lines = self.left_out(mem)
        return {k: w for k, w in now.items() if k[1] not in boxes and w not in lines}

    def left_out(self, mem):
        """The boxes and the lines not said now."""
        boxes, lines = NEVER | talk.boxes(mem) | off(self.PARTS), set()
        for when, setting in WHEN.items():
            if setting is None or not setting.value:
                lines |= self.quiet.get(mem, when)
        if not BUBBLES.value and rhythm.playing(mem):
            boxes |= rhythm.BUBBLES
        return boxes, lines

    def add(self, now, name, words, after):
        """now with a picture's words, right after the box they belong to (one
        of after), and said again whenever that box changes; at the end if
        after is None."""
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
        """For a menu whose other texts need our words (cafe.py, shop.py):
        the texts showing, as they are to be said."""
        return now

    # What was said

    def last_said(self, key):
        """The words last said of a box, also when it may only have blinked."""
        return self.said.get(key) or self.away.get(key, [None])[0]

    def compare(self, mem, now):
        """Keep what was said in step with what shows: gone, or only blinked."""
        for key in [k for k in self.seen if k not in now]:
            del self.seen[key]
            words = self.said.pop(key, None)
            if words:
                self.away[key] = [words, animations.Hidden(mem, key[0]), key[1] not in ON_CHANGE]
        for key, (words, hidden, silence) in list(self.away.items()):
            if silence and now.get(key) == words:
                self.said[key] = words          # blinked: still said
                del self.away[key]
            elif key in now or hidden.for_good(mem):        # back changed, or gone
                self.gone = self.gone or silence
                del self.away[key]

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
        waits = AFTER_RESULTS.waiting or self.waits
        if not ctx.announce(parts, "TEXT %s: {}" % " ".join(names), interrupt=cut_off and not waits):
            return
        self.gone = AFTER_RESULTS.waiting = False
        for known in self.away.values():
            known[2] = False
