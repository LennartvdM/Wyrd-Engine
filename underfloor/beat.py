"""One law for everyday trouble. It does not know what any of it is.

There are burdens and there are carriers. A burden has a weight, a pace and a direction. A carrier has a little time, a
direction in which it is any use, a limit to what it can hold, and ties. Five things can happen:

  grow    a burden nobody is working on changes by its own pace. Nothing is ever quite finished, so what was put down
          starts again from almost nothing, and never quite the same: it has moved a little towards what was left of it.
          That alone makes routines, each with a period of its own.
  begin   nobody begins for a trifle. Somebody starts when what presses on them is together a quarter of what they can hold,
          and then goes on until nothing presses any more. That alone makes busy hours and quiet days.
  carry   a carrier works on whatever presses most. Only the part that faces them comes off. What is left has turned and
          wants somebody else, unless it is too light to mention: then it is put down, and back with whose it is the sooner.
          On what faces away, work makes it a little worse. The fuller somebody is, the slower it goes, and most of what
          matters takes days.
  pass    when somebody gets nowhere with it any more, it goes to whoever was good for this sort of thing before and is
          not full, or back to whose it is, who is always somebody one would ask. How heavy it is they do not consider.
          Whoever gets something and is no use for it gives it straight back, and is not asked for it again. Their own they cannot refuse.
          Who has finished something of their own and has nothing else that presses is gone, and takes nothing, until something weighs on them again.
          A tie is an arrow: how much, and for what. People can take one thing at a time, and nothing in their sleep; others wait for the one they want, and try again.
          When it ends well, everybody it went through hears who did it, and their arrow to that one grows that way,
          also if they had never met. When it breaks, the arrow to the one they gave it to shrinks. Time heals: slowly the arrows are again what they were.
  break   when it is all together too much, the heaviest thing breaks. That is harm. The thing itself is still there, light
          again, and back with whose it is.

That is all. The desk is one of the carriers. Chance draws who is who on the first day and never speaks again.
The first day is uneven: some have much to look after, most have little, and who has much is also who people lean on.
Ten more rules have been in here. Taking them out made no difference, or made it better (NOTES, 0.29.0, 0.42.0, 0.44.0 and 0.47.0).
Taking out any of these does: `off` names them, for whoever wants to see."""
import cmath
import math
import random
from dataclasses import dataclass, field

DAY, STEP = 1440, 10
LAW = 12                            # goes up when the law changes. A saved week can only be run by the law it was sat under
DUST = .02                          # what is left of a finished thing
NOTICE = .1                         # lighter than this and nobody looks at it
TRIES = 60                          # minutes before somebody sees that they get nowhere with it
MOVED = .15                         # how far what comes back has gone towards what was left of it
HEARD = .05                         # how much somebody counts for more once they have done it
PACE = .5                           # what somebody gets done in an hour at best. Most of what matters takes hours or days
START = .25                         # of what somebody can hold, how much has to press on them before they begin
SOONEST, LATEST = 7, 180            # days before a finished thing weighs 1 again when nobody looks after it
HOME = .4                           # how far whose it is counts as somebody to go to, besides whom one trusts
WIDE = .8                           # how much people differ in what they have to look after. 0: everybody the same
ROOM = 1.7                          # what somebody can hold who has as much to look after as most
KNOW = 4                            # how many people somebody knows on the first day, besides the desk
HEAL = 30                           # days it takes to trust somebody again, mostly


@dataclass
class Burden:
    id: int
    at: int
    weight: float
    pace: float                     # growth per day, as an exponent
    way: float
    home: int                       # where it comes back to when it has been put down
    path: list = field(default_factory=list)
    first: float = 0                # the direction it had to begin with, and has again when it comes back
    tried: int = 0                  # minutes its carrier has been at it without getting anywhere
    no: set = field(default_factory=set)            # who gave it straight back
    asked: list = field(default_factory=list)       # who gave it to whom, and what it was then. For when it ends


@dataclass
class Carrier:
    id: int
    way: float
    speed: float                    # weight per hour, when it is any use at all
    holds: float                    # more than this altogether, and the heaviest thing breaks
    ties: dict = field(default_factory=dict)        # to whom, and an arrow: its length is how much, its direction for what
    hours: tuple = (7 * 60, 23 * 60)
    days: int = 7


class Beat:
    """events: (minute, what, burden, from, to, weight). Everything there is to know is in them."""

    def __init__(self, seed, carriers=40, each=4, choose=None, off=(), ask=0, stray=0):
        r = random.Random(seed)
        self.ways = []                      # the direction each thing had when its event happened, for the owner
        self.others = {}                    # who else decides for themselves, besides the desk (table.py)
        self.now, self.events, self.choose, self.off, self.engaged, self.load, self.gone, self.on = 0, [], choose, set(off), {}, [0] * carriers, set(), set()
        self.c = [Carrier(i, r.uniform(0, math.tau), PACE * r.lognormvariate(0, .4), r.lognormvariate(.5, .3)) for i in range(carriers)]
        known = [r.lognormvariate(0, 1) for _ in self.c]            # some are leaned on by many, most by hardly anybody
        some = [k ** WIDE for k in known[1:]]
        much = [1] + [k / sum(some) * (carriers - 1) for k in some]               # and those have much to look after
        if "even" not in self.off:          # who has much can hold more: half of it hangs on who you are, half on what you have
            for c, m in zip(self.c, much):
                c.holds = (c.holds + ROOM * m) / 2
        for c in self.c:
            while len(c.ties) < KNOW:
                j = r.choices(range(1, carriers), known[1:])[0]
                if j != c.id:
                    c.ties[j] = r.random()
            if c.id:
                c.ties[0] = r.random()
        desk = self.c[0]
        desk.hours, desk.days, desk.holds = (510, 1020), 5, 5
        desk.ties = {j: r.random() for j in range(1, carriers)}
        # not in the law, for the mail does not have it. A trial for the owner (ask.py): the share of the people who do this
        self.ask = set(random.Random(f"{seed}/ask").sample(range(carriers), round(ask * carriers)))
        # nor is this: of everything people have to give away, the share that goes to just anybody who is there and has room
        self.stray, self.dice, self.thrown = stray, random.Random(f"{seed}/stray"), {}
        self.weighs = []                    # on everybody together, at every step
        self.b = []
        for i in range(carriers):
            for _ in range(each if "even" in self.off else int(each * much[i] + r.random())):
                rare = r.random()           # what comes often you get good at; the rare thing may be anything
                period = SOONEST * (LATEST / SOONEST) ** rare
                self._new(i, math.exp(r.uniform(math.log(DUST), math.log(.3))), math.log(1 / DUST) / period, self.c[i].way + math.pi * r.uniform(-1, 1) * rare)
        for c in self.c:                    # what they take each other to be good for on the first day may be anything
            for j in c.ties:
                c.ties[j] *= cmath.rect(1, r.uniform(0, math.tau))
        self.first = [dict(c.ties) for c in self.c]

    def _new(self, at, weight, pace, way):
        self.b.append(Burden(len(self.b), at, weight, pace, way, at, [at], way))

    def awake(self, c):
        return c.hours[0] <= self.now % DAY < c.hours[1] and self.now // DAY % 7 < c.days

    def log(self, what, b, a, z):
        self.events.append((self.now, what, b.id, a, z, b.weight))
        self.ways.append(b.way)
        self.thrown.pop(b.id, None)

    def step(self):
        piles = {}
        for b in self.b:
            piles.setdefault(b.at, []).append(b)
        self.load = [sum(b.weight for b in piles.get(c.id, ())) for c in self.c]
        self.weighs.append(sum(self.load))
        for c in self.c:
            pile = piles.get(c.id, [])
            busy = None
            if self.awake(c):
                pressing = [b for b in pile if b.at == c.id and b.weight > NOTICE]
                if choose := self.others.get(c.id) if c.id else self.choose:
                    busy = choose(self, c, pressing or pile) if pile else None
                elif pressing:
                    busy = self.habit(c, pressing)
            if busy and busy.at == c.id:
                self.carry(busy, c, self.load[c.id])
                if busy.at == c.id and busy.weight <= NOTICE and pressing == [busy]:      # it was their own, it is done, and there is nothing else
                    self.gone.add(c.id)
                else:
                    self.gone.discard(c.id)
            elif self.awake(c) and pressing:
                self.gone.discard(c.id)
            for b in pile:
                if b is not busy:
                    b.weight *= math.exp(b.pace * STEP / DAY)
        for c in self.c:
            pile = [b for b in piles.get(c.id, []) if b.at == c.id]
            if sum(b.weight for b in pile) > c.holds:
                self.snap(max(pile, key=lambda b: b.weight))
        if self.now % DAY == 0 and "heal" not in self.off:
            for c, ties in zip(self.c, self.first):
                for j in list(c.ties):
                    c.ties[j] += (ties.get(j, 0) - c.ties[j]) / HEAL
                    if j not in ties and abs(c.ties[j]) < DUST:
                        del c.ties[j]       # forgotten
        self.now += STEP

    def habit(self, c, pressing):
        """What anybody does: begin when enough presses, and go on until nothing does."""
        if c.id not in self.on and "begin" not in self.off:
            if sum(b.weight for b in pressing) < START * c.holds:
                return None
            self.on.add(c.id)
        busy = self.next(c, pressing)
        if not busy or not any(b.at == c.id and (b is not busy or b.weight > NOTICE * 1.5) for b in pressing):
            self.on.discard(c.id)       # nothing left, or nothing that gets anywhere
        return busy

    def next(self, c, pressing):
        """The heaviest first, ask when it gets nowhere, leave what nobody will take."""
        for b in sorted(pressing, key=lambda b: -b.weight):
            if self.useless(b, c) and b.path[-2] not in b.no and not self.closed(b.path[-2]) and self.hand(b, c, b.path[-2]):
                return b
            if b.tried < TRIES or self.hand(b, c):
                return b
        return None

    def carry(self, b, c, load):
        """Only the part that faces the carrier comes off. What is left has turned, and wants somebody else."""
        turn = b.way - c.way
        facing, aside = b.weight * math.cos(turn), b.weight * math.sin(turn)
        did = c.speed * STEP / 60 / (1 + load / c.holds)
        if facing > 0:
            facing = max(0, facing - did)
            b.weight, b.way = math.hypot(facing, aside), c.way + math.atan2(aside, facing)
            b.tried = 0 if facing else TRIES    # that was all one person can do
        else:
            b.weight += did * .1 * -math.cos(turn)
            b.tried += STEP
        if b.weight <= DUST or b.tried and b.weight <= NOTICE:      # done, or done enough. Then it is back the sooner
            self.log("done", b, c.id, b.home)
            self.learn(b, c.id)
            if "moved" not in self.off:
                b.first += MOVED * math.remainder(b.way - b.first, math.tau)
            b.weight, b.way, b.at, b.path, b.tried, b.no = max(DUST, b.weight), b.first, b.home, [b.home], 0, set()

    def closed(self, j):
        """Whether somebody is not to be had: they finished something of their own and nothing has weighed on them since."""
        return j in self.gone and "gone" not in self.off and j != 0 and j not in self.others     # at a desk there is somebody, in its hours

    def useless(self, b, c):
        """Whether somebody has only just got something and sees that they are no use for it. Their own they cannot refuse."""
        return not b.tried and b.home != c.id and math.cos(b.way - c.way) <= 0 and "back" not in self.off

    def _likes(self, c, j, b):
        """How much somebody would like to give this one that thing: what they were good for, as far as there is room."""
        if self.closed(j) or j in b.no:
            return 0
        t = c.ties.get(j, 0)
        good = abs(t) if "arrow" in self.off else (abs(t) + (t * cmath.rect(1, -b.way)).real) / 2
        if j == b.home and "home" not in self.off:
            good += HOME
        return good if "room" in self.off else good * max(0, 1 - self.load[j] / self.c[j].holds)

    def hand(self, b, c, to=None):
        if to is None and self.stray:
            if b.id not in self.thrown:     # one throw for each time it is somewhere, however long that lasts
                self.thrown[b.id] = self.dice.random() < self.stray
            if self.thrown[b.id]:
                there = [d.id for d in self.c if d is not c and d.id not in b.no and self.awake(d) and not self.closed(d.id) and self.load[d.id] < d.holds]
                if there and self.hand(b, c, self.dice.choice(there)):
                    return b
        open_to = [(w, -j) for j in {*c.ties, b.home} if j != c.id and (w := self._likes(c, j, b)) > .1] if to is None else []
        if to is None and not open_to and c.id in self.ask:
            open_to = [(min(1, abs(t)) * w, -j) for k, t in c.ties.items() for j in self.c[k].ties
                       if j != c.id and self.awake(self.c[j]) and (w := self._likes(self.c[k], j, b)) > 0]
        if to is None and not open_to:
            return None
        j = -max(open_to)[1] if to is None else to
        if not self.awake(self.c[j]) or self.engaged.get(j) == self.now:    # asleep, or somebody else is just handing over.
            return None                                                     # People wait for the one they trust, and try again
        self.engaged[j] = self.now
        if self.useless(b, c) and j == b.path[-2]:
            b.no.add(c.id)
        self.log("pass", b, c.id, j)
        b.asked.append((c.id, j, b.way))
        b.at, b.tried = j, 0
        b.path.append(j)
        self.load[c.id] -= b.weight
        self.load[j] += b.weight
        return b

    def learn(self, b, by=None):
        """by: who finished it. Nobody: it broke."""
        asked, b.asked = b.asked, []
        if "learn" in self.off:
            return
        for i, j, way in asked:
            j = j if by is None or "heard" in self.off else by
            if i != j:
                t = self.c[i].ties.get(j, 0)
                t += cmath.rect(-.4 * abs(t) if by is None else HEARD, way)
                self.c[i].ties[j] = t * min(1, 2 / abs(t)) if t else t

    def snap(self, b):
        c = self.c[b.at]
        self.log("break", b, None, b.at)
        self.learn(b)
        b.weight, b.tried, b.at, b.path, b.way, b.no = min(NOTICE, b.weight / 2), 0, b.home, [b.home], b.first, set()       # it lets at least half of the pressure out. The cause stays

    def run(self, days):
        end = self.now + days * DAY
        while self.now < end:
            self.step()
        return self


def page(seed=11, carriers=100, weeks=26):
    """One week of it, after half a year of the same, as a page that stands on its own."""
    import json
    from collections import Counter
    from pathlib import Path
    w = Beat(seed, carriers).run(weeks * 7)
    start, load = w.now, {c.id: [] for c in w.c}
    for n in range(7 * DAY // STEP):
        w.step()
        if n % 3 == 0:
            now = dict.fromkeys(load, 0)
            for b in w.b:
                now[b.at] += b.weight
            for c in w.c:
                load[c.id].append(round(now[c.id] / c.holds, 2))

    week = [[t - start, what, b, a, z, b] for t, what, b, a, z, _ in w.events if t >= start]
    calls = [e for e in week if e[1] == "pass" and e[4] == 0]
    before, again = set(), 0
    for e in calls:
        again += e[5] in before
        before.add(e[5])
    broke, heard = [e for e in week if e[1] == "break"], {b for _, what, b, _, z, _ in w.events if what == "pass" and z == 0}
    near = Counter(e[3] for e in calls)
    rest = sorted(range(1, carriers), key=lambda c: (-near[c], c))
    size = Counter(e[5] for e in week if e[1] != "done" and e[5] in {c[5] for c in calls} & {b[5] for b in broke}) or Counter(e[5] for e in week if e[1] != "done")
    roots = {e[5]: [w.b[e[5]].home, math.log(1 / DUST) / w.b[e[5]].pace] for e in week}
    data = {"len": 7 * DAY, "order": rest[1::2][::-1] + [0] + rest[::2], "load": load, "events": week, "roots": roots, "pick": size.most_common(1)[0][0] if size else None,
            "sums": [["times somebody came to the desk", len(calls)], ["of those, about something it had this week already", again], ["brought by somebody else than where it lives", sum(w.b[e[5]].home != e[3] for e in calls)],
                     ["breaks", len(broke)], ["of those, from something the desk has never heard of", sum(e[5] not in heard for e in broke)], ["things finished, mostly by whoever had them", sum(e[1] == "done" for e in week)]],
            "foot": f"Made by underfloor/beat.py, seed {seed}, week {weeks + 1}. Chance only decided who was who on the first day. The rules fit on two pages and do not contain one word about what any of it is."}
    return (Path(__file__).parent / "static" / "beat.html").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
