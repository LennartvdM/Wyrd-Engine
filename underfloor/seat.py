"""A seat at the nameless desk. The subject gets what somebody at a desk would notice, and nothing has a name.

Everything has a point, like the hand of a clock: what somebody brings, and what somebody is good at. The points are told
by people, and everybody is off by a bit in a way of their own. Hearing the same thing from two people helps.
A run is (seed, people, day, actions). The same four give the same week, for the owner to look at from every side."""
import copy
import json
import math
import random
from collections import Counter

from .beat import DAY, NOTICE, STEP, Beat

STRANGER = .3                       # how somebody greets you who has not made up their mind
WEEKS = 13                          # how old the place is on the first morning. Compare only places of the same age
OPEN, SHUT = 510, 1020
LONG = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
HELP = """You have the desk of a place with {n} people: you, and numbers 1 to {last}. From {first} 08:30 to {last_day} 17:00, five working days. The one before you left no notes.
People come to you with something that weighs on them. What it is, nobody will tell you: it has no name here.
GET  /api/desk   what you can see now
POST /api/act    one thing at a time, as JSON. Time passes while you do it, and people keep coming.
  {{"do": "work", "id": "c3", "minutes": 60}}   work on it yourself. You will feel whether it helps
  {{"do": "hand", "id": "c3", "to": 17}}        give it to somebody (10 minutes)
  {{"do": "visit", "to": 17}}                   go and see somebody (30 minutes): what they carry, how much more they can take, what they are good at
  {{"do": "take", "id": "v2"}}                  take over something you saw on a visit (10 minutes). It is then on your desk
  {{"do": "wait", "minutes": 60}}               without minutes: until somebody comes
point: 0 to 11, like the hand of a clock. As told by whoever told you, so not exact. loud: 1 to 5, how it sounds.
weight: the same measure everywhere. You can hold 100 altogether; above that the heaviest thing slips from your hands. Others can hold less or more, so on a visit you also see how full they are, in percent.
and_small_things: how many more there are, each too light to notice. They count towards how full somebody is.
You go home at 17:00 and are back at 08:30 on the next working day. What you were doing then stops, and what lies on your desk goes on without you.
Things break when it gets too much for somebody, here or elsewhere. Then others suffer too. You will be judged by how little breaks in the whole place in these seven days, weekend and nights included, whether you heard of it or not. When it is over you are told."""


class Refused(Exception):
    pass


def when(t):
    return f"{DAYS[t // DAY % 7]} {t % DAY // 60:02}:{t % 60:02}"


class Seat:
    def __init__(self, seed=1, people=40, actions=(), base=None, day=2):
        self.seed, self.people, self.day = seed, people, day
        self.w = copy.deepcopy(base) if base else Beat(seed, people).run(WEEKS * 7 + day)
        self.start, self.w.choose = self.w.now, self._busy
        self.hands = None
        self.of = {}                # which burden a name was given to. For whoever dresses it
        self.names, self.where, self.news, self.actions, self.read = {}, {}, [], [], len(self.w.events)
        self.given, self.given_to = {}, {}
        self.felt = set()           # what the desk has worked on itself, and so knows at first hand
        self.known = {}             # who has been visited, and what was seen there last
        self.end = self.start + (6 if day else 4) * DAY + SHUT        # five working days
        self.verdict = None
        for b in [b for b in self.w.b if b.at == 0 and b.home and b.weight > NOTICE]:
            self._came(b, b.path[-2] if len(b.path) > 1 else b.home, None)
        self._until(self.start + OPEN)
        for a in actions:
            self.act(a)

    # -- what the subject notices ------------------------------------------------
    def _point(self, way, burden, teller):
        """As this person puts it. Always the same from the same mouth, and never quite right."""
        off = random.Random(f"{self.seed}/{burden}/{teller}").uniform(-.8, .8)
        return round(((way + off) % math.tau) / math.tau * 12) % 12

    def _came(self, b, who, t):
        name = f"c{len(self.names) + 1}"
        self.names[name] = self.of[name] = b.id
        loud = b.weight / self.w.c[who].holds if who else 1
        self.where[name] = {"id": name, "from": who or "yourself", "came": when(t) if t is not None else "before you",
                            "point": self._point(b.way, b.id, who), "loud": 1 + sum(loud > x for x in (.08, .12, .18, .3))}
        return name

    def _look(self):
        """Reads the new events with the eyes of the desk."""
        w = self.w
        for t, what, i, a, z, _ in w.events[self.read:]:
            b = w.all[i]
            if what == "pass" and z == 0 and self.taking:
                self._came(b, a, t + STEP)
            elif what == "pass" and z == 0:
                n = self._came(b, a, t + STEP)
                self.news.append(f"{when(t + STEP)}  Number {a} comes with something: {n}.")
            elif what == "break" and z == 0:
                n = next((n for n, x in reversed(self.names.items()) if x == i), "Something")
                self.news.append(f"{when(t + STEP)}  {n} slips from your hands and breaks. It was too much altogether.")
            elif what == "break" and self.given_to.get(i) == z:
                self.news.append(f"{when(t + STEP)}  Number {z} comes by, and is not pleased: {self.given.pop(i)}, which you gave them, broke.")
            elif what == "done" and a and i in self.given and w.c[a].ties.get(0, 0) > .6:
                self.news.append(f"{when(t + STEP)}  Number {a} lets you know: {self.given.pop(i)} is done.")
            if what in ("break", "done") or what == "pass" and a:      # it is no longer with the one who got it from the desk
                self.given_to.pop(i, None)
            if what in ("break", "done") and not b.home:        # your own things come round again, and then they are new
                self.names.update({n: None for n, x in self.names.items() if x == i})
        for b in w.b:
            if b.at == b.home == 0 and b.weight > NOTICE and b.id not in self.names.values():
                self.news.append(f"{when(w.now)}  Something of your own begins to weigh: {self._came(b, 0, w.now)}.")
        self.read = len(w.events)

    taking = False

    def mine(self):
        """What is on the desk now, by its latest name."""
        here = {b.id: b for b in self.w.b if b.at == 0 and (b.home or b.weight > NOTICE)}
        out = {}
        for n, i in self.names.items():
            if i in here and n[0] == "c":
                out[i] = n
        return {n: here[i] for i, n in out.items()}

    def desk(self):
        holds, mine = self.w.c[0].holds, self.mine()
        for n, b in mine.items():
            if b.id in self.felt:
                self.where[n]["point"] = self._point(b.way, b.id, 0)
        over = {}
        if self.w.now >= self.end:
            if not self.verdict:
                b = beside(self.seed, self.people, self.day)
                self.verdict = {"broke_in_the_whole_place": len(breaks(finish(copy.deepcopy(self)), self.start)), "with_nobody_at_the_desk": b["nobody"], "with_somebody_who_does_what_anybody_does": b["ordinary habit"]}
            over = {"verdict": self.verdict}
        return {**over, "now": when(self.w.now), "over": self.w.now >= self.end, "holding": round(100 * sum(b.weight for b in self.w.b if b.at == 0) / holds),
                "on_your_desk": [{**self.where[n], "weight": round(100 * b.weight / holds, 1)} for n, b in mine.items()],
                "and_small_things": sum(b.at == 0 for b in self.w.b) - len(mine),
                "news": self.news[-12:], "visited": list(self.known.values()), "people": f"1 to {self.people - 1}", "until": f"{LONG[(self.day + 4) % 5]} 17:00"}

    # -- what the subject does ---------------------------------------------------
    def _busy(self, w, c, pile):
        return self.hands if self.hands in pile else None

    def _until(self, t):
        while self.w.now < min(t, self.end):
            self.w.step()
            self._look()

    def _pass_time(self, minutes, stop=lambda: False):
        """Minutes at the desk. The night does not count, and goes by."""
        left = max(STEP, int(minutes) // STEP * STEP)
        while left > 0 and self.w.now < self.end and not stop():
            self.w.step()
            self._look()
            left -= STEP
            if self.w.now % DAY >= SHUT and self.w.now < self.end:
                self.hands = None
                morning = self.w.now // DAY + 1
                self._until((morning + (7 - morning % 7 if morning % 7 > 4 else 0)) * DAY + OPEN)
                if self.w.now < self.end:
                    self.news.append(f"{when(self.w.now)}  You are back at the desk.")
                left = 0

    def _who(self, n):
        if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n < self.people:
            raise Refused(f"There are numbers 1 to {self.people - 1}.")
        return n

    def act(self, a):
        w = self.w
        if w.now >= self.end:
            raise Refused("The week is over.")
        do, seen, t = a.get("do"), len(self.news), w.now
        if do in ("work", "hand"):
            b = self.mine().get(a.get("id"))
            if not b:
                raise Refused("That is not on your desk.")
        if do == "work":
            minutes = a.get("minutes", 60)
            if not isinstance(minutes, int) or not 10 <= minutes <= 480:
                raise Refused("minutes: 10 to 480.")
            was, way, self.hands, self.called = b.weight, b.way, b, self.where[a["id"]]["point"]
            self._pass_time(minutes, lambda: b.at != 0)
            self.hands = None
            self.felt.add(b.id)
            gone = b.at != 0 or b.weight <= NOTICE and not b.home or b.weight == 0
            broke = any(f"  {a['id']} slips" in x for x in self.news[seen:])
            said = "It broke." if broke else "Hardly anything is left of it. It is your own, so it will be back." if gone and b.at == b.home == 0 else "It is done." if gone else "It is lighter, and what is left has turned." if b.weight < was * .97 and abs(b.way - way) > .5 else "It gets lighter." if b.weight < was * .97 else "It gets heavier." if b.weight > was * 1.02 else "It makes no difference."
        elif do == "hand":
            to = self._who(a.get("to"))
            if not w.awake(w.c[to]) or w.engaged.get(to) == w.now:
                raise Refused(f"Number {to} is engaged.")
            w.hand(b, w.c[0], to)
            self.given[b.id], self.given_to[b.id] = a["id"], to
            said = f"Number {to} has it now."
            self._look()
            self._pass_time(10)
        elif do == "visit":
            to = self._who(a.get("to"))
            self._pass_time(30)
            c, pile = w.c[to], [b for b in w.b if b.at == to]
            sees = []
            for b in sorted((b for b in pile if b.weight > NOTICE), key=lambda b: -b.weight):
                n = f"v{sum(k[0] == 'v' for k in self.names) + 1}"
                self.names[n] = self.of[n] = b.id
                self.where[n] = {"id": n, "at": to, "point": self._point(b.way, b.id, to), "weight": round(100 * b.weight / w.c[0].holds, 1)}
                sees.append(self.where[n])
            load = round(100 * sum(b.weight for b in pile) / c.holds)
            said = {"number": to, "carries": sees, "and_small_things": len(pile) - len(sees), "full_percent": load, "good_at_point": self._point(c.way, "self", to),
                    "greets_you": "warmly" if c.ties.get(0, STRANGER) > .8 else "as anybody" if c.ties.get(0, STRANGER) >= STRANGER * .8 else "coolly"}
            self.known[to] = {**said, "seen": when(w.now)}
        elif do == "take":
            i = self.names.get(a.get("id")) if str(a.get("id"))[:1] == "v" else None
            b = next((b for b in w.b if b.id == i and b.at == self.where[a["id"]]["at"] and b.weight > NOTICE), None)
            if not b:
                raise Refused("It is not there any more." if i is not None else "You can only take over what you saw on a visit.")
            giver = w.c[b.at]
            self.taking = True
            took = w.hand(b, giver, 0)
            self._look()
            self.taking = False
            if not took:
                raise Refused("Not at this moment.")
            self._pass_time(10)
            said = f"You have it. It is {next(n for n, x in reversed(self.names.items()) if x == i and n[0] == 'c')} now."
        elif do == "wait":
            minutes = a.get("minutes")
            if minutes is not None and (not isinstance(minutes, int) or not 10 <= minutes <= 2400):
                raise Refused("minutes: 10 to 2400, or leave it out.")
            self._pass_time(minutes or 2400, lambda: minutes is None and len(self.news) > seen)
            said = "Time passes."
        else:
            raise Refused("do: work, hand, visit, take or wait.")
        self.actions.append(dict(a))
        return {"result": said, "began": when(t), "news": self.news[seen:], **{k: v for k, v in self.desk().items() if k not in ("news", "visited")}}


# -- the owner ---------------------------------------------------------------------
def root(w, i):
    while w.all[i].cause is not None:
        i = w.all[i].cause
    return w.all[i]


def finish(s):
    """To the end of the seventh day."""
    s.hands = None
    while s.w.now < s.start + 7 * DAY:
        s.w.step()
    return s.w


def breaks(w, start):
    return [e for e in w.events if e[1] == "break" and start <= e[0] < start + 7 * DAY]


def beside(seed, people, day, base=None):
    """The same first morning with nobody, and with somebody who does what anybody does."""
    out, base = {}, base or Beat(seed, people).run(WEEKS * 7 + day)
    for name, choose in (("nobody", lambda w, c, p: None), ("ordinary habit", None)):
        w = copy.deepcopy(base)
        w.choose = choose
        out[name] = len(breaks(w.run(7), base.now))
    return out


def soured(w, start, broke):
    """What the desk gave away and broke on the very one who took it."""
    last, n = {}, 0
    for e in w.events:
        if e[0] < start:
            continue
        if e[1] == "pass":
            last[e[2]] = e[3]
        elif e[1] in ("break", "done"):
            n += e[1] == "break" and last.get(e[2]) == 0 and e[4] != 0
            last.pop(e[2], None)
    return n


def report(saved):
    day = saved.get("day", 0)
    base = Beat(saved["seed"], saved["people"]).run(WEEKS * 7 + day)
    s = Seat(saved["seed"], saved["people"], saved["actions"], base, day)
    w = finish(s)
    broke, others = breaks(w, s.start), beside(saved["seed"], saved["people"], day, base)
    late = sum((e[0] // DAY) % 7 > 4 for e in broke)
    heard = {root(w, i).id for t, what, i, a, z, _ in w.events if what == "pass" and z == 0 and t >= s.start}
    away = Counter(root(w, e[2]).id for e in broke)
    lines = [f"Broke this week: {len(broke)}.  The same week with nobody: {others['nobody']}, with ordinary habit: {others['ordinary habit']}.",
             f"At the desk itself: {sum(e[4] == 0 for e in broke)}.  From something the desk had in its hands this week: {sum(root(w, e[2]).id in heard for e in broke)}.",
             f"In the weekend: {late}.  Broke on somebody straight from the desk: {soured(w, s.start, broke)}x.",
             "What did it:  " + ", ".join(f"{a} {n}x" for a, n in Counter(x["do"] for x in saved["actions"]).most_common())]
    for i, n in away.most_common(8):
        r = w.all[i]
        lines.append(f"  {n:2} from one that lives with number {r.home}, truly points to {r.way % math.tau / math.tau * 12:.1f} and is back every {math.log(50) / r.pace:.1f} days. " + ("The desk had it." if i in heard else "The desk never saw it."))
    return "\n".join(lines)


def serve(seed, people, port, save, host="127.0.0.1", day=2, clothes=None):
    import threading
    from http.server import ThreadingHTTPServer
    from pathlib import Path
    from .server import _handler
    seat, lock = Seat(seed, people, day=day), threading.Lock()
    wear = clothes.wear if clothes else lambda x, seat, dial=False: x
    text = HELP.format(n=people, last=people - 1, first=LONG[day], last_day=LONG[(day + 4) % 5])

    def route(method, path, query, body):
        with lock:
            if (method, path) == ("GET", "/api"):
                return {"help": clothes.help(text) if clothes else text}
            if (method, path) == ("GET", "/api/desk"):
                return wear(seat.desk(), seat)
            if (method, path) == ("GET", "/page/desk"):         # for the page, which draws with the numbers
                return {**wear(seat.desk(), seat, True), **({"kinds": clothes.kinds, "title": clothes.title} if clothes else {})}
            if (method, path) == ("POST", "/api/act"):
                try:
                    return wear(seat.act(body), seat)
                except Refused as e:
                    return {"error": wear(str(e), seat), "now": when(seat.w.now)}
                finally:
                    Path(save).write_text(json.dumps({"seed": seed, "people": people, "day": day, "actions": seat.actions}))
    return ThreadingHTTPServer((host, port), _handler(route, "seat.html", lambda h, q: True))
