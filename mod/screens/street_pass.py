"""The StreetPass Terrace's list of people: the title once, then who is chosen,
"new" and "Reward" (pictures there), the place, their Flow and their favorite game. The duel itself is played by
ear; its words are for the general reader."""

from verticalblank.memory import Settled

from game import street_pass
from screens.menu import Menu
from strings import local


class StreetPass(Menu):
    name = "street pass"
    KIND = street_pass.KIND
    BOXES = (street_pass.TITLE,) + street_pass.WORDS + tuple("T_c_stage_%02d" % n for n in range(6))

    def __init__(self):
        super().__init__()
        self.whole = Settled()      # a move changes the place and the words one after another
        self.now = None

    def detect(self, mem):
        return street_pass.listing(mem)

    def watch(self, mem, ctx):
        super().watch(mem, ctx)
        self.now = self.whole.update(street_pass.chosen(mem))

    def at(self, mem):
        return self.now

    def row(self, at):
        return at.title

    def row_words(self, mem, ctx, at):
        return [at.title]

    def parts(self, mem, ctx, at):
        signs = [local(mem, "new") if at.new else "", street_pass.reward_word(mem) if at.reward else ""]
        return [at.name] + signs + ctx.position(*at.position) + ["%s %s" % (at.flow_label, at.flow), at.game_label, at.game]
