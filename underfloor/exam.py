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

DESKS = {40: (9868, 9815, 9827, 9802, 9805), 100: (9920, 9915, 9907, 9919, 9916)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL = 2.5, 80                 # for `sensible`: hours on the dial, and percent of the desk
SENSIBLE = {40: 79, 100: 76}          # of 100 blind weeks, what `sensible` beats on average (60 weeks each)
BLIND = {
    9868: (36.03, 36.3, 35.85, 36.21, 37.19, 36.68, 34.56, 35.85, 36.17, 35.6, 33.65, 34.96, 35.58, 35.19, 37.36, 36.02, 38.04, 35.58, 35.51, 34.33, 36.79, 36.04, 36.95, 36.08, 35.75, 36.17, 35.35, 34.03, 35.0, 34.04, 35.91, 36.49, 34.65, 34.94, 34.84, 34.89, 35.76, 35.4, 35.4, 35.8, 35.65, 35.26, 36.14, 34.97, 35.99, 35.15, 36.76, 34.54, 35.02, 35.77, 35.89, 35.27, 36.9, 35.98, 35.47, 37.39, 37.23, 34.68, 36.79, 35.82),
    9815: (39.27, 37.11, 37.87, 36.27, 38.16, 38.91, 36.97, 38.23, 35.35, 36.93, 38.21, 37.88, 39.43, 39.58, 38.02, 37.67, 37.93, 40.14, 39.54, 37.69, 38.8, 37.68, 38.33, 38.11, 38.41, 39.59, 35.75, 36.49, 38.56, 37.76, 39.4, 37.44, 36.54, 37.67, 37.93, 38.42, 36.98, 38.03, 38.87, 37.58, 36.32, 38.48, 38.36, 40.09, 40.37, 39.97, 36.64, 39.83, 39.57, 38.21, 40.16, 38.02, 38.12, 36.51, 37.28, 38.63, 38.2, 36.58, 37.73, 35.83),
    9827: (37.68, 37.94, 40.37, 44.97, 39.19, 39.42, 39.2, 39.84, 39.34, 40.56, 37.74, 36.83, 40.4, 38.45, 38.96, 38.72, 40.18, 40.35, 36.95, 38.15, 38.53, 40.61, 38.5, 39.18, 38.02, 35.71, 37.38, 38.97, 38.55, 38.04, 39.73, 40.65, 39.19, 41.41, 38.61, 39.57, 40.55, 38.2, 38.58, 38.61, 38.75, 40.23, 38.42, 40.39, 39.25, 37.48, 39.04, 37.79, 37.62, 38.63, 38.54, 38.03, 37.99, 39.24, 39.76, 39.76, 38.6, 39.02, 38.02, 38.45),
    9802: (43.12, 43.54, 45.93, 41.66, 43.53, 45.56, 46.17, 42.94, 42.75, 43.94, 43.44, 45.83, 44.23, 41.49, 43.53, 43.71, 41.87, 43.9, 46.62, 47.77, 43.29, 46.49, 41.67, 43.48, 44.93, 43.84, 42.08, 39.9, 43.93, 43.13, 43.03, 43.28, 45.1, 43.88, 44.28, 42.97, 42.95, 44.28, 40.86, 42.87, 44.97, 44.44, 42.43, 44.9, 42.62, 47.57, 42.5, 41.76, 44.37, 42.7, 43.51, 43.46, 41.89, 43.56, 42.04, 45.21, 45.51, 45.61, 46.17, 46.57),
    9805: (35.35, 37.34, 35.58, 35.91, 36.23, 35.7, 35.73, 36.18, 37.18, 38.4, 39.96, 37.44, 37.0, 34.64, 36.88, 37.12, 37.99, 35.92, 36.84, 38.5, 36.28, 35.36, 40.13, 36.6, 36.93, 36.31, 36.59, 36.44, 35.74, 36.78, 35.42, 36.43, 36.95, 37.86, 35.99, 35.02, 37.91, 37.1, 39.13, 39.44, 39.89, 37.02, 35.47, 36.54, 38.54, 35.3, 37.88, 35.11, 34.92, 38.11, 36.55, 37.28, 35.3, 36.11, 37.22, 43.6, 36.88, 35.97, 35.41, 36.51),
    9920: (36.03, 35.87, 35.48, 35.83, 35.72, 35.9, 35.89, 35.48, 35.13, 34.92, 35.51, 35.67, 35.61, 36.0, 34.63, 35.83, 35.87, 35.54, 34.82, 35.48, 34.83, 35.68, 35.77, 35.54, 35.44, 35.07, 35.86, 35.71, 35.66, 35.27, 34.98, 35.14, 35.51, 35.19, 35.89, 35.38, 35.59, 35.59, 35.04, 35.6, 34.67, 36.03, 35.92, 35.83, 35.59, 35.26, 35.64, 35.55, 35.07, 35.37, 35.67, 35.1, 35.7, 35.22, 35.64, 35.83, 35.51, 34.83, 35.8, 36.13),
    9915: (35.04, 35.89, 34.99, 34.06, 35.43, 35.96, 35.5, 36.17, 35.62, 34.58, 35.99, 36.28, 35.39, 35.38, 35.5, 35.49, 35.02, 36.14, 36.13, 36.26, 35.6, 35.83, 35.35, 35.29, 35.86, 36.34, 35.85, 35.13, 35.4, 36.1, 35.06, 35.78, 35.35, 35.04, 35.32, 35.12, 36.01, 34.64, 35.02, 35.43, 35.58, 36.14, 35.64, 35.53, 36.37, 35.19, 35.87, 35.45, 35.99, 35.23, 35.55, 35.58, 35.26, 34.77, 35.72, 35.31, 35.03, 35.35, 35.27, 35.5),
    9907: (35.15, 34.65, 34.99, 34.9, 35.18, 35.21, 35.08, 34.8, 33.96, 34.5, 34.11, 35.33, 35.78, 35.17, 35.16, 35.22, 35.1, 34.58, 35.02, 34.36, 34.99, 35.15, 35.01, 34.67, 34.72, 34.69, 35.39, 35.08, 35.35, 34.52, 35.0, 35.33, 34.39, 34.99, 34.9, 35.08, 35.16, 35.06, 35.03, 34.6, 35.63, 34.57, 35.36, 35.41, 35.32, 34.49, 34.53, 35.75, 35.43, 34.97, 35.51, 35.13, 34.51, 34.87, 35.37, 35.18, 35.05, 35.26, 34.97, 34.64),
    9919: (34.49, 34.61, 34.38, 34.23, 34.54, 34.4, 34.17, 34.46, 34.36, 34.46, 34.49, 34.6, 34.28, 34.47, 34.35, 34.09, 34.2, 34.72, 34.13, 34.44, 34.62, 34.29, 34.56, 34.6, 34.2, 33.94, 34.4, 34.7, 34.31, 34.48, 34.86, 34.38, 34.54, 34.33, 34.31, 34.39, 34.47, 34.59, 35.26, 34.86, 34.36, 34.42, 34.36, 34.51, 34.63, 34.33, 34.33, 34.37, 34.32, 34.35, 34.31, 34.48, 34.13, 34.52, 34.5, 34.4, 34.44, 34.73, 34.72, 34.58),
    9916: (33.41, 33.83, 34.22, 34.14, 33.94, 33.5, 33.67, 33.44, 34.27, 34.13, 33.66, 34.15, 33.79, 33.44, 34.01, 33.6, 32.96, 33.07, 33.91, 34.15, 33.92, 33.66, 33.96, 33.56, 34.49, 33.31, 33.71, 33.27, 33.28, 33.43, 33.42, 33.43, 33.32, 34.08, 33.88, 33.22, 33.59, 34.24, 34.16, 33.08, 34.14, 34.01, 33.65, 33.61, 33.34, 33.45, 32.81, 34.08, 33.99, 33.56, 33.81, 34.01, 33.98, 33.38, 34.14, 33.85, 33.58, 33.68, 33.48, 33.86),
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
