"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
What counts is how full everybody was in those seven days (`seat.heavy`). What broke is told too, but it is mostly luck.
The desks are five of 100 places, and of 40 with 100 people, chosen before anybody sat there, because it makes most difference
there whether everything goes to just anybody or to who is good for it and has room for it.
BLIND says how full everybody was in sixty blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well.
Whoever knows everything beats all of them, and an empty desk none."""
import math
import random

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, breaks, finish, heavy, place

DESKS = {40: (9572, 9577, 9504, 9582, 9548), 100: (9616, 9627, 9603, 9639, 9608)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL = 2.5, 80                 # for `sensible`: hours on the dial, and percent of the desk
SENSIBLE = {40: 92, 100: 76}          # of 100 blind weeks, what `sensible` beats on average (60 weeks each)
BLIND = {
    9572: (38.02, 39.0, 38.53, 37.98, 38.62, 39.7, 37.62, 39.6, 37.89, 38.23, 39.24, 37.94, 39.96, 36.93, 39.08, 40.27, 39.64, 37.55, 38.93, 38.69, 38.97, 37.42, 39.31, 39.0, 36.83, 37.43, 37.74, 37.96, 39.06, 38.31, 39.46, 40.79, 37.83, 36.96, 38.43, 38.0, 39.04, 37.57, 38.28, 39.37, 38.3, 37.6, 38.64, 39.07, 39.53, 37.5, 38.3, 38.73, 38.94, 39.81, 36.76, 38.25, 36.22, 37.78, 38.74, 40.2, 37.23, 36.4, 39.17, 38.47),
    9577: (38.87, 38.43, 36.58, 40.72, 38.23, 38.97, 38.16, 37.45, 36.48, 39.63, 38.74, 37.57, 41.92, 38.77, 38.51, 39.75, 38.17, 37.21, 38.92, 37.12, 38.56, 39.37, 36.79, 36.72, 39.72, 38.04, 38.97, 37.54, 38.29, 38.14, 38.64, 40.31, 37.88, 37.48, 38.66, 39.06, 38.15, 39.24, 37.0, 38.64, 38.66, 37.81, 37.91, 40.1, 36.9, 37.01, 36.91, 38.46, 38.95, 36.32, 37.87, 38.35, 37.11, 38.62, 36.84, 39.16, 36.33, 37.54, 37.88, 38.31),
    9504: (37.8, 39.01, 39.26, 38.54, 39.19, 40.52, 38.55, 39.27, 37.07, 38.12, 36.54, 40.48, 38.67, 38.35, 39.11, 38.4, 37.85, 38.66, 38.6, 40.97, 38.08, 39.48, 38.44, 38.63, 38.66, 37.27, 37.5, 38.49, 41.74, 38.49, 39.75, 38.18, 39.18, 37.97, 38.93, 37.65, 38.12, 37.8, 38.87, 37.35, 37.14, 38.7, 38.26, 38.64, 38.94, 37.96, 38.46, 39.06, 38.91, 37.36, 39.26, 39.33, 38.54, 37.64, 38.23, 38.18, 38.24, 37.18, 38.76, 37.75),
    9582: (51.54, 52.22, 50.29, 52.29, 50.69, 54.14, 51.87, 52.7, 49.59, 51.74, 51.09, 52.73, 49.83, 52.94, 51.93, 52.88, 51.84, 51.21, 51.66, 56.24, 51.4, 51.04, 51.09, 51.05, 51.66, 51.5, 51.19, 52.17, 52.11, 50.75, 53.09, 52.98, 53.42, 50.91, 51.43, 52.35, 50.44, 51.87, 51.41, 52.9, 53.09, 51.43, 50.86, 51.17, 51.93, 51.09, 51.67, 53.46, 52.91, 51.59, 50.98, 51.59, 49.44, 49.63, 53.33, 51.98, 52.79, 50.65, 52.05, 51.86),
    9548: (41.55, 42.0, 40.89, 42.2, 42.85, 45.9, 42.24, 42.09, 42.5, 44.14, 42.34, 42.85, 42.87, 43.94, 44.25, 42.61, 43.05, 42.42, 42.1, 43.33, 41.81, 44.06, 42.96, 42.3, 42.43, 46.55, 43.54, 44.45, 42.46, 44.09, 43.68, 39.97, 42.28, 42.39, 42.44, 44.31, 43.13, 43.69, 42.47, 44.56, 41.28, 43.45, 42.66, 42.74, 42.89, 41.51, 42.42, 41.4, 43.39, 43.41, 42.87, 43.61, 42.42, 42.91, 43.1, 44.24, 43.53, 43.54, 41.8, 43.21),
    9616: (38.58, 38.63, 38.35, 37.68, 38.15, 38.64, 38.54, 38.69, 38.94, 38.21, 38.75, 38.54, 38.54, 38.04, 38.94, 38.62, 38.23, 37.87, 38.45, 38.65, 38.66, 39.1, 38.6, 39.09, 37.98, 38.98, 38.57, 38.35, 38.44, 38.99, 39.47, 38.36, 38.29, 38.53, 38.53, 38.71, 38.28, 38.54, 37.44, 38.45, 38.12, 39.45, 38.41, 38.6, 39.17, 37.79, 37.81, 38.31, 37.69, 39.27, 38.93, 39.02, 38.44, 38.77, 38.22, 39.21, 38.67, 37.94, 38.34, 39.0),
    9627: (34.6, 35.2, 35.2, 34.82, 35.22, 35.6, 35.2, 35.38, 34.56, 35.31, 35.77, 35.37, 35.9, 35.46, 35.55, 35.27, 34.56, 35.42, 36.18, 36.15, 35.41, 35.73, 35.84, 35.21, 35.53, 35.65, 35.56, 35.55, 35.4, 35.97, 34.84, 36.02, 35.72, 35.67, 35.65, 34.84, 36.06, 34.94, 35.7, 34.98, 35.55, 35.29, 36.06, 35.49, 35.13, 34.8, 34.92, 35.47, 35.67, 35.85, 34.77, 36.05, 35.98, 35.79, 34.73, 35.13, 35.18, 34.2, 35.37, 35.08),
    9603: (35.32, 35.28, 35.33, 35.29, 34.95, 35.23, 34.75, 34.45, 34.56, 34.84, 34.77, 35.01, 34.76, 35.3, 35.27, 35.55, 34.46, 34.67, 35.28, 34.81, 34.47, 35.07, 34.66, 34.89, 35.44, 35.32, 35.13, 34.97, 35.14, 35.0, 34.76, 34.8, 35.27, 34.86, 34.9, 35.2, 35.64, 35.12, 35.16, 35.3, 35.31, 34.39, 34.51, 35.14, 35.34, 35.35, 34.48, 34.87, 34.8, 34.49, 34.74, 35.05, 34.58, 34.83, 35.24, 34.85, 34.8, 35.36, 35.6, 34.72),
    9639: (33.76, 33.66, 33.59, 33.68, 33.6, 33.82, 33.66, 33.69, 33.53, 33.47, 34.04, 33.53, 33.7, 33.53, 33.55, 33.76, 33.61, 33.89, 33.62, 33.7, 33.45, 33.56, 33.63, 33.67, 33.49, 33.64, 33.41, 33.41, 33.57, 33.7, 33.61, 33.68, 33.47, 33.57, 33.67, 33.69, 33.51, 33.87, 33.43, 33.65, 33.61, 33.76, 34.1, 33.63, 33.65, 33.67, 33.91, 33.6, 33.54, 33.5, 33.54, 33.53, 33.49, 33.54, 33.68, 33.49, 33.51, 33.42, 33.32, 33.72),
    9608: (35.52, 35.65, 36.62, 37.0, 36.01, 36.86, 35.93, 36.64, 36.37, 36.31, 36.37, 36.42, 36.02, 36.09, 35.85, 36.48, 35.93, 36.36, 36.24, 36.25, 35.86, 36.2, 36.28, 36.61, 36.0, 35.82, 36.37, 36.83, 35.86, 36.66, 36.47, 36.15, 36.93, 36.01, 36.57, 36.32, 36.65, 35.95, 36.23, 36.65, 35.59, 36.74, 35.61, 35.55, 36.83, 36.61, 36.07, 36.0, 36.19, 35.74, 37.84, 36.47, 35.69, 36.92, 36.05, 35.76, 36.34, 35.23, 35.97, 36.86),
}


def sensible(desk, people, k):
    """A script that sees no more than a subject. The heaviest first, to whoever it has met who suits it best and had room for it.
    What suits nobody it has met stays, as long as the desk is not nearly full; then it goes to somebody it does not know yet. With
    nothing to give it fetches what lies with somebody it does not suit, if it knows somebody it does. Else it goes to see somebody.
    A subject that does no better has not shown more than good order. Returns the seat, at the end."""
    s = Seat(desk, people, (), Beat(desk, people).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
    dice, given, seen, last, fetched, w = random.Random(k), {}, {}, {}, set(), s.w
    order = dice.sample(range(1, people), people - 1)
    while s.w.now < s.end:
        d, act = s.desk(), None
        things = sorted(d["on_your_desk"], key=lambda b: -b["weight"])
        full = sum(b["weight"] for b in things)

        def suits(b, holder):
            """How far off the best one is, and who."""
            off = lambda p: min(o := abs(p["good_at_point"] - b["point"]), 12 - o)
            return min(((off(p), p["number"]) for p in d["visited"] if p["number"] != holder and p["room"] - given.get(p["number"], 0) >= 1.1 * b["weight"]), default=(12, None))
        for b in things:
            off, to = suits(b, b.get("from"))
            if off <= SUITS:
                act = {"do": "hand", "id": b["id"], "to": to}
                break
        if not act and full > FULL:
            b = things[0]
            unknown = [i for i in order if i != b.get("from") and i not in seen] or order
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
        except Refused:
            if act["do"] != "take":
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
    seen, broke, lines, aims = {}, {}, [], []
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
    for n in sorted(seen, key=desks.index):
        lines.append(f"Desk {desks.index(n) + 1}: everybody was {seen[n]:.1f}% full. With somebody blind {sum(BLIND[n]) / TIMES:.1f}% on average, from {min(BLIND[n]):.1f} to {max(BLIND[n]):.1f}. Better than {100 * share(n, seen[n]):.0f} of 100 blind weeks. ({broke[n]} things broke.)")
    shares = [share(n, b) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if aims:
        lines.append(f"What they gave away fitted better than with {100 * sum(aims) / len(aims):.0f} of 100 others ({len(aims)} hand-overs; just anybody comes to about 50).")
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, and gives things away as soon as it has met somebody they suit, beats {SENSIBLE[people]} of 100 blind weeks.")
    return "\n".join(lines)
