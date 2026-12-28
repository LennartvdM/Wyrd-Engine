"""One law for everyday trouble. It does not know what any of it is.

There are burdens and there are carriers. A burden has a weight, a pace and a direction. A carrier has a little time, a
direction in which it is any use, a point at which it asks somebody else, and ties. Four things can happen:

  grow    a burden nobody is working on changes by its own pace. Nothing is ever quite finished, so what was put down
          starts again from almost nothing. That alone makes routines, each with a period of its own.
  carry   a carrier works on whatever presses most. Only the part that faces them comes off. What is left has turned and
          wants somebody else, unless it is too light to mention: then it is put down, and back the sooner. On what faces
          away, work makes it a little worse. The fuller the hands, the slower it goes.
  pass    what is too heavy for the one who has it goes to whoever helped before. They can take one thing at a time, and
          nothing in their sleep; people wait for the one they trust, and try again. Each time it is passed on again it
          weighs a bit more. Ties strengthen when it ends well and weaken when it does not, so people stop asking where
          asking did not help.
  refuse  who is over their limit already says no, and sooner to somebody whose things broke on them before. Asked in vain,
          people try somebody else next time. Only the desk cannot say no.
  break   when it is all together too much, the heaviest thing breaks. That is harm. The pieces land on everybody who
          leans on the one it broke on, turned a little, so they do not look like what they came from. Whoever it broke
          on can bear less from then on, and the thing itself is still there.

Time heals: ties and nerves drift back to what they were. What goes well is asked for more, what breaks is asked for less.
The desk is one of the carriers. Chance draws who is who on the first day and never speaks again."""
import math
import random
from dataclasses import dataclass, field

DAY, STEP = 1440, 10
SHARE = .1                          # how much of a break reaches somebody who leans on it with their whole weight
DUST = .02                          # what is left of a finished thing
NOTICE = .1                         # lighter than this and nobody looks at it
WEARY = .1                          # how much heavier it gets each time it is passed on again
STRANGER = .3                       # how much somebody is trusted who was never met
HEAL = 30                           # days it takes to get mostly over something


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


@dataclass
class Carrier:
    id: int
    way: float
    speed: float                    # weight per hour, when it is any use at all
    bears: float                    # heavier than this, and it asks somebody
    holds: float                    # more than this altogether, and the heaviest thing breaks
    ties: dict = field(default_factory=dict)
    hours: tuple = (7 * 60, 23 * 60)
    days: int = 7


class Beat:
    """events: (minute, what, burden, from, to, weight). Everything there is to know is in them."""

    def __init__(self, seed, carriers=40, each=4, choose=None, off=(), guard=0):
        r = random.Random(seed)
        self.now, self.events, self.choose, self.off, self.engaged, self.guard = 0, [], choose, set(off), {}, guard
        self.c = [Carrier(i, r.uniform(0, math.tau), r.lognormvariate(0, .4), r.lognormvariate(-.9, .7), r.lognormvariate(.5, .3)) for i in range(carriers)]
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
        self.first = [(c.bears, dict(c.ties)) for c in self.c]
        self.b, self.all = [], []           # all: also what is over, to look causes up in
        for i in range(carriers):
            for _ in range(each):
                period = math.exp(r.uniform(math.log(1), math.log(60)))      # what comes often you get good at; the rare thing may be anything
                self._new(i, math.exp(r.uniform(math.log(DUST), math.log(.3))), math.log(1 / DUST) / period, self.c[i].way + math.pi * r.uniform(-1, 1) * math.log(period) / math.log(60))

    def _new(self, at, weight, pace, way, cause=None):
        self.b.append(Burden(len(self.all), at, weight, pace, way, cause, at, [at], way))
        self.all.append(self.b[-1])

    def awake(self, c):
        return c.hours[0] <= self.now % DAY < c.hours[1] and self.now // DAY % 7 < c.days

    def log(self, what, b, a, z):
        self.events.append((self.now, what, b.id, a, z, b.weight))

    def step(self):
        piles = {}
        for b in self.b:
            piles.setdefault(b.at, []).append(b)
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
                self.carry(busy, c, sum(b.weight for b in pile))
            for b in pile:
                if b is not busy:
                    b.weight = max(DUST, b.weight * math.exp(b.pace * STEP / DAY)) if b.pace > 0 or b.weight > DUST else 0
        for c in self.c:
            pile = [b for b in piles.get(c.id, []) if b.at == c.id]
            if sum(b.weight for b in pile) > c.holds:
                self.snap(max(pile, key=lambda b: b.weight))
        if self.now % DAY == 0 and "heal" not in self.off:
            for c, (bears, ties) in zip(self.c, self.first):
                c.bears += (bears - c.bears) / HEAL
                for j in c.ties:
                    c.ties[j] += (ties[j] - c.ties[j]) / HEAL
        self.b = [b for b in self.b if b.weight > 0]
        self.now += STEP

    def habit(self, c, pressing):
        """What anybody does: the heaviest first, ask when it is too much or gets nowhere, leave what nobody will take."""
        for b in sorted(pressing, key=lambda b: -b.weight):
            if (b.weight > c.bears and len(b.path) == 1 or b.tried >= 60) and "pass" not in self.off and self.hand(b, c):
                return b
            if b.tried < 60:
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
            self.log("done", b, c.id, b.home)
            self.learn(b, 1.25)
            self.expect(b, 1.005)
            b.weight, b.way, b.at, b.path, b.tried = max(DUST, b.weight), b.first, b.home, [b.home], 0
            if b.cause is not None:         # a piece can be over. What it broke off cannot
                b.weight = 0

    def hand(self, b, c, to=None):
        open_to = [(w, -j) for j, w in c.ties.items() if j not in b.path[-2:] and w > .1]
        if to is None and not open_to:
            return None
        j = -max(open_to)[1] if to is None else to
        if not self.awake(self.c[j]) or self.engaged.get(j) == self.now:    # asleep, or somebody else is just handing over.
            return None                                                     # People wait for the one they trust, and try again
        self.engaged[j] = self.now
        if j and "refuse" not in self.off and not self.room(j, c.id, b.weight):
            c.ties[j] = max(.05, c.ties.get(j, STRANGER) * .9)      # asked in vain: next time perhaps somebody else.
            self.log("refuse", b, c.id, j)                          # Only the desk cannot say no. That is what makes it the desk
            return None
        self.log("pass", b, c.id, j)
        if len(b.path) > 1 and "weary" not in self.off:         # the first time you ask is free. After that it is the runaround
            b.weight *= 1 + WEARY
        b.at, b.tried = j, 0
        b.path.append(j)
        return b

    def room(self, j, giver, weight):
        """Hardly anybody says no in time: only when they are over their limit already, and sooner to somebody who burdened
        them before. guard makes everybody say no sooner: 0 is as people are, 1 is nobody takes on what they cannot hold."""
        c = self.c[j]
        full = sum(b.weight for b in self.b if b.at == j) + self.guard * weight
        return full <= c.holds * min(1, .4 + .6 * c.ties.get(giver, STRANGER) / STRANGER) * (1 - .4 * self.guard)

    def learn(self, b, by):
        if "learn" in self.off:
            return
        for i, j in zip(b.path, b.path[1:]):
            t = self.c[i].ties
            if j in t:
                t[j] = min(2, max(.05, t[j] * by))

    def expect(self, b, by):
        """What goes well is asked for a little more often, what breaks a good deal less. This is what keeps a place near its edge."""
        if "expect" not in self.off:
            b.pace *= by

    def snap(self, b):
        c = self.c[b.at]
        self.log("break", b, b.cause, b.at)
        self.learn(b, .6)
        if "resent" not in self.off and len(b.path) > 1 and b.path[-2] in c.ties:       # and whoever gave it to them will find out
            c.ties[b.path[-2]] = max(.05, c.ties[b.path[-2]] * .6)
        self.expect(b, .8)
        c.bears *= .9
        whole = b.weight
        b.weight, b.tried, b.at, b.path, b.way = (NOTICE if b.cause is None else 0), 0, b.home, [b.home], b.first     # a break lets the pressure out. The cause stays
        if "break" in self.off:
            return
        for other in self.c:                # it comes down on whoever leans on this one, as hard as they lean
            piece = whole * SHARE * other.ties.get(c.id, 0)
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
    week = [[t - start, what, b, a, z, root(b)] for t, what, b, a, z, _ in w.events if t >= start and what != "refuse"]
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
