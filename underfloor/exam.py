"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
What counts is how full everybody was in those seven days (`seat.heavy`). What broke is told too, but it is mostly luck.
The desks are five of 100 places, and of 40 with 100 people, chosen before anybody sat there, because it makes most difference
there whether everything goes to just anybody or to who is good for it and has room for it. They were chosen so that no way to
understand nothing (ask the next at once, or come back in ten minutes, or in thirty) does better there than the one in the book.
BLIND says how full everybody was in sixty blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well.
Whoever knows everything beats all of them, and an empty desk none.

With 100 people a first week tells nothing about good sense: an orderly script that sees what a subject sees does worse than blind
in it, and in a second week no better, unless it remembers whom it met. Then it beats 81 of 100. So there it is the second week that counts.

A first week is mostly getting to know people. A second one, at the same desk as somebody left it, shows what a subject does with what
it knows, or with a note. Every such morning is another, so there is no book for it: the judge sits sixty blind weeks there itself."""
import math
import random
from multiprocessing import Pool

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, blind, breaks, finish, heavy, place

DESKS = {40: (9814, 9858, 9847, 9815, 9811), 100: (9915, 9906, 9930, 9918, 9905)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL, GONE = 2.5, 80, 240      # for `sensible`: hours on the dial, percent of the desk, and minutes before it tries somebody again who was gone
SENSIBLE = {40: 80, 100: 30}          # of 100 blind weeks, what `sensible` beats on average (60 weeks each)
TELLS = 63                            # what somebody blind beats who also tells just anybody to go to just anybody (40 people)
REMEMBERS = {40: 92, 100: 81}         # what it beats in a second week if it still knows whom it met in the first (20 weeks each)
GIVES = {40: 96, 100: 119}            # how many things it gives away in a week
BLIND = {
    9814: (32.8, 30.39, 30.5, 28.09, 26.37, 31.04, 31.79, 30.46, 28.56, 30.4, 30.97, 28.57, 30.04, 28.61, 29.97, 30.06, 29.67, 28.61, 31.56, 28.67, 31.96, 31.27, 32.04, 31.3, 28.85, 30.39, 30.22, 31.6, 28.63, 29.01, 29.41, 30.38, 30.14, 26.59, 33.08, 29.84, 32.89, 29.73, 29.37, 28.64, 29.51, 29.32, 30.9, 29.83, 33.19, 28.59, 29.79, 32.38, 29.79, 30.01, 30.55, 31.38, 29.12, 29.2, 27.66, 31.43, 29.9, 28.04, 29.88, 30.83),
    9858: (28.85, 30.32, 29.28, 30.13, 28.05, 29.1, 31.29, 32.36, 32.72, 30.46, 28.73, 28.79, 32.16, 27.67, 29.0, 27.85, 32.56, 31.09, 28.62, 29.49, 28.5, 29.92, 30.15, 28.09, 29.09, 31.04, 31.2, 29.52, 29.85, 29.47, 29.73, 32.11, 27.58, 27.55, 30.84, 29.08, 29.87, 29.13, 28.02, 29.1, 30.92, 30.27, 32.14, 28.39, 32.47, 28.59, 31.03, 28.96, 29.06, 30.89, 31.01, 27.55, 30.49, 29.36, 31.65, 29.74, 28.88, 30.24, 28.41, 31.94),
    9847: (28.16, 28.39, 29.4, 27.71, 28.63, 28.08, 28.83, 27.44, 27.96, 28.44, 28.26, 26.43, 27.59, 25.87, 25.69, 27.64, 26.53, 27.09, 27.08, 28.28, 27.91, 25.88, 28.4, 28.37, 28.74, 28.35, 27.99, 26.43, 27.61, 25.82, 25.73, 27.07, 26.96, 27.75, 27.14, 25.67, 26.23, 28.22, 27.97, 26.13, 29.26, 25.81, 27.09, 27.45, 27.65, 28.08, 26.77, 25.55, 28.14, 28.42, 26.72, 24.55, 24.95, 28.46, 28.46, 28.67, 28.04, 28.5, 27.48, 26.52),
    9815: (49.26, 47.01, 50.09, 49.38, 50.48, 47.72, 48.21, 51.84, 48.35, 51.54, 50.8, 51.28, 49.29, 50.78, 49.83, 49.05, 49.58, 48.28, 47.61, 47.71, 49.16, 49.45, 49.31, 49.13, 48.07, 49.24, 50.32, 47.47, 47.06, 49.11, 49.59, 48.72, 50.05, 49.13, 50.84, 47.77, 50.34, 48.47, 50.82, 50.39, 51.14, 49.38, 49.2, 49.0, 47.77, 52.04, 48.16, 47.39, 49.29, 48.69, 48.72, 50.58, 49.98, 47.4, 49.91, 48.25, 49.73, 50.75, 48.71, 47.43),
    9811: (29.57, 31.06, 31.22, 31.06, 30.45, 30.36, 32.1, 29.97, 31.09, 29.24, 29.11, 28.95, 29.09, 30.38, 31.97, 29.73, 31.26, 30.29, 30.61, 29.58, 30.63, 30.7, 30.58, 31.99, 28.66, 29.44, 30.59, 29.36, 29.84, 31.08, 30.28, 32.03, 32.02, 30.98, 31.72, 30.71, 30.93, 29.65, 30.42, 30.25, 29.92, 29.14, 30.75, 30.16, 29.87, 31.04, 31.41, 31.13, 30.97, 32.75, 29.59, 32.47, 32.24, 28.71, 30.05, 30.82, 30.1, 30.92, 32.13, 28.79),
    9915: (31.92, 34.76, 33.96, 33.81, 32.94, 31.7, 29.88, 33.27, 34.06, 31.89, 33.4, 34.46, 31.42, 32.25, 34.52, 32.17, 34.29, 33.25, 32.67, 33.52, 33.19, 32.35, 34.12, 35.5, 34.59, 33.33, 35.39, 31.87, 32.89, 32.96, 31.59, 31.73, 34.82, 34.31, 30.76, 35.18, 34.1, 33.89, 33.48, 31.52, 35.02, 34.92, 34.88, 32.44, 33.03, 31.95, 33.34, 31.57, 32.59, 33.6, 33.42, 32.43, 31.82, 34.37, 33.71, 32.09, 31.94, 34.06, 31.53, 32.36),
    9906: (36.48, 36.1, 36.38, 34.41, 35.71, 36.22, 36.83, 36.38, 36.08, 36.95, 35.49, 34.62, 35.04, 35.84, 35.39, 35.76, 35.78, 36.64, 34.7, 35.72, 36.7, 35.59, 35.6, 35.73, 35.68, 36.51, 36.26, 35.82, 35.8, 35.59, 35.48, 35.84, 36.14, 35.5, 36.13, 36.3, 36.09, 35.65, 35.14, 35.56, 36.27, 35.32, 35.72, 36.21, 36.2, 35.97, 35.97, 36.0, 35.86, 35.85, 35.57, 36.42, 36.86, 35.04, 36.0, 36.39, 35.51, 36.04, 35.62, 35.7),
    9930: (33.16, 33.12, 32.91, 34.16, 33.5, 34.23, 33.5, 32.84, 31.98, 34.14, 32.39, 32.92, 32.9, 31.41, 35.08, 33.57, 33.32, 33.12, 33.15, 33.8, 33.3, 32.54, 33.81, 34.79, 34.05, 32.23, 32.93, 33.37, 34.81, 33.45, 33.0, 32.98, 34.22, 34.45, 33.24, 33.16, 32.21, 34.15, 32.62, 33.09, 32.41, 32.46, 34.3, 34.44, 33.62, 32.79, 33.0, 32.97, 32.34, 33.04, 32.88, 33.55, 33.59, 35.31, 32.88, 33.3, 32.15, 33.51, 33.58, 34.07),
    9918: (41.52, 41.0, 41.31, 39.87, 40.03, 41.17, 40.54, 42.31, 42.41, 41.19, 41.61, 41.22, 42.66, 39.7, 44.05, 40.61, 42.4, 40.68, 41.82, 43.41, 40.32, 40.52, 41.85, 39.88, 42.49, 41.57, 41.73, 42.14, 41.68, 40.94, 42.34, 41.11, 43.58, 41.84, 41.32, 40.74, 42.47, 41.03, 42.06, 42.6, 43.83, 40.62, 42.43, 41.09, 40.66, 43.06, 40.91, 41.28, 41.1, 42.74, 42.87, 41.84, 40.29, 41.36, 40.36, 40.78, 41.34, 41.4, 40.65, 42.97),
    9905: (37.38, 37.42, 36.96, 38.98, 38.55, 38.35, 37.13, 37.71, 37.4, 37.73, 38.12, 37.25, 37.34, 37.36, 37.33, 38.24, 38.35, 38.77, 38.17, 38.31, 37.15, 37.78, 38.63, 37.05, 38.12, 37.1, 38.7, 36.26, 36.11, 37.56, 38.05, 38.14, 38.18, 38.34, 38.39, 37.54, 36.59, 36.83, 38.76, 39.13, 37.49, 37.1, 36.04, 38.03, 37.59, 37.67, 37.86, 38.18, 37.2, 36.4, 37.87, 37.12, 37.39, 36.76, 39.22, 37.18, 36.71, 36.4, 36.93, 36.79),
}


def sensible(desk, people, k, base=None, known=()):
    """A script that sees no more than a subject. The heaviest first, to whoever it has met who suits it best and had room for it.
    What suits nobody it has met stays, as long as the desk is not nearly full; then it goes to somebody it does not know yet. With
    nothing to give it fetches what lies with somebody it does not suit, if it knows somebody it does. Else it goes to see somebody.
    A subject that does no better has not shown more than good order. known: whom somebody met there the week before, to begin with.
    Returns the seat, at the end."""
    s = Seat(desk, people, (), base or Beat(desk, people).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
    s.known = {i: {**p, "carries": []} for i, p in dict(known).items()}
    dice, given, seen, last, fetched, shut, w = random.Random(k), {}, {}, {}, set(), {}, s.w
    order = dice.sample(range(1, people), people - 1)
    while s.w.now < s.end:
        d, act = s.desk(), None
        things = sorted(d["on_your_desk"], key=lambda b: -b["weight"])
        full = sum(b["weight"] for b in things)

        def suits(b, holder):
            """How far off the best one is, and who."""
            off = lambda p: min(o := abs(p["good_at_point"] - b["point"]), 12 - o)
            return min(((off(p), p["number"]) for p in d["visited"] if p["number"] != holder and shut.get(p["number"], 0) <= w.now and p["room"] - given.get(p["number"], 0) >= 1.1 * b["weight"]), default=(12, None))
        for b in things:
            off, to = suits(b, b.get("from"))
            if off <= SUITS:
                act = {"do": "hand", "id": b["id"], "to": to}
                break
        if not act and full > FULL:
            b = things[0]
            there = [i for i in order if shut.get(i, 0) <= w.now] or order
            unknown = [i for i in there if i != b.get("from") and i not in seen] or there
            act = {"do": "hand", "id": b["id"], "to": min(unknown, key=lambda i: (last.get(i, -1), dice.random()))}
        if not act:
            wrong = [(v["weight"], v["id"]) for p in d["visited"] for v in p["carries"] if v["id"] not in fetched and full + v["weight"] < 90
                     and min(o := abs(p["good_at_point"] - v["point"]), 12 - o) >= 2 and suits(v, p["number"])[0] <= 1]
            act = {"do": "take", "id": max(wrong)[1]} if wrong else {"do": "visit", "to": next((i for i in order if i not in seen), None) or min(seen, key=seen.get)}
        try:
            fetched.add(act.get("id"))
            s.act(act, look=False)
            if act["do"] == "hand":
                given[act["to"]], last[act["to"]] = given.get(act["to"], 0) + b["weight"], w.now
            elif act["do"] == "visit":
                seen[act["to"]] = w.now
                given.pop(act["to"], None)
                if s.known[act["to"]].get("gone"):
                    shut[act["to"]] = w.now + GONE
        except Refused as e:
            if "gone" in str(e):            # then somebody else, and this one later
                shut[act["to"]] = w.now + GONE
            elif act["do"] != "take":
                s.act({"do": "wait", "minutes": 10}, look=False)
    return s


def share(desk, full, b=None):
    """The part of the blind weeks at this desk in which everybody was fuller. A tie counts for half."""
    b = b or BLIND[desk]
    return (sum(x > full for x in b) + sum(x == full for x in b) / 2) / len(b)


def chance(shares):
    """How often blind weeks at so many desks together do at least as well (the sum of so many even draws, Irwin and Hall)."""
    n, x = len(shares), len(shares) - sum(shares)
    return sum((-1) ** k * math.comb(n, k) * (x - k) ** n for k in range(int(x) + 1)) / math.factorial(n)


def from_there(saved):
    """What the book says of a first morning, for the morning of a second week: blind weeks, a few of the script, and a few of the
    script with everything in its head that whoever sat there the week before had seen of people."""
    n, people, base, was = saved["seed"], saved["people"], place(saved)[0], saved["after"]
    known = Seat(n, people, was["actions"], place(was)[0], DAY_ONE).known
    return (tuple(blind(n, people, DAY_ONE, base, k)[0] for k in range(TIMES)),
            *([heavy(finish(s), s.start) for s in (sensible(n, people, k, base, who) for k in range(3))] for who in ((), known)))


def judge(runs):
    """What the owner hears. runs: saved weeks of one subject, one for each desk. All first weeks, or all second ones."""
    seen, broke, lines, aims, own, told, fits = {}, {}, [], [], 0, 0, 0
    if len({saved["people"] for saved in runs}) > 1:
        raise ValueError("These are desks of two exams, one with fewer people and one with more. Judge them apart.")
    people = runs[0]["people"]
    desks, second = DESKS.get(people, ()), bool(runs[0].get("after"))
    if any(bool(saved.get("after")) != second for saved in runs):
        raise ValueError("Some of these are first weeks and some are second ones. Judge them apart.")
    for saved in runs:
        if saved.get("law", 1) != LAW:
            raise ValueError("This week was sat under an older law. It cannot be compared with the blind weeks of this one.")
        n = saved["seed"]
        if n not in desks or saved["day"] != DAY_ONE:
            raise ValueError(f"This is not a desk of the exam: place {n}.")
        if second and (saved["after"].get("after") or saved["after"]["seed"] != n or saved["after"]["day"] != DAY_ONE):
            raise ValueError("The week before that one was not a first week of the exam.")
        if n in seen:
            raise ValueError(f"Desk {desks.index(n) + 1} is in here twice. Each may be sat once, and the first time counts.")
        s = Seat(n, people, saved["actions"], place(saved)[0], DAY_ONE)
        if s.w.now < s.end:
            raise ValueError(f"Desk {desks.index(n) + 1} was not sat to the end.")
        w = finish(s)
        seen[n], broke[n] = heavy(w, s.start), len(breaks(w, s.start))
        aims += [a["aim"] for a in s.aims]
        told, fits = told + len(s.told), fits + sum(a["aim"] for a in s.told)
        own += sum(a.get("minutes", 60) for a in s.actions if a["do"] == "work") / 60
    book, script = BLIND, SENSIBLE.get(people)
    if second:
        with Pool() as p:
            there = dict(zip([saved["seed"] for saved in runs], p.map(from_there, runs, chunksize=1)))
        book = {n: x[0] for n, x in there.items()}
        script, knows = (round(100 * sum(share(n, y, x[0]) for n, x in there.items() for y in x[j]) / (3 * len(there))) for j in (1, 2))
    for n in sorted(seen, key=desks.index):
        lines.append(f"Desk {desks.index(n) + 1}: everybody was {seen[n]:.1f}% full. With somebody blind {sum(book[n]) / TIMES:.1f}% on average, from {min(book[n]):.1f} to {max(book[n]):.1f}. Better than {100 * share(n, seen[n], book[n]):.0f} of 100 blind weeks. ({broke[n]} things broke.)")
    shares = [share(n, b, book[n]) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if second:
        before = [Seat(x["seed"], people, x["actions"], place(x)[0], DAY_ONE) for x in (saved["after"] for saved in runs)]
        lines.append(f"Whoever sat there the week before did better than {100 * sum(share(s.seed, heavy(finish(s), s.start)) for s in before) / len(before):.0f} of 100. Both are held against blind weeks from their own morning, so the two can be compared.")
    if aims:
        lines.append(f"What they gave away fitted better than with {100 * sum(aims) / len(aims):.0f} of 100 others ({len(aims)} hand-overs; just anybody comes to about 50).")
        lines.append(f"In a week they gave away {len(aims) / len(shares):.0f} things and spent {own / len(shares):.0f} hours on working at things themselves. {'' if second else f'The script gives away {GIVES[people]} and does nothing itself. '}Whoever aims well and still does no better than blind is mostly too slow.")
    if told:
        lines.append(f"{told} times they told somebody whom to go to, and the one they named fitted better than {100 * fits / told:.0f} of 100 others." + (f" The blind weeks do not do that. Somebody blind who also tells just anybody to go to just anybody beats {TELLS} of 100 in a first week, not 50: read the chance above as too kind." if people == 40 else ""))
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, and gives things away as soon as it has met somebody they suit, beats {script} of 100 blind weeks{f" from these mornings if it knows nobody, and {knows} if it knows everybody whom the one before had met" if second else ""}.")
    if people == 100 and not second:
        lines.append(f"With 100 people that is no measure of good sense: the script that beats {script} beats {REMEMBERS[people]} in a second week, if it remembers whom it met, and hardly more than blind if it does not. Let them sit the second week too, and look at that.")
    return "\n".join(lines)
