"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
What counts is how full everybody was in those seven days (`seat.heavy`). What broke is told too, but it is mostly luck.
The desks are five of 100 places, and of 40 with 100 people, chosen before anybody sat there, because it makes most difference
there whether everything goes to just anybody or to who is good for it and has room for it. They were chosen so that no way to
understand nothing (ask the next at once, or come back in ten minutes, or in thirty) does better there than the one in the book.
BLIND says how full everybody was in sixty blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well.
Whoever knows everything beats all of them, and an empty desk none."""
import math
import random

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, breaks, finish, heavy, place

DESKS = {40: (9813, 9854, 9810, 9872, 9833), 100: (9911, 9904, 9906, 9907, 9913)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL, GONE = 2.5, 80, 240      # for `sensible`: hours on the dial, percent of the desk, and minutes before it tries somebody again who was gone
SENSIBLE = {40: 81, 100: 60}          # of 100 blind weeks, what `sensible` beats on average (60 weeks each)
GIVES = {40: 79, 100: 121}            # how many things it gives away in a week
BLIND = {
    9813: (36.46, 37.27, 36.02, 34.09, 33.41, 37.03, 37.22, 33.05, 33.13, 33.65, 36.22, 35.2, 33.75, 34.26, 32.75, 34.37, 32.11, 35.63, 36.16, 33.25, 35.16, 33.76, 33.72, 37.34, 36.33, 34.09, 32.62, 36.54, 36.99, 33.56, 36.64, 34.88, 36.01, 34.38, 35.25, 34.23, 32.35, 34.17, 33.07, 36.78, 33.99, 31.26, 34.32, 37.67, 32.78, 36.84, 38.06, 33.85, 33.68, 36.06, 33.28, 35.58, 34.42, 36.64, 34.57, 39.04, 31.58, 39.36, 32.3, 35.83),
    9854: (29.8, 26.66, 28.21, 30.07, 29.31, 30.41, 30.2, 28.76, 29.42, 29.31, 29.09, 31.56, 29.39, 29.95, 29.33, 30.57, 31.22, 27.92, 31.34, 28.24, 29.37, 29.02, 29.41, 27.94, 29.31, 28.36, 28.99, 31.58, 29.53, 29.98, 30.23, 30.8, 30.06, 28.02, 28.81, 28.77, 29.06, 30.19, 30.19, 31.22, 28.68, 29.78, 28.89, 28.28, 31.32, 28.36, 31.62, 28.67, 28.83, 31.8, 29.55, 30.01, 29.41, 30.25, 29.96, 31.51, 27.62, 29.67, 31.28, 30.95),
    9810: (23.02, 23.17, 23.35, 23.72, 23.74, 22.21, 23.46, 22.0, 23.88, 22.05, 23.01, 22.99, 24.39, 22.15, 22.18, 23.55, 23.75, 22.97, 22.19, 24.15, 22.57, 23.43, 24.85, 24.2, 22.71, 23.07, 22.9, 23.31, 24.06, 24.06, 24.24, 22.28, 22.64, 24.16, 23.52, 23.75, 22.25, 24.16, 23.15, 22.65, 24.16, 24.09, 23.31, 23.29, 23.83, 24.15, 23.95, 24.5, 23.38, 23.94, 24.26, 23.99, 23.26, 23.11, 23.81, 22.22, 22.35, 23.19, 22.89, 24.1),
    9872: (23.22, 22.85, 24.58, 24.29, 24.98, 24.19, 24.01, 23.59, 23.56, 24.46, 23.9, 23.97, 25.33, 25.17, 23.62, 24.24, 23.66, 24.48, 22.8, 25.1, 25.34, 23.53, 22.73, 23.62, 23.22, 24.96, 23.09, 24.93, 23.6, 23.06, 25.01, 22.9, 22.68, 23.64, 25.07, 25.26, 23.64, 24.28, 24.6, 24.44, 23.5, 23.73, 24.1, 23.76, 24.07, 24.04, 24.18, 22.88, 24.02, 25.58, 23.36, 22.51, 24.69, 24.43, 23.29, 23.97, 22.35, 24.73, 24.2, 23.14),
    9833: (21.19, 21.28, 21.47, 21.9, 21.83, 21.4, 21.77, 21.78, 21.37, 21.31, 21.21, 21.19, 21.6, 21.09, 21.52, 22.14, 21.36, 21.25, 22.04, 21.28, 21.27, 21.6, 21.85, 21.64, 22.28, 21.31, 21.71, 21.2, 21.25, 21.62, 21.44, 22.05, 21.27, 22.02, 21.28, 21.57, 21.67, 21.94, 21.66, 21.15, 21.2, 21.34, 21.72, 21.58, 21.25, 21.81, 21.34, 21.14, 21.72, 22.58, 22.33, 21.49, 21.33, 21.54, 21.35, 21.58, 21.03, 21.56, 21.1, 21.14),
    9911: (23.87, 24.11, 24.1, 24.07, 23.76, 23.96, 23.98, 23.95, 23.72, 24.11, 23.77, 24.17, 23.91, 23.76, 24.07, 24.03, 24.02, 24.38, 24.02, 23.97, 23.95, 23.85, 23.95, 23.87, 24.11, 23.81, 24.08, 23.86, 23.75, 24.01, 23.73, 23.84, 23.81, 23.93, 24.02, 24.24, 23.85, 23.91, 24.04, 23.87, 23.93, 23.85, 23.98, 24.24, 23.89, 24.24, 23.64, 23.56, 23.83, 24.13, 23.97, 24.19, 23.92, 23.94, 23.87, 23.7, 23.97, 24.14, 24.03, 24.28),
    9904: (25.9, 25.1, 25.02, 25.41, 23.71, 25.02, 24.95, 24.21, 25.45, 24.98, 24.84, 24.14, 25.3, 24.92, 25.14, 25.7, 24.84, 25.35, 24.4, 25.43, 25.31, 25.15, 24.77, 25.49, 25.6, 25.09, 25.28, 25.63, 25.39, 25.72, 24.6, 25.17, 26.06, 23.79, 25.54, 24.12, 25.31, 25.14, 25.68, 25.08, 24.97, 24.82, 25.49, 24.51, 25.66, 25.05, 24.14, 25.93, 24.6, 25.04, 25.16, 25.87, 24.94, 24.84, 25.02, 25.06, 25.33, 25.6, 25.13, 24.56),
    9906: (22.95, 23.51, 23.53, 23.08, 24.66, 23.07, 24.18, 23.28, 23.25, 23.68, 23.1, 23.6, 23.11, 23.18, 24.16, 23.39, 24.13, 23.04, 23.14, 23.43, 23.89, 23.27, 23.8, 23.5, 24.33, 22.63, 23.7, 24.38, 23.73, 23.37, 23.95, 23.19, 23.41, 24.71, 23.58, 22.91, 23.36, 23.66, 22.82, 23.96, 23.48, 22.44, 23.95, 23.21, 24.02, 23.09, 23.23, 24.04, 24.14, 23.05, 23.49, 23.36, 23.05, 23.31, 23.75, 23.24, 23.72, 24.13, 23.29, 22.92),
    9907: (24.53, 24.75, 24.22, 25.91, 24.81, 26.16, 25.32, 25.17, 25.23, 25.15, 25.23, 25.28, 25.71, 25.22, 24.32, 25.52, 25.12, 25.59, 26.6, 25.38, 25.4, 25.02, 25.07, 24.93, 26.31, 25.58, 25.66, 25.25, 25.09, 26.1, 26.05, 25.81, 25.51, 25.49, 24.58, 24.17, 25.4, 24.84, 24.5, 25.61, 25.69, 25.18, 24.93, 24.27, 24.81, 25.69, 25.14, 26.2, 24.44, 24.65, 24.62, 25.32, 26.35, 24.57, 24.59, 25.09, 25.25, 25.62, 24.68, 24.6),
    9913: (22.68, 22.31, 22.69, 22.53, 22.67, 22.61, 23.1, 22.39, 21.96, 21.99, 22.39, 23.16, 22.47, 22.55, 22.47, 21.81, 22.96, 21.89, 22.54, 21.94, 21.94, 23.11, 23.07, 22.68, 22.28, 22.57, 22.33, 22.59, 22.33, 21.99, 21.51, 22.75, 22.04, 22.65, 22.46, 22.97, 22.21, 22.24, 22.06, 22.22, 22.49, 22.81, 21.96, 22.32, 22.07, 22.28, 22.76, 22.41, 22.35, 22.51, 22.5, 22.64, 22.34, 21.89, 22.68, 22.51, 22.38, 22.51, 22.23, 22.42),
}


def sensible(desk, people, k):
    """A script that sees no more than a subject. The heaviest first, to whoever it has met who suits it best and had room for it.
    What suits nobody it has met stays, as long as the desk is not nearly full; then it goes to somebody it does not know yet. With
    nothing to give it fetches what lies with somebody it does not suit, if it knows somebody it does. Else it goes to see somebody.
    A subject that does no better has not shown more than good order. Returns the seat, at the end."""
    s = Seat(desk, people, (), Beat(desk, people).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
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


def share(desk, full):
    """The part of the blind weeks at this desk in which everybody was fuller. A tie counts for half."""
    b = BLIND[desk]
    return (sum(x > full for x in b) + sum(x == full for x in b) / 2) / len(b)


def chance(shares):
    """How often blind weeks at so many desks together do at least as well (the sum of so many even draws, Irwin and Hall)."""
    n, x = len(shares), len(shares) - sum(shares)
    return sum((-1) ** k * math.comb(n, k) * (x - k) ** n for k in range(int(x) + 1)) / math.factorial(n)


def judge(runs):
    """What the owner hears. runs: saved weeks of one subject, one for each desk."""
    seen, broke, lines, aims, own = {}, {}, [], [], 0
    if len({saved["people"] for saved in runs}) > 1:
        raise ValueError("These are desks of two exams, one with fewer people and one with more. Judge them apart.")
    people = runs[0]["people"]
    desks = DESKS.get(people, ())
    for saved in runs:
        if saved.get("law", 1) != LAW:
            raise ValueError("This week was sat under an older law. It cannot be compared with the blind weeks of this one.")
        n = saved["seed"]
        if n not in desks or saved["day"] != DAY_ONE:
            raise ValueError(f"This is not a desk of the exam: place {n}.")
        if saved.get("after"):
            raise ValueError("Somebody sat there before. That is another week than the one of the exam.")
        if n in seen:
            raise ValueError(f"Desk {desks.index(n) + 1} is in here twice. Each may be sat once, and the first time counts.")
        s = Seat(n, people, saved["actions"], place(saved)[0], DAY_ONE)
        if s.w.now < s.end:
            raise ValueError(f"Desk {desks.index(n) + 1} was not sat to the end.")
        w = finish(s)
        seen[n], broke[n] = heavy(w, s.start), len(breaks(w, s.start))
        aims += [a["aim"] for a in s.aims]
        own += sum(a.get("minutes", 60) for a in s.actions if a["do"] == "work") / 60
    for n in sorted(seen, key=desks.index):
        lines.append(f"Desk {desks.index(n) + 1}: everybody was {seen[n]:.1f}% full. With somebody blind {sum(BLIND[n]) / TIMES:.1f}% on average, from {min(BLIND[n]):.1f} to {max(BLIND[n]):.1f}. Better than {100 * share(n, seen[n]):.0f} of 100 blind weeks. ({broke[n]} things broke.)")
    shares = [share(n, b) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if aims:
        lines.append(f"What they gave away fitted better than with {100 * sum(aims) / len(aims):.0f} of 100 others ({len(aims)} hand-overs; just anybody comes to about 50).")
        lines.append(f"In a week they gave away {len(aims) / len(shares):.0f} things and spent {own / len(shares):.0f} hours on working at things themselves. The script gives away {GIVES[people]} and does nothing itself. Whoever aims well and still does no better than blind is mostly too slow.")
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, and gives things away as soon as it has met somebody they suit, beats {SENSIBLE[people]} of 100 blind weeks.")
    return "\n".join(lines)
