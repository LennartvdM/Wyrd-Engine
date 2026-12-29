"""One law for everyday trouble. It does not know what any of it is.

There are burdens and there are carriers. A burden has a weight, a pace and a direction. A carrier has a little time, a
direction in which it is any use, a limit to what it can hold, and ties. Four things can happen:

  grow    a burden nobody is working on changes by its own pace. Nothing is ever quite finished, so what was put down
          starts again from almost nothing, and never quite the same: it has moved a little towards what was left of it.
          That alone makes routines, each with a period of its own.
  carry   a carrier works on whatever presses most. Only the part that faces them comes off. What is left has turned and
          wants somebody else, unless it is too light to mention: then it is put down, and back with whose it is the sooner.
          If they are asleep it waits where it is, for nothing reaches anybody in their sleep. On what faces away, work
          makes it a little worse. The fuller the hands, the slower it goes, and most of what matters takes days.
  pass    when somebody gets nowhere with it any more, it goes to whoever was good for this sort of thing before and is
          not full, or back to whose it is, who is always somebody one would ask. How heavy it is they do not consider.
          A tie is an arrow: how much, and for what. People can take one thing at a time, and nothing in their sleep; others wait for the one they want, and try again.
          When it ends well, everybody it went through hears who did it, and their arrow to that one grows that way,
          also if they had never met. When it breaks, the arrow to the one they gave it to shrinks. Time heals: slowly the arrows are again what they were.
  break   when it is all together too much, the heaviest thing breaks. That is harm. The pieces land on everybody who
          leans on the one it broke on, turned a little, so they do not look like what they came from. The thing itself
          is still there.

That is all. The desk is one of the carriers. Chance draws who is who on the first day and never speaks again.
Seven more rules have been in here. Taking them out made no difference, or made it better (NOTES, 0.29.0 and 0.42.0).
Taking out any of these does: `off` names them, for whoever wants to see. One does not: that what is finished waits for
whoever sleeps ("rest"). It goes when the law next changes, for a change makes every saved week unreadable (NOTES, 0.43.2)."""
import cmath
import math
import random
from dataclasses import dataclass, field

DAY, STEP = 1440, 10
LAW = 5                             # goes up when the law changes. A saved week can only be run by the law it was sat under
SHARE = .1                          # how much of a break reaches somebody who leans on it with their whole weight
DUST = .02                          # what is left of a finished thing
NOTICE = .1                         # lighter than this and nobody looks at it
MOVED = .15                         # how far what comes back has gone towards what was left of it
HEARD = .25                         # how much somebody counts for more once they have done it
PACE = .15                          # what somebody gets done in an hour at best. Most of what matters takes days
SOONEST, LATEST = 7, 180            # days before a finished thing weighs 1 again when nobody looks after it
HOME = .4                           # how far whose it is counts as somebody to go to, besides whom one trusts
HEAL = 30                           # days it takes to trust somebody again, mostly


@dataclass
class Burden:
    id: int
    at: int
    weight: float
    pace: float                     # growth per day, as an exponent. Below zero it goes away by itself
    way: float
    cause: int = None               # the burden it broke off
    home: int = None                # where it comes back to when it has been put down
    path: list = field(default_factory=list)
    first: float = 0                # the direction it had to begin with, and has again when it comes back
    tried: int = 0                  # minutes its carrier has been at it without getting anywhere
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

    def __init__(self, seed, carriers=40, each=6, choose=None, off=()):
        r = random.Random(seed)
        self.ways = []                      # the direction each thing had when its event happened, for the owner
        self.now, self.events, self.choose, self.off, self.engaged, self.load = 0, [], choose, set(off), {}, [0] * carriers
        self.c = [Carrier(i, r.uniform(0, math.tau), PACE * r.lognormvariate(0, .4), r.lognormvariate(.5, .3)) for i in range(carriers)]
        known = [r.lognormvariate(0, 1) for _ in self.c]            # some are leaned on by many, most by hardly anybody
        for c in self.c:
            while len(c.ties) < 4:
                j = r.choices(range(1, carriers), known[1:])[0]
                if j != c.id:
                    c.ties[j] = r.random()
            if c.id:
                c.ties[0] = r.uniform(.3, 1.2)
        desk = self.c[0]
        desk.hours, desk.days, desk.holds = (510, 1020), 5, 5
        desk.ties = {j: r.random() for j in range(1, carriers)}
        self.weighs = []                    # on everybody together, at every step
        self.b, self.all = [], []           # all: also what is over, to look causes up in
        for i in range(carriers):
            for _ in range(each):
                rare = r.random()           # what comes often you get good at; the rare thing may be anything
                period = SOONEST * (LATEST / SOONEST) ** rare
                self._new(i, math.exp(r.uniform(math.log(DUST), math.log(.3))), math.log(1 / DUST) / period, self.c[i].way + math.pi * r.uniform(-1, 1) * rare)
        for c in self.c:                    # what they take each other to be good for on the first day may be anything
            for j in c.ties:
                c.ties[j] *= cmath.rect(1, r.uniform(0, math.tau))
        self.first = [dict(c.ties) for c in self.c]

    def _new(self, at, weight, pace, way, cause=None):
        self.b.append(Burden(len(self.all), at, weight, pace, way, cause, at, [at], way))
        self.all.append(self.b[-1])

    def awake(self, c):
        return c.hours[0] <= self.now % DAY < c.hours[1] and self.now // DAY % 7 < c.days

    def log(self, what, b, a, z):
        self.events.append((self.now, what, b.id, a, z, b.weight))
        self.ways.append(b.way)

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
                pressing = [b for b in pile if b.weight > NOTICE]
                if c.id == 0 and self.choose:
                    busy = self.choose(self, c, pressing or pile) if pile else None
                elif pressing:
                    busy = self.habit(c, pressing)
            if busy and busy.at == c.id:
                self.carry(busy, c, self.load[c.id])
            for b in pile:
                if b is not busy:
                    b.weight = max(DUST, b.weight * math.exp(b.pace * STEP / DAY)) if b.pace > 0 or b.weight > DUST else 0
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
        self.b = [b for b in self.b if b.weight > 0]
        self.now += STEP

    def habit(self, c, pressing):
        """What anybody does: the heaviest first, ask when it gets nowhere, leave what nobody will take."""
        for b in sorted(pressing, key=lambda b: -b.weight):
            if b.tried < 60 or self.hand(b, c):
                return b
        return None

    def carry(self, b, c, load):
        """Only the part that faces the carrier comes off. What is left has turned, and wants somebody else."""
        turn = b.way - c.way
        facing, aside = b.weight * math.cos(turn), b.weight * math.sin(turn)
        did = c.speed * STEP / 60 / (1 + load)
        if facing > 0:
            facing = max(0, facing - did)
            b.weight, b.way = math.hypot(facing, aside), c.way + math.atan2(aside, facing)
            b.tried = 0 if facing else 60       # that was all one person can do
        else:
            b.weight += did * .1 * -math.cos(turn)
            b.tried += STEP
        if b.weight <= DUST or b.tried and b.weight <= NOTICE:      # done, or done enough. Then it is back the sooner
            to = b.home if self.awake(self.c[b.home]) or "rest" in self.off else c.id
            self.log("done", b, c.id, to)
            self.learn(b, c.id)
            if b.cause is None and "moved" not in self.off:
                b.first += MOVED * math.remainder(b.way - b.first, math.tau)
            b.weight, b.way, b.at, b.path, b.tried = max(DUST, b.weight), b.first, to, [b.home] if to == b.home else [b.home, to], 0
            if b.cause is not None:         # a piece can be over. What it broke off cannot
                b.weight = 0

    def _likes(self, c, j, b):
        """How much somebody would like to give this one that thing: what they were good for, as far as there is room."""
        t = c.ties.get(j, 0)
        good = abs(t) if "arrow" in self.off else (abs(t) + (t * cmath.rect(1, -b.way)).real) / 2
        if j == b.home and "home" not in self.off:
            good += HOME
        return good if "room" in self.off else good * max(0, 1 - self.load[j] / self.c[j].holds)

    def hand(self, b, c, to=None):
        open_to = [(w, -j) for j in {*c.ties, b.home} if j != c.id and (w := self._likes(c, j, b)) > .1] if to is None else []
        if to is None and not open_to:
            return None
        j = -max(open_to)[1] if to is None else to
        if not self.awake(self.c[j]) or self.engaged.get(j) == self.now:    # asleep, or somebody else is just handing over.
            return None                                                     # People wait for the one they trust, and try again
        self.engaged[j] = self.now
        self.log("pass", b, c.id, j)
        b.asked.append((c.id, j, b.way))
        b.at, b.tried = j, 0
        b.path.append(j)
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
        self.log("break", b, b.cause, b.at)
        self.learn(b)
        whole = b.weight
        b.weight, b.tried, b.at, b.path, b.way = (NOTICE if b.cause is None else 0), 0, b.home, [b.home], b.first     # a break lets the pressure out. The cause stays
        if "pieces" in self.off:
            return
        for other in self.c:                # it comes down on whoever leans on this one, as hard as they lean
            piece = whole * SHARE * abs(other.ties.get(c.id, 0))
            if piece >= NOTICE:
                self._new(other.id, piece, -abs(b.pace), b.way + (.9 if other.id % 2 else -.9), b.id)

    def run(self, days):
        end = self.now + days * DAY
        while self.now < end:
            self.step()
        return self


def page(seed=11, carriers=100, weeks=13):
    """One week of it, after a quarter of a year of the same, as a page that stands on its own."""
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

    def root(i):
        while w.all[i].cause is not None:
            i = w.all[i].cause
        return i
    week = [[t - start, what, b, a, z, root(b)] for t, what, b, a, z, _ in w.events if t >= start]
    calls = [e for e in week if e[1] == "pass" and e[4] == 0]
    before, again = set(), 0
    for e in calls:
        again += e[5] in before
        before.add(e[5])
    broke, heard = [e for e in week if e[1] == "break"], {root(b) for _, what, b, _, z, _ in w.events if what == "pass" and z == 0}
    near = Counter(e[3] for e in calls)
    rest = sorted(range(1, carriers), key=lambda c: (-near[c], c))
    size = Counter(e[5] for e in week if e[1] != "done" and e[5] in {c[5] for c in calls} & {b[5] for b in broke}) or Counter(e[5] for e in week if e[1] != "done")
    roots = {e[5]: [w.all[e[5]].home, math.log(1 / DUST) / w.all[e[5]].pace] for e in week}
    data = {"len": 7 * DAY, "order": rest[1::2][::-1] + [0] + rest[::2], "load": load, "events": week, "roots": roots, "pick": size.most_common(1)[0][0] if size else None,
            "sums": [["times somebody came to the desk", len(calls)], ["of those, about something it had this week already", again], ["brought by somebody else than where it lives", sum(w.all[e[5]].home != e[3] for e in calls)],
                     ["breaks", len(broke)], ["of those, from something the desk has never heard of", sum(e[5] not in heard for e in broke)], ["things finished, mostly by whoever had them", sum(e[1] == "done" for e in week)]],
            "foot": f"Made by underfloor/beat.py, seed {seed}, week {weeks + 1}. Chance only decided who was who on the first day. The rules fit on two pages and do not contain one word about what any of it is."}
    return (Path(__file__).parent / "static" / "beat.html").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
