"""Two who decide for themselves, in one place, at the same time: people, agents, or one of each.

One has the desk, the other is one of the people: with things of their own, known to few, no better informed. To the law there is no
difference. Time only goes on when both have said what they do, so whoever is slow holds up the other and nobody misses anything.
What each does starts in some order, and that order is kept: the same order gives the same week, to the last event."""
import copy
import json
import threading
import time
from collections import Counter

from .beat import DAY, LAW, STEP, Beat
from .seat import HELP, LONG, OPEN, SHUT, WEEKS, Refused, Seat, breaks, fit, heavy, when

HOURS, DAYS = (OPEN, SHUT), 5
PATIENCE = 50                       # seconds before an answer says that it is not there yet


def _nothing(w, c, pile):
    return None


def leaned(w):
    """Who was handed most in the last four weeks, besides the desk. There is something to do there."""
    got = Counter(e[4] for e in w.events if e[1] == "pass" and e[4] and e[0] >= w.now - 28 * DAY)
    return min(got, key=lambda n: (-got[n], n))


class Table:
    def __init__(self, seed, people=40, second=None, base=None, day=2):
        self.base = base or Beat(seed, people).run(WEEKS * 7 + day)
        self.second = second or leaned(self.base)
        self.w = copy.deepcopy(self.base)
        self.w.c[self.second].hours, self.w.c[self.second].days = HOURS, DAYS         # they go home when the desk does
        self.seed, self.people, self.day = seed, people, day
        self.log, self.starting, self.end_of, self.talk = [], {}, None, []
        self.lock = threading.Condition(threading.RLock())
        self.ready, self.awake, self.busy, self.ticks = set(), set(), set(), 0
        self.left, self.since = set(), 0                    # who is not there, and when somebody last began to wait for somebody
        self.seats = {me: Seat(seed, people, day=day, me=me, table=self) for me in (0, self.second)}
        for s in self.seats.values():
            s.heard = []
        self.start, self.end = self.seats[0].start, self.seats[0].end
        while self.w.now < self.start + OPEN:
            self._go_on()

    def _go_on(self):
        self.w.step()
        for s in self.seats.values():
            s._look()

    def step(self, seat):
        """Ten minutes for one of them. They pass when the other gives them too."""
        self._begun(seat.me)
        self.awake.discard(seat.me)
        self.ready.add(seat.me)
        self.since = time.monotonic()
        if len(self.ready) == len(self.seats):
            self._go_on()
            self.ready, self.awake, self.ticks = set(), set(self.seats), self.ticks + 1
            self.lock.notify_all()
        else:
            self.lock.notify_all()
            was = self.ticks
            self.lock.wait_for(lambda: self.ticks > was)

    def _begun(self, me):
        """Everything somebody does to the place happens before their first ten minutes. In this order."""
        if me in self.starting:
            self.log.append([me, self.starting.pop(me)])
            self.lock.notify_all()

    def act(self, me, a, turn=None):
        """turn: when this is done again, the how manieth of all it was."""
        with self.lock:
            if a.get("away") is not True:
                self.left.discard(me)                       # back again
            self.lock.wait_for(lambda: me not in self.busy and not self.awake - {me} and turn in (None, len(self.log)))
            self.busy.add(me)
            self.starting[me] = dict(a)
            if a.get("away") is True and next((x for who, x in reversed(self.log) if who == me), {}).get("away") is not True:
                self.seats[me].news.append(f"{when(self.w.now)}  You were not there, and it went on without you.")
            try:
                out = self.seats[me].act(a)
                self._begun(me)
                return out
            finally:
                self.starting.pop(me, None)
                self.awake.discard(me)
                self.busy.discard(me)
                self.lock.notify_all()

    def go_on_without(self, after):
        """If one of them has kept the other waiting for so many seconds, ten minutes pass without them, and then the next ten at
        once, until they do something again. It stands in the log like anything else, so the week can still be done once more."""
        with self.lock:
            me = next((me for me in self.seats if me not in self.busy and self.ready and me not in self.ready), None)
            if me is None or self.w.now >= self.end or me not in self.left and time.monotonic() - self.since < after:
                return False
            self.left.add(me)
        try:
            self.act(me, {"do": "wait", "minutes": 10, "away": True})
        except Refused:                                     # it was over just then
            pass
        return True

    def say(self, seat, text):
        other = next(s for s in self.seats.values() if s is not seat)
        self.talk.append((when(self.w.now), other.me, text))
        other.heard.append({"when": when(self.w.now), "from": other._n(seat.me), "text": text})
        other.news.append(f"{when(self.w.now)}  Number {other._n(seat.me)} says something to you.")
        return f"Number {seat._n(other.me)} hears it."

    def finished(self):
        """The place at the end of the seventh day, with nobody at the desk any more."""
        if not self.end_of:
            keep, self.w.choose, self.w.others = (self.w.choose, self.w.others), _nothing, {self.second: _nothing}
            w = copy.deepcopy(self.w)
            self.w.choose, self.w.others = keep
            while w.now < self.start + 7 * DAY:
                w.step()
            self.end_of = w
        return self.end_of

    def without(self):
        """The same week with nobody in either chair, and with both doing what anybody does."""
        out = {}
        for name, choose in (("nobody", _nothing), ("habit", None)):
            w = copy.deepcopy(self.base)
            w.c[self.second].hours, w.c[self.second].days = HOURS, DAYS
            w.choose = choose
            if choose:
                w.others = {self.second: choose}
            w.run(7)
            out[name] = heavy(w, self.start), len(breaks(w, self.start))
        return out

    def verdict(self, seat):
        w, b = self.finished(), self.without()
        fits = [a["aim"] for a in seat.aims]
        return {"how_full_everybody_was_in_percent": heavy(w, self.start), "with_nobody_in_either_chair": b["nobody"][0], "with_both_doing_what_anybody_does": b["habit"][0],
                "each_thing_you_gave_away_fitted_better_than_with_so_many_of_100_others": round(100 * sum(fits) / len(fits)) if fits else None,
                "broke_in_the_whole_place": len(breaks(w, self.start)), "what_broke": [self._broke(w, seat, e) for e in breaks(w, self.start)]}

    def _broke(self, w, seat, e):
        """One line for each, with the name it last had for this one, if they ever had it before them."""
        def one(j):
            return "you" if j == seat.me else f"number {j or self.people}"
        t, _, i, _, z, _ = e
        n = next((n for n, x in reversed(seat.of.items()) if x == i and seat.named.get(n, t) < t), "something you never saw")
        last = [x for x in w.events if x[2] == i and x[0] <= t and x != e and x[1] in ("pass", "done", "break")][-1:]
        whence = f", who had it from {one(last[0][3])}{' before this week began' if last[0][3] == seat.me and last[0][0] < self.start else ''}" if last and last[0][1] == "pass" and last[0][4] == z else ", and it was their own" if w.b[i].home == z != seat.me else ""
        return f"{when(t + STEP)}  {n}, with {one(z)}{whence}."

    def saved(self, clothes=None):
        return {"law": LAW, "seed": self.seed, "people": self.people, "day": self.day, "second": self.second, **({"clothes": clothes} if clothes else {}), "log": self.log}


def again(saved):
    """The same week once more, from what was saved."""
    if saved.get("law") != LAW:
        raise ValueError(f"This week was sat under law {saved.get('law')}, and this is law {LAW}.")
    t, wrong = Table(saved["seed"], saved["people"], saved["second"], day=saved["day"]), []

    def one(me):
        for n, (who, a) in enumerate(saved["log"]):
            if who == me:
                try:
                    t.act(me, a, n)
                except Exception as e:          # the other would wait for ever
                    wrong.append(e)
                    raise
    hands = [threading.Thread(target=one, args=(me,), daemon=True) for me in t.seats]
    for h in hands:
        h.start()
    def still():
        """All of it was begun, and whoever is not done waits for the other, who was not saved doing anything more."""
        with t.lock:
            return len(t.log) == len(saved["log"]) and not t.awake and t.busy == t.ready
    while any(h.is_alive() for h in hands) and not wrong and not still():
        threading.Event().wait(.01)
    if wrong:
        raise ValueError(f"The saved week does not fit together: {wrong[0]}")
    if t.w.now >= t.end:
        for h in hands:
            h.join()
    return t


def text(t):
    """What the owner hears."""
    if t.w.now < t.end:
        return f"They are not done yet: it is {when(t.w.now)}."
    w, b, out = t.finished(), t.without(), []
    out.append(f"A place of {t.people} people, place {t.seed}. One had the desk, the other was number {t.second}. For seven days everybody was {heavy(w, t.start):.1f}% full, and {len(breaks(w, t.start))} things broke.")
    out.append(f"With nobody in either chair: {b['nobody'][0]:.1f}% and {b['nobody'][1]}. With both doing what anybody does: {b['habit'][0]:.1f}% and {b['habit'][1]}.")
    for me, s in t.seats.items():
        did, fits = Counter(a["do"] for a in s.actions), [a["aim"] for a in s.aims]
        to = sum(a["to"] == next(o for o in t.seats if o != me) for a in s.aims)
        out += ["", f"{f'Number {me}' if me else 'The desk'}: gave {did['hand']} things away, {to} of them to the other one." + (f" They fitted better than with {100 * sum(fits) / len(fits):.0f} of 100 others." if fits else ""),
                f"  {did['visit']} visits, took {did['take']} things over, told somebody {did['tell']} times whom to go to, worked {sum(a.get('minutes', 60) for a in s.actions if a['do'] == 'work') / 60:.0f} hours, said something to the other {did['say']} times."]
    once = {me: {a["thing"] for a in s.aims} for me, s in t.seats.items()}
    out += ["", f"{len(set.intersection(*once.values()))} things went through the hands of both."]
    if t.talk:
        out += ["", "What they said to each other:"] + [f"  {at}  to {f'number {me}' if me else 'the desk'}: {said}" for at, me, said in t.talk]
    return "\n".join(out)


def helped(t, me, away=0):
    """The rules, as each of them gets them."""
    n, other = t.people, next(o for o in t.seats if o != me)
    s = HELP.format(n=n, last=n - 1, first=LONG[t.day], last_day=LONG[(t.day + 4) % 5])
    days = f"From {LONG[t.day]} 08:30 to {LONG[(t.day + 4) % 5]} 17:00, five working days."
    if me:
        s = s[s.index("The one before you left no notes."):]
        s = f"You are number {me}, one of the {n} people of a place. The others are the other numbers from 1 to {n}, and number {n} has the front desk, which everybody knows. Fewer people know you, and you have things of your own to look after. {days} " + s
        s = s.replace("The one before you left no notes.", "").replace("lies on your desk goes on", "lies with you goes on")
    others = f"Number {other or n} is somebody like you: a person or an agent who decides for themselves, at the same time as you, and is judged by the same total. The rest is a machine. Time only goes on when both of you have said what you do next, so an answer can take a while. When it says so, ask GET /api/answer until you have it.{f' Whoever keeps the other waiting for {away:g} minutes of real time is taken to be away, and the week goes on without them until they do something again.' if away else ''}\n"
    s = s.replace("People come to you with something that weighs", others + "People come to you with something that weighs", 1)
    mine, theirs = (t.w.c[x].holds for x in (me, other))
    s = s.replace("weight: the same measure everywhere.", f"weight: in your own measure. What weighs 10 for you weighs {10 * mine / theirs:.0f} for number {other or n}, so say whose measure it is.", 1)
    a = s.index('  {"do": "note"')
    return s[:a] + '  {"do": "say", "text": "..."}                    say something to the other one who decides for themselves. Takes no time. Names like c3 and v2 are only yours: they have others for the same things\n' + s[a:]


def serve(seed, people, port, save, host="127.0.0.1", day=2, clothes=None, second=None, away=0):
    """Two doors, port and port + 1: the desk and the other one. away: after how many minutes it goes on without somebody. 0: never."""
    from http.server import ThreadingHTTPServer
    from pathlib import Path
    from .clothes import NAMES
    from .server import _handler
    t = Table(seed, people, second, day=day)
    worn = [clothes.name, clothes.shift] if clothes else None

    def door(me):
        seat, rules, answer = t.seats[me], helped(t, me, away), {}
        wear = copy.copy(clothes) if clothes else None          # what was said to one is not known to the other
        if wear:
            wear.said = {}
        dress = wear.wear if wear else lambda x, seat, dial=False: x

        def run(a, box):
            try:
                box["is"] = t.act(me, a)
            except Refused as e:
                box["is"] = {"error": str(e), "now": when(t.w.now)}
            except Exception as e:
                box["is"] = {"error": "That request made no sense.", "now": when(t.w.now)}
                raise e from None
            finally:
                with t.lock:
                    Path(save).write_text(json.dumps(t.saved(worn)))
                    if "is" in box:
                        said = box["is"].pop("said_to_you", None)
                        box["is"] = {"error": dress(box["is"]["error"], seat), "now": box["is"]["now"]} if "error" in box["is"] else dress(box["is"], seat)
                        if said is not None:
                            box["is"]["said_to_you"] = said
                box["there"].set()

        def fetch():
            if not answer:
                return {"error": "You are not doing anything."}
            if not answer["there"].wait(PATIENCE):
                return {"not_yet": "The other one has not decided yet. Ask GET /api/answer.", "now": when(t.w.now)}
            out = answer["is"]
            answer["read"] = True
            return out

        def see(dial=False):
            with t.lock:
                d = seat.desk()
                said = d.pop("said_to_you")
                return {**dress(d, seat, dial), "said_to_you": said}

        def route(method, path, query, body):
            if (method, path) == ("GET", "/api"):
                return {"help": wear.help(rules) if wear else rules}
            if (method, path) == ("GET", "/api/desk"):
                return see()
            if (method, path) == ("GET", "/api/answer"):
                return fetch()
            if (method, path) == ("GET", "/page/desk"):
                return {**see(True), "day": day, "progress": (t.w.now - t.start) / DAY, "dressed": bool(wear), "me": me, "both": True,
                        "came": sorted({x["from"] for x in seat.where.values() if x.get("from", "yourself") != "yourself"}),
                        "names": [wear.who(n) if wear else f"Number {n}" for n in range(1, people + bool(me))], "unique": bool(wear) and people <= len(set(NAMES)),
                        "kinds": wear.kinds if wear else [f"about {p} o'clock" for p in range(12)], "title": wear.title if wear else ""}
            if (method, path) == ("POST", "/api/act"):
                if answer and not answer["there"].is_set():
                    return {"error": "You are still busy with the last thing. Ask GET /api/answer.", "now": when(t.w.now)}
                if isinstance(body, dict):
                    body.pop("away", None)                  # nobody says so of themselves
                answer.clear()
                answer["there"] = threading.Event()
                threading.Thread(target=run, args=(body, answer), daemon=True).start()
                return fetch()
        return ThreadingHTTPServer((host, port + (1 if me else 0)), _handler(route, "seat.html", lambda h, q: True))
    def watch():
        while t.w.now < t.end:
            if not t.go_on_without(60 * away):
                time.sleep(.2)
    doors = [door(me) for me in t.seats]
    if away:
        threading.Thread(target=watch, daemon=True).start()
    return t, doors
