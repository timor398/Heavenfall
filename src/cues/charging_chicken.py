"""Charging Chicken: the number that counts down while the player holds the
button to charge the car, as speech or as the game's own sounds (a setting).
Speech says every number, and each cuts off the one before: it answers the
button that is held, and a late number would be wrong. The sounds are a voice
for 3, 2 and 1 and a low one at 0; the numbers above those are silent. The one
at 0 follows the music and not the number: the player lets go around then, which
takes the number away, and the count has to stay in rhythm.

It runs in watch(), next to the screen that reads the texts."""

from game import charging_chicken, rhythm, samples
from repeats import Repeats
from settings import CHARGE_TIMER, CHARGE_TIMER_VOLUME
from verticalblank.screen import Screen

GO = 0      # its sound is also the example in the settings


class ChargingChicken(Screen):
    name = "Charging Chicken"

    def __init__(self, repeats=None):
        self.repeats = repeats or Repeats()     # so the held button doesn't silence the numbers
        self.last = None        # the number that showed at the last poll
        self.go_at = None       # where the music is when the timer is at zero, from "one" until then
        self.example = False    # its settings were changed: play one
        CHARGE_TIMER.changed = CHARGE_TIMER_VOLUME.changed = self.play_example

    def play_example(self):
        self.example = True

    def play(self, ctx, number):
        sample, volume = charging_chicken.SOUNDS[number]
        files = samples.wav_files(charging_chicken.GROUP, charging_chicken.ARCHIVE,
                                  [s for s, _ in charging_chicken.SOUNDS.values()])
        ctx.audio.ping(sound=files[sample], volume=volume * CHARGE_TIMER_VOLUME.level)

    def go(self, mem, ctx):
        """Play the sound of zero once the music is there."""
        if not charging_chicken.charged(mem) or CHARGE_TIMER.value != "sounds":
            self.go_at = None
            ctx.log("CHARGE TIMER: no sound for 0, the charge or the setting is off")
        elif rhythm.position(mem) >= self.go_at:
            self.go_at = None
            self.play(ctx, GO)
            ctx.log("CHARGE TIMER: 0, its sound")

    def hold_back(self, mem, ctx, number):
        """The held key's repeats stay from the screen reader while numbers are
        spoken, and at no other time."""
        if CHARGE_TIMER.value == "speech" and charging_chicken.playing(mem):
            self.repeats.start(ctx.log)
            self.repeats.keep(number is not None, ctx.log)
        else:
            self.repeats.stop(ctx.log)

    def watch(self, mem, ctx):
        if self.go_at is not None:
            self.go(mem, ctx)
        if self.example:
            self.example = False
            if CHARGE_TIMER.value == "sounds":
                self.play(ctx, GO)
        number = charging_chicken.timer(mem)
        self.hold_back(mem, ctx, number)
        if number == self.last:
            return
        self.last = number
        if number is None:
            return
        if CHARGE_TIMER.value == "speech":
            ctx.announce([str(number)], "CHARGE TIMER: {}")
        elif CHARGE_TIMER.value == "sounds" and number in charging_chicken.SOUNDS:
            if number != GO:
                self.play(ctx, number)
                ctx.log("CHARGE TIMER: %d, its sound" % number)
            if number == GO + 1:
                self.go_at = rhythm.position(mem) + charging_chicken.to_zero(mem)
        else:
            ctx.log("CHARGE TIMER: %d, nothing heard (setting: %s)" % (number, CHARGE_TIMER.value))
