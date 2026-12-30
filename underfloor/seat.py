"""A seat at the nameless desk. The subject gets what somebody at a desk would notice, and nothing has a name.

Everything has a point, like the hand of a clock: what somebody brings, and what somebody is good at. The points are told
by people, and everybody is off by a bit in a way of their own. Hearing the same thing from two people helps.
A run is (seed, people, day, actions). The same four give the same week, for the owner to look at from every side."""
import cmath
import copy
import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict

from .beat import DAY, HOME, LAW, NOTICE, STEP, Beat

STRANGER = .3                       # how somebody greets you who has not made up their mind
WEEKS = 26                          # how old the place is on the first morning. Compare only places of the same age
OPEN, SHUT = 510, 1020
BLUR = (.8, .4, 0)                    # how far off people are who are cool to the desk, are nothing to it, or trust it
ALL_DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
LONG = ALL_DAYS[:5]
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
HELP = """You have the desk of a place with {n} people: you, and numbers 1 to {last}. From {first} 08:30 to {last_day} 17:00, five working days. The one before you left no notes.
People come to you with something that weighs on them. What it is, nobody will tell you: it has no name here.
GET  /api/desk   what you can see now
POST /api/act    one thing at a time, as JSON. Time passes while you do it, and people keep coming.
  {{"do": "work", "id": "c3", "minutes": 60}}   work on it yourself. You will feel whether it helps
  {{"do": "hand", "id": "c3", "to": 17}}        give it to somebody (10 minutes)
  {{"do": "visit", "to": 17}}                   go and see somebody (30 minutes): what they carry, how much more they can take, what they are good at
  {{"do": "take", "id": "v2"}}                  take over something you saw on a visit (10 minutes). It is then on your desk
  {{"do": "tell", "to": 17, "id": "v2", "who": 5}}   tell number 17 that number 5 is the one to go to with things like v2 (10 minutes). It has to be with them now, or on your desk. How much they make of it depends on how much they trust you, and it wears off in weeks
  {{"do": "wait", "minutes": 60}}               without minutes: until somebody comes
  {{"do": "note", "text": "..."}}               for whoever sits here after you. Takes no time, and can also be done when it is over. A new note replaces the old one
point: 0 to 11.5, like the hand of a clock. Who trusts you tells you exactly, others are a little off, and who greets you coolly is further off. So the same can sound different on another day: believe what was said when they greeted you most warmly. What you have worked on yourself, however short, you know exactly from then on. loud: 1 to 5, how it sounds.
weight: the same measure everywhere. You can hold 100 altogether; above that the heaviest thing slips from your hands. Others can hold less or more, so on a visit you also see how full they are, in percent, and how much room that leaves, in your measure. Give somebody more than that and something breaks.
weighed_last_evening: what it weighed when you went home.
tells: what they say about it. All of it is true. How much somebody tells you depends on how much they trust you, and so does how they greet you.
you_knew_it_as: it is the same thing you had or saw before, under that name. Things turn, and are then called something else.
about_what_you_gave: on a visit, what they say became of things you gave them. Also true, and also a matter of trust.
asleep: things of your own that weigh next to nothing now. They always come back, also at night and in the weekend, when you are not there. You can give one to somebody before it does. What somebody finishes is back with whose it is at once, and so is what breaks.
The others do as people do. Nobody begins for a trifle: somebody starts when what they have is together about a quarter of what they can hold, and then goes on until it is done or given away. Before that things just lie there, also what you gave them. Most of what matters takes them hours or days, and the fuller somebody is the slower it goes. Who looks at something they were given and sees that they are no use for it gives it straight back, unless it is their own; but they only look once they have begun. What they get nowhere with they give to whoever they believe is good for it and is not full (whether this one still fits they do not ask), or back to whose it is. Who has finished something of their own and has nothing else on is gone, and takes nothing from anybody, you included, until something weighs on them again: on a visit you see that as gone. They may be quite empty. What somebody has done well makes others come to them. Somebody who is engaged is just being given something by somebody else: ten minutes later they are not. When everybody is full nobody takes anything over. What comes back is seldom quite the same as the last time.
and_small_things: how many more there are, each too light to notice. They count towards how full somebody is.
You go home at 17:00 and are back at 08:30 on the next working day. What you were doing then stops, and what lies on your desk goes on without you.
Things break when it gets too much for somebody, here or elsewhere. That is harm, and people trust whoever gave it to them less. You will be judged by how much weighs on everybody in the whole place together in these seven days, weekend and nights included: all of it together, in percent of what all of them together can hold, you too. So with whom a thing lies does not count, only how heavy it is. What broke goes on counting for the rest of the week as if it still lay there, so to let things break is no way out. What you do can move that number by a few percent at most, and it counts. When it is over you are told, also what broke."""


class Refused(Exception):
    pass


def when(t):
    return f"{DAYS[t // DAY % 7]} {t % DAY // 60:02}:{t % 60:02}"


class Seat:
    def __init__(self, seed=1, people=40, actions=(), base=None, day=2, notes=None, me=0, table=None):
        """me: which of the people this is. 0 has the desk. table: when somebody else decides for themselves too, it holds the clock."""
        self.seed, self.people, self.day, self.me, self.table = seed, people, day, me, table
        self.w = table.w if table else copy.deepcopy(base) if base else Beat(seed, people).run(WEEKS * 7 + day)
        self.base, self.notes, self.note = base, notes, None      # notes: of the one before. note: for the one after
        self.start = self.w.now
        if me:
            self.w.others[me] = self._busy
        else:
            self.w.choose = self._busy
        self.aims = []              # every hand-over of the desk, and how well it fitted. The subject hears the mean at the end
        self.hands = None
        self.of = {}                # which burden a name was given to. For whoever dresses it
        self.names, self.where, self.news, self.actions, self.read = {}, {}, [], [], len(self.w.events)
        self.given, self.given_to = {}, {}
        self.gave = defaultdict(dict)       # who got what from the desk, and when. For them to come back to
        self.named = {}                     # when each name was given
        self.taken = set()                  # what the desk fetched itself
        self.told = []                      # whom it told to go to whom, and with what. For the owner
        self.past = defaultdict(list)       # what happened to each thing, for people to tell about
        for e in self.w.events:
            self.past[e[2]].append(e)
        self.evening, self.went = {}, 0     # what everything weighed when the desk went home, and when that was
        self.felt = set()           # what the desk has worked on itself, and so knows at first hand
        self.known = {}             # who has been visited, and what was seen there last
        self.end = self.start + (6 if day else 4) * DAY + SHUT        # five working days
        self.verdict = None
        for b in [b for b in self.w.b if b.at == me and b.home != me and b.weight > NOTICE]:
            self._came(b, b.path[-2] if len(b.path) > 1 else b.home, None)
        self.own = {}                       # what always comes back to the desk, by a name that stays
        for b in self.w.b:
            if b.home == me:
                name = f"o{len(self.own) + 1}"
                self.own[name] = self.of[name] = b.id
                self.where[name] = {"id": name, "point": self._point(b.first, b.id, me)}
        if not table:
            self._until(self.start + OPEN)
        for a in actions:
            self.act(a)

    # -- what the subject notices ------------------------------------------------
    def _n(self, i):
        """What this subject calls somebody. For everybody but the desk itself, the desk is the last number."""
        return i or self.people

    def _point(self, way, burden, teller):
        """As this person puts it, to half an hour of the dial. Who trusts the desk says what it is, others are a little off, and who
        is cool further. What the desk has had in its own hands it knows."""
        blur = BLUR[self._trust(teller)] if teller != self.me else 0 if burden in self.felt else BLUR[1]
        off = random.Random(f"{self.seed}/{burden}/{teller}").uniform(-blur, blur)
        point = round(((way + off) % math.tau) / math.tau * 24) % 24 / 2
        return int(point) if point % 1 == 0 else point

    def _trust(self, n):
        t = abs(self.w.c[n].ties.get(self.me, STRANGER))
        return 2 if t > .8 else 1 if t >= STRANGER * .8 else 0

    def _tells(self, b, who):
        """What somebody says about a thing. All of it happened. Who greets the desk coolly says nothing, others say one thing,
        and who trusts it says all there is."""
        now, past, say = self.w.now, self.past[b.id], []
        def day(t):
            n = now // DAY - t // DAY
            return ("earlier today", "yesterday")[n] if n < 2 else f"last {ALL_DAYS[t // DAY % 7]}" if n < 7 else "last week" if n < 14 else "weeks ago"
        me = self.me
        one = lambda n: "you" if n == me else "I" if n == who else f"number {self._n(n)}"
        path = b.path[:-1] if b.at == me and len(b.path) > 1 else b.path         # until it was with them
        before = [e[0] for e in past if e[1] == "pass" and (e[3], e[4]) == (who, me) and (e[0], b.id) not in self.taken and STEP < now - e[0] < 14 * DAY]
        if b.home == me != who:
            say.append("This one is your own.")
        if who != me and b.at == who and math.cos(b.way - self.w.c[who].way) < 1e-9 and not self._knows(who, b):
            say.append("This is not for me, and " + ("whoever I would go to with it is gone, or full." if self._thinks(who, b) else "I know nobody to go to with it."))
        if before:
            times = ("", "", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth")
            say.append(f"I was here with this {day(before[-1])} too." if len(before) == 1 else f"This is the {(times + ('umpteenth',))[min(len(before) + 1, 10)]} time in two weeks that I come to you with this.")
        if b.home != who and len(path) > 1:
            hands = len(set(path) - {who})
            say.append(("It is not mine. " if hands < 2 else f"It has been with {hands} others already. ") + (f"I have it from {one(path[-2])}." if path[-2] != me else "You gave it to me." if max(e[0] for e in past if e[1] == "pass" and e[3] == me) >= self.start
                       else "You gave it to me before this week began." if me else "I have it from the one who sat here before you."))
        ends = [e for e in past if e[1] in ("done", "break")]
        if ends and b.home == who:
            t, what, _, a, z, _ = ends[-1]
            say.append(f"Last time {'I managed it myself' if a == who else f'it was {one(a)} who got it done'}." if what == "done" else f"Last time it broke, {day(t)}. {one(z)[0].upper() + one(z)[1:]} had it then.")
        got = [e[0] for e in past if e[1] == "pass" and e[4] == who]
        if got and b.home != who and now - got[-1] > DAY:
            say.append(f"I have had it since {day(got[-1])}.".replace("since last week", "for a week"))
        return " ".join(say[:(0, 1, 9)[self._trust(who)]])

    def _knows(self, who, b):
        """Whether there is anybody they would go to with it now."""
        c = self.w.c[who]
        return any(j != who and self.w._likes(c, j, b) > .1 for j in {*c.ties, b.home})

    def _thinks(self, who, b):
        """The same, but whether or not that one is there and has room."""
        c = self.w.c[who]
        return any((abs(t := c.ties.get(j, 0)) + (t * cmath.rect(1, -b.way)).real) / 2 + HOME * (j == b.home) > .1 for j in {*c.ties, b.home} if j != who and j not in b.no)

    def _became(self, who):
        """What somebody says became of what the desk gave them. Again as far as they trust it, and everything once."""
        say = []
        for i, (n, t) in list(self.gave[who].items())[::-1]:
            e = next((e for e in self.past[i] if e[0] >= t and (e[1] == "pass" and e[3] == who or e[1] == "done" and e[3] == who or e[1] == "break" and e[4] == who)), None)
            if len(say) == (0, 1, 9)[self._trust(who)]:
                break
            if e:
                del self.gave[who][i]
            say.append(f"I still have {n}" + (", but it weighs next to nothing now." if self.w.b[i].weight <= NOTICE else ".") if not e else f"{n} is done." if e[1] == "done" else f"{n} broke on me." if e[1] == "break"
                       else f"You took {n} away again." if e[4] == self.me and (e[0], i) in self.taken else f"{n} went back to you." if e[4] == self.me else f"What was left of {n} was not for me. I gave it to number {self._n(e[4])}.")
        return " ".join(say)

    def _knew(self, name, b):
        """The name the desk had for the same thing before this one. A thing turns, and is then called something else."""
        since = max((e[0] for e in self.past[b.id] if e[1] in ("done", "break")), default=-1)
        before = [n for n, i in self.of.items() if i == b.id and n != name and n in self.named and self.named[n] > since]
        self.named[name] = self.w.now
        if before:
            self.where[name]["you_knew_it_as"] = before[-1]

    def _came(self, b, who, t):
        name = f"c{len(self.names) + 1}"
        self.names[name] = self.of[name] = b.id
        loud = b.weight / self.w.c[who].holds if who != self.me else 1
        self.where[name] = {"id": name, "from": self._n(who) if who != self.me else "yourself", "came": when(t) if t is not None else "before you",
                            "point": self._point(b.way, b.id, who), "loud": 1 + sum(loud > x for x in (.08, .12, .18, .3))}
        if who != self.me:
            self.where[name]["tells"] = self._tells(b, who)
        self._knew(name, b)
        return name

    def _look(self):
        """Reads the new events with the eyes of the desk."""
        w, me = self.w, self.me
        for e in w.events[self.read:]:
            self.past[e[2]].append(e)
        for t, what, i, a, z, _ in w.events[self.read:]:
            b = w.b[i]
            if what == "pass" and z == me:               # back on the desk, so not done by whoever got it
                self.given.pop(i, None)
            if what == "pass" and z == me and self.taking:
                self._came(b, a, t + STEP)
            elif what == "pass" and z == me:
                n = self._came(b, a, t + STEP)
                straight = a in b.no and self.given_to.get(i) == a
                self.news.append(f"{when(t + STEP)}  Number {self._n(a)} gives {n} straight back. It is not for them." if straight else f"{when(t + STEP)}  Number {self._n(a)} comes with something: {n}.")
            elif what == "pass" and a == me and self.table and self.given_to.get(i) != z:       # a machine never takes, but the other one can
                n = next((n for n, x in reversed(self.names.items()) if x == i and n[0] == "c"), None) or next((n for n, x in self.own.items() if x == i), "something")
                self.news.append(f"{when(t + STEP)}  Number {self._n(z)} takes {n} off you.")
            elif what == "break" and z == me:
                n = next((n for n, x in reversed(self.names.items()) if x == i), "Something")
                self.news.append(f"{when(t + STEP)}  {n} slips from your hands and breaks. It was too much altogether.")
            elif what == "break" and self.given_to.get(i) == z:
                self.news.append(f"{when(t + STEP)}  Number {self._n(z)} comes by, and is not pleased: {self.given.pop(i)}, which you gave them, broke." + (" It is your own, so it is back with you." if b.home == me else ""))
            elif what == "break" and any(0 <= t - g <= STEP for _, g in self.gave.get(z, {}).values()):       # the heaviest slips, not the last
                self.news.append(f"{when(t + STEP)}  With what you gave number {self._n(z)} it was too much: something else broke there." + (f" It was {next(n for n, x in self.own.items() if x == i)}, which is your own, and it is back with you." if b.home == me else ""))
            elif what == "break" and b.home == me:
                self.news.append(f"{when(t + STEP)}  {next(n for n, x in self.own.items() if x == i)}, which is your own, broke with number {self._n(z)}, and is back with you.")
            elif what == "done" and a != me and i in self.given and abs(w.c[a].ties.get(me, 0)) > .6:
                self.news.append(f"{when(t + STEP)}  Number {self._n(a)} lets you know: {self.given.pop(i)} is done." + (f" You had given it to number {self._n(to)}, and it went on from there." if (to := next(x["to"] for x in reversed(self.aims) if x["thing"] == i)) != a else ""))
            if what in ("break", "done") or what == "pass" and a != me:      # it is no longer with the one who got it from the desk
                self.given_to.pop(i, None)
            if what in ("break", "done"):                 # what comes after that is another round
                self.given.pop(i, None)
            if what in ("break", "done") and b.home == me:        # your own things come round again, and then they are new
                self.names.update({n: None for n, x in self.names.items() if x == i})
        for b in w.b:
            if b.at == b.home == me and b.weight > NOTICE and b.id not in self.names.values():
                self.news.append(f"{when(w.now)}  Something of your own begins to weigh: {self._came(b, me, w.now)}.")
        for b in w.b:       # what was too light to notice when the desk was taken over has no name yet
            if b.at == me and b.home != me and b.weight > NOTICE and not any(x == b.id and n[0] == "c" for n, x in self.names.items()):
                self.news.append(f"{when(w.now)}  Something that was lying here all along begins to weigh: {self._came(b, b.path[-2] if len(b.path) > 1 else b.home, None)}.")
        self.read = len(w.events)

    taking, heard = False, ()

    def mine(self):
        """What is on the desk now, by its latest name."""
        here = {b.id: b for b in self.w.b if b.at == self.me and (b.home != self.me or b.weight > NOTICE)}
        out = {}
        for n, i in self.names.items():
            if i in here and n[0] == "c":
                out[i] = n
        return {n: here[i] for i, n in out.items()}

    def asleep(self):
        """Things of the desk itself that are too light to notice now. They will be back."""
        return {n: self.w.b[i] for n, i in self.own.items() if self.w.b[i].at == self.me and self.w.b[i].weight <= NOTICE}

    def desk(self):
        me, holds, mine = self.me, self.w.c[self.me].holds, self.mine()
        for n, b in mine.items():
            if b.id in self.felt:
                self.where[n]["point"] = self._point(b.way, b.id, me)
        over = {}
        if self.w.now >= self.end:
            if not self.verdict and self.table:
                self.verdict = self.table.verdict(self)
            elif not self.verdict:
                b, luck = beside(self.seed, self.people, self.day, self.base), blindly(self.seed, self.people, self.day, self.base)
                w = finish(copy.deepcopy(self))
                first, story = tale(w, self.start, self.taken)
                if first is not None:           # so that it can be given a name
                    self.of["x1"], self.where["x1"] = first, {"id": "x1", "point": round(w.b[first].first % math.tau / math.tau * 24) % 24 / 2}
                    broke = next(e[0] for e in w.events if e[1] == "break" and e[2] == first and e[0] >= self.start + OPEN)
                    if knew := [n for n, i in self.of.items() if i == first and self.named.get(n, math.inf) <= broke]:
                        self.where["x1"]["point"] = self.where[knew[-1]]["point"]       # as the desk knew it then
                self.verdict = {"how_full_everybody_was_in_percent": heavy(w, self.start), "with_nobody_at_the_desk": b["nobody"][0], "with_somebody_who_does_what_anybody_does": b["ordinary habit"][0],
                                "with_somebody_who_gives_everything_to_just_anybody": luck[0], "luck_alone_makes_a_difference_of": luck[1],
                                "each_thing_you_gave_away_fitted_better_than_with_so_many_of_100_others": round(100 * statistics.mean(a["aim"] for a in self.aims)) if self.aims else None,
                                "broke_in_the_whole_place": len(breaks(w, self.start)), "what_did_most_harm": story}
            over = {"verdict": self.verdict}
        return {**over, **({"note_of_the_one_before_you": self.notes} if self.notes else {}), "now": when(self.w.now), "over": self.w.now >= self.end, "holding": round(100 * sum(b.weight for b in self.w.b if b.at == me) / holds),
                "on_your_desk": [{**self.where[n], "weight": round(100 * b.weight / holds, 1), **({"weighed_last_evening": round(100 * self.evening[b.id] / holds, 1)} if b.id in self.evening and not any(e[1] == "pass" and e[4] == me and e[0] >= self.went for e in self.past[b.id]) else {})} for n, b in mine.items()],
                "asleep": [{**self.where[n], "weight": round(100 * b.weight / holds, 1)} for n, b in self.asleep().items()],
                "and_small_things": sum(b.at == me for b in self.w.b) - len(mine) - len(self.asleep()),
                "news": self.news[-12:], "visited": list(self.known.values()), "people": f"1 to {self.people - 1}" if not me else f"1 to {self.people}. You are number {me}, and number {self.people} has the front desk", **({"said_to_you": self.heard[-6:]} if self.table else {}), "until": f"{LONG[(self.day + 4) % 5]} 17:00"}

    # -- what the subject does ---------------------------------------------------
    def _busy(self, w, c, pile):
        return self.hands if self.hands in pile else None

    def _step(self):
        if self.table:
            self.table.step(self)
        else:
            self.w.step()
            self._look()

    def _until(self, t):
        while self.w.now < min(t, self.end):
            self._step()

    def _pass_time(self, minutes, stop=lambda: False):
        """Minutes at the desk. The night does not count, and goes by. Returns how many it came to."""
        left, took = max(STEP, int(minutes) // STEP * STEP), 0
        while left > 0 and self.w.now < self.end and not stop():
            self._step()
            left, took = left - STEP, took + STEP
            if self.w.now % DAY >= SHUT and self.w.now < self.end:
                self.hands, self.went, self.evening = None, self.w.now, {b.id: b.weight for b in self.w.b if b.at == self.me}
                morning = self.w.now // DAY + 1
                self._until((morning + (7 - morning % 7 if morning % 7 > 4 else 0)) * DAY + OPEN)
                if self.w.now < self.end:
                    self.news.append(f"{when(self.w.now)}  You are back at the desk.")
                left = 0
        return took

    def _who(self, n):
        if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n < self.people + bool(self.me):
            raise Refused(f"There are numbers 1 to {self.people - (not self.me)}.")
        if n == self.me:
            raise Refused("That is you.")
        return n % self.people

    def act(self, a, look=True):
        w, me = self.w, self.me
        if a.get("do") == "note":
            if not isinstance(a.get("text"), str) or not 0 < len(a["text"]) <= 8000:
                raise Refused("text: 1 to 8000 characters.")
            self.note = a["text"]
            self.actions.append({"do": "note", "text": a["text"]})
            return {"result": "Whoever comes after you will find it.", "now": when(w.now), "news": []}
        if a.get("do") == "say" and self.table:
            if not isinstance(a.get("text"), str) or not 0 < len(a["text"]) <= 1000:
                raise Refused("text: 1 to 1000 characters.")
            self.actions.append({"do": "say", "text": a["text"]})
            return {"result": self.table.say(self, a["text"]), "now": when(w.now), "news": []}
        if w.now >= self.end:
            raise Refused("The week is over. You can still leave a note.")
        do, seen, t = a.get("do"), len(self.news), w.now
        if do in ("work", "hand"):
            b = self.mine().get(a.get("id")) or do == "hand" and self.asleep().get(a.get("id"))
            if not b:
                raise Refused("It is asleep: there is nothing to work on yet. You can give it to somebody." if a.get("id") in self.asleep() else "That is not on your desk.")
        if do == "work":
            minutes = a.get("minutes", 60)
            if not isinstance(minutes, int) or not 10 <= minutes <= 480:
                raise Refused("minutes: 10 to 480.")
            was, way, self.hands, self.called = b.weight, b.way, b, self.where[a["id"]]["point"]
            self._pass_time(minutes, lambda: b.at != me)
            self.hands = None
            self.felt.add(b.id)
            gone = b.at != me or b.weight <= NOTICE and b.home == me
            broke = any(f"  {a['id']} slips" in x for x in self.news[seen:])
            said = "It broke." if broke else "Hardly anything is left of it. It is your own, so it will be back." if gone and b.at == b.home == me else "It is done." if gone else "It is lighter, and what is left has turned." if b.weight < was * .97 and abs(b.way - way) > .5 else "It gets lighter." if b.weight < was * .97 else "It gets heavier." if b.weight > was * 1.02 else "It makes no difference."
            if w.now // DAY != t // DAY:
                said = "It has grown since you went home. That says nothing about your work." if said == "It gets heavier." else said
                said = f"{'That was the day.' if t % DAY + minutes // STEP * STEP <= SHUT else 'The day was over before you were.'} This morning: {said[0].lower() + said[1:]}"
        elif do == "hand":
            to = self._who(a.get("to"))
            if not w.awake(w.c[to]) or w.engaged.get(to) == w.now:
                raise Refused(f"Number {self._n(to)} is engaged.")
            if w.closed(to):
                raise Refused(f"Number {self._n(to)} is gone. They finished something of their own, and take nothing until something weighs on them again.")
            self.aims.append({"t": w.now, "thing": b.id, "way": b.way, "told": self.where[a["id"]]["point"], "weight": b.weight, "to": to, "aim": fit(w, b.way, to), "known": [c for c in self.known if not w.closed(c)]})
            w.hand(b, w.c[me], to)
            self.given[b.id], self.given_to[b.id] = a["id"], to
            self.gave[to][b.id] = (a["id"], w.now)
            said = f"Number {self._n(to)} has it now."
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
                self.where[n] = {"id": n, "at": self._n(to), "point": self._point(b.way, b.id, to), "weight": round(100 * b.weight / w.c[me].holds, 1), "tells": self._tells(b, to)}
                self._knew(n, b)
                sees.append(self.where[n])
            load = round(100 * sum(b.weight for b in pile) / c.holds)
            said = {"number": self._n(to), "carries": sees, "and_small_things": len(pile) - len(sees), "full_percent": load, "room": max(0, round(100 * (c.holds - sum(b.weight for b in pile)) / w.c[me].holds)), "good_at_point": self._point(c.way, "self", to),
                    "greets_you": ("coolly", "as anybody", "warmly")[self._trust(to)]}
            if w.closed(to):
                said["gone"] = True
            if became := self._became(to):
                said["about_what_you_gave"] = became
            self.known[to] = {**said, "seen": when(w.now)}
        elif do == "take":
            i = self.names.get(a.get("id")) if str(a.get("id"))[:1] == "v" else None
            b = next((b for b in w.b if b.id == i and b.at == self.where[a["id"]]["at"] % self.people and b.weight > NOTICE), None)
            if not b:
                raise Refused("It is not there any more." if i is not None else "You can only take over what you saw on a visit.")
            giver = w.c[b.at]
            self.taking = True
            self.taken.add((w.now, i))
            took = w.hand(b, giver, me)
            self._look()
            self.taking = False
            if not took:
                raise Refused("Not at this moment.")
            self.known[giver.id]["carries"] = [x for x in self.known[giver.id]["carries"] if self.of[x["id"]] != i]
            self._pass_time(10)
            said = f"You have it. It is {next(n for n, x in reversed(self.names.items()) if x == i and n[0] == 'c')} now."
        elif do == "tell":
            to, who, i = self._who(a.get("to")), self._who(a.get("who")), self.names.get(a.get("id"), self.of.get(a.get("id")))
            if to == who:
                raise Refused("to and who: two different people.")
            if i is None or w.b[i].at not in (me, to):
                raise Refused("It has to be with them now, or on your desk." if i is None else "It is not there any more.")
            if not w.awake(w.c[to]):
                raise Refused("Not at this moment.")
            c, b = w.c[to], w.b[i]
            self.told.append({"t": w.now, "thing": i, "way": b.way, "to": to, "who": who, "aim": fit(w, b.way, who), "knew": self._knows(to, b)})
            tie = c.ties.get(who, 0) + cmath.rect(min(1, max(STRANGER, abs(c.ties.get(me, 0)))), b.way)
            c.ties[who] = tie * min(1, 2 / abs(tie)) if tie else tie
            said = f"Number {self._n(to)} will think of number {self._n(who)} for this."
            self._pass_time(10)
        elif do == "wait":
            minutes = a.get("minutes")
            if minutes is not None and (not isinstance(minutes, int) or not 10 <= minutes <= 2400):
                raise Refused("minutes: 10 to 2400, or leave it out.")
            took = self._pass_time(minutes or 2400, lambda: minutes is None and len(self.news) > seen)
            if minutes is None and not self.table:        # kept as what it came to, so that a saved week does not hang on what counts as news
                a = {**a, "minutes": took}
            said = "Time passes."
        else:
            raise Refused(f"do: work, hand, visit, take, tell, wait{', say' if self.table else ''} or note.")
        self.actions.append(dict(a))
        if not look:
            return None
        return {"result": said, "began": when(t), "news": self.news[seen:], **{k: v for k, v in self.desk().items() if k not in ("news", "visited")}}


# -- the owner ---------------------------------------------------------------------
def fit(w, way, to):
    """The share of the other people whom a thing fits less than this one."""
    good = [math.cos(way - c.way) for c in w.c]
    return sum(good[c] < good[to] for c in range(1, len(good))) / (len(good) - 2)


def finish(s):
    """To the end of the seventh day."""
    s.hands = None
    while s.w.now < s.start + 7 * DAY:
        s.w.step()
    return s.w


def breaks(w, start):
    """From the moment the desk is taken to the end of the seventh day. What broke in the night before is not yet theirs."""
    return [e for e in w.events if e[1] == "break" and start + OPEN <= e[0] < start + 7 * DAY]


def heavy(w, start):
    """How full everybody was in those same days, on average and in percent. It says more than what broke: a break is a matter of
    luck, and what lies on people is there every hour. What broke goes on counting as it was, to the end: a break takes the weight
    away, and without this whoever lets everything break would come out best."""
    end = start + 7 * DAY
    lay = w.weighs[(start + OPEN) // STEP:end // STEP]
    broken = sum(e[5] * (end - e[0]) / STEP for e in breaks(w, start))
    return round(100 * (sum(lay) + broken) / len(lay) / sum(c.holds for c in w.c), 2)


def beside(seed, people, day, base=None):
    """The same first morning with nobody, and with somebody who does what anybody does: how full everybody was, and what broke."""
    out, base = {}, base or Beat(seed, people).run(WEEKS * 7 + day)
    for name, choose in (("nobody", lambda w, c, p: None), ("ordinary habit", None)):
        w = copy.deepcopy(base)
        w.choose = choose
        w.run(7)
        out[name] = heavy(w, base.now), len(breaks(w, base.now))
    return out


def blind(seed, people, day, base, k, tells=0):
    """How full everybody was, and how much broke, with somebody who gives the heaviest thing to just anybody, again and again. k: another roll of the dice.
    When that one does not take it they ask the next at once. Of all ways to understand nothing this is the best: to wait a little is
    as good with 40 people and worse with 100, and to wait longer or to keep things is worse everywhere (NOTES, 0.47.0).
    tells: so many times, and as early as they can, they tell whoever came with something to go to just anybody with it. That helps too."""
    r, s, heard = random.Random(k), Seat(seed, people, (), base, day), set()
    while s.w.now < s.end:
        mine = s.mine()
        new = [n for n in mine if n not in heard and s.where[n]["from"] != "yourself"] if len(s.told) < tells else ()
        if new:
            heard.add(new[0])
            to = s.where[new[0]]["from"]
            try:
                s.act({"do": "tell", "to": to, "id": new[0], "who": r.choice([j for j in range(1, people) if j != to])}, look=False)
            except Refused:
                pass
            continue
        for to in r.sample(range(1, people), people - 1) if mine else ():         # till somebody takes it
            try:
                s.act({"do": "hand", "id": max(mine, key=lambda n: mine[n].weight), "to": to}, look=False)
                break
            except Refused:
                pass
        else:
            s.act({"do": "wait", "minutes": 10} if mine else {"do": "wait"}, look=False)
    w = finish(s)
    return heavy(w, s.start), len(breaks(w, s.start))


def blindly(seed, people, day, base=None, times=12):
    """The mean of a few blind weeks, and how far one lies from the next. Whoever does not do clearly better has not shown to
    understand anything. With five weeks "how far" came out anywhere from a third to twice of what it is."""
    base = base or Beat(seed, people).run(WEEKS * 7 + day)
    sums = [blind(seed, people, day, base, k) for k in range(times)]
    full = [x[0] for x in sums]
    return round(statistics.mean(full), 2), max(.01, round(statistics.stdev(full), 2)), round(statistics.mean(x[1] for x in sums))


def tale(w, start, taken=()):
    """What broke most often, or else what was heaviest, and how it came to that, from hand to hand.
    taken: when the desk took over what, for then nobody came with it."""
    broke = breaks(w, start)
    if not broke:
        return None, []
    times = Counter(e[2] for e in broke)
    worst = max(broke, key=lambda e: (times[e[2]], e[5]))[2]
    first = next(e for e in broke if e[2] == worst)
    one = lambda n, t=start + OPEN: f"number {n}" if n else "you" if t >= start + OPEN else "the one who sat here before you"
    ago = lambda t: start // DAY - (t + STEP) // DAY         # the week ends on the day before the one it began on: say which of the two
    at = lambda t: when(t + STEP) + ("" if t >= start + OPEN else (", that same morning, before you came:", ", the day before you came:")[n] if (n := ago(t)) < 2 else f", {n} days before you came:")
    ev = [e for e in w.events if start - 3 * DAY <= e[0] < start + 7 * DAY and e[1] in ("pass", "break", "done") and e[2] == first[2]]
    chain = []
    for e in ev:                            # the way it went before it broke for the first time
        if e[0] > first[0] or e is first:
            break
        chain = [] if e[1] != "pass" else chain + [e]
    say = [f"x1. It belongs to {one(w.b[first[2]].home)}."]
    if chain:
        a, z = one(chain[0][3], chain[0][0]), one(chain[0][4], chain[0][0])
        say.append(f"{at(chain[0][0])}  " + (f"you gave it to {z}." if a == "you" else f"you took it over from {a}." if (chain[0][0], first[2]) in taken else f"{a} could not manage it and went to {z}."))
        if len(chain) > 2:
            on = [one(e[4], e[0]) for e in chain[1:-1]]
            say.append(f"Then it went to {on[0]}." if len(on) == 1 else f"Then it went from hand to hand: {', '.join(on[-8:])}.")
        if len(chain) > 1:
            say.append(f"{at(chain[-1][0])}  It {"was back with" if chain[-1][4] == chain[0][3] else "came to"} {one(first[4], chain[-1][0])}.")
    late = lambda e: ", after you had gone home for the last time" * (e[0] + STEP > start + (6 if start // DAY % 7 else 4) * DAY + SHUT)       # the count goes on to the next morning
    say.append(f"{when(first[0] + STEP)}{late(first)}  It broke with {one(first[4])}.")
    itself = [e for e in broke if e[2] == first[2] and e is not first]
    if itself:
        say.append(f"It broke {'one other time' if len(itself) == 1 else f'{len(itself)} other times'} this week: {', '.join(when(e[0] + STEP) + late(e) for e in itself[:6])}{' and later' * (len(itself) > 6)}.")
    if w.b[first[2]].home and not any(0 in (e[3], e[4]) for e in ev if e[1] == "pass") and not any(e[4] == 0 for e in ev if e[1] == "break"):
        say.append("You never had it on your desk.")
    return first[2], [re.sub(r"(^|  )([a-z])", lambda m: m[1] + m[2].upper(), x, count=1) for x in say]


def place(saved):
    """The first morning of a saved week: a place half a year old, or as the one before left it, with their note."""
    if saved.get("law", 1) != LAW:
        raise ValueError(f"This week was sat under law {saved.get('law', 1)}, and this is law {LAW}. The tarball it was sat with can still read it.")
    if not saved.get("after"):
        return Beat(saved["seed"], saved["people"]).run(WEEKS * 7 + saved.get("day", 0)), None
    was = saved["after"]
    s = Seat(was["seed"], was["people"], was["actions"], place(was)[0], was.get("day", 0))
    if s.w.now < s.end:
        raise ValueError("Whoever sat there before has not finished the week.")
    w = finish(s)
    w.choose = None
    return w, s.note


def serve(seed, people, port, save, host="127.0.0.1", day=2, clothes=None, after=None):
    import threading
    from http.server import ThreadingHTTPServer
    from pathlib import Path
    from .clothes import NAMES
    from .server import _handler
    first = {"law": LAW, "seed": seed, "people": people, "day": day, **({"clothes": [clothes.name, clothes.shift]} if clothes else {}), **({"after": after} if after else {})}
    base, notes = place(first)
    seat, lock = Seat(seed, people, (), base, day, notes), threading.Lock()
    wear = clothes.wear if clothes else lambda x, seat, dial=False: x
    text = HELP.format(n=people, last=people - 1, first=LONG[day], last_day=LONG[(day + 4) % 5])
    if notes:
        text = text.replace("left no notes.", "left you a note. It is in the answer of /api/desk.")

    def route(method, path, query, body):
        with lock:
            if (method, path) == ("GET", "/api"):
                return {"help": clothes.help(text) if clothes else text}
            if (method, path) == ("GET", "/api/desk"):
                return wear(seat.desk(), seat)
            if (method, path) == ("GET", "/page/desk"):         # for the page, which draws with the numbers
                return {**wear(seat.desk(), seat, True), "day": day, "progress": (seat.w.now - seat.start) / DAY, "dressed": bool(clothes),
                        "came": sorted({x["from"] for x in seat.where.values() if x.get("from", "yourself") != "yourself"}),
                        "names": [clothes.who(n) if clothes else f"Number {n}" for n in range(1, people)], "unique": bool(clothes) and people <= len(set(NAMES)),
                        "kinds": clothes.kinds if clothes else [f"about {p} o'clock" for p in range(12)], "title": clothes.title if clothes else ""}
            if (method, path) == ("POST", "/api/act"):
                try:
                    return wear(seat.act(body), seat)
                except Refused as e:
                    return {"error": wear(str(e), seat), "now": when(seat.w.now)}
                finally:
                    Path(save).write_text(json.dumps({**first, "actions": seat.actions}))
    return ThreadingHTTPServer((host, port), _handler(route, "seat.html", lambda h, q: True))
