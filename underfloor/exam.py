"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
What counts is how full everybody was in those seven days (`seat.heavy`). What broke is told too, but it is mostly luck.
The desks are five of 100 places, and of 50 with 100 people, chosen before anybody sat there, because it makes most difference
there whether everything goes to just anybody or to who is good for it and has room for it.
BLIND says how full everybody was in sixty blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well.
Whoever knows everything beats 99 of 100, and an empty desk 5."""
import math
import random

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, breaks, finish, heavy, place

DESKS = {40: (9062, 9081, 9059, 9042, 9009), 100: (9222, 9203, 9234, 9248, 9219)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SENSIBLE = {40: 58, 100: 57}          # of 100 blind weeks, what `sensible` beats on average (40 weeks each)
BLIND = {
    9062: (43.37, 44.24, 42.66, 38.91, 40.86, 45.62, 41.18, 39.23, 42.62, 42.26, 42.81, 41.37, 43.72, 40.72, 43.41, 44.54, 45.24, 45.7, 40.53, 44.43, 41.5, 43.38, 37.6, 41.56, 36.84, 45.44, 43.28, 40.76, 42.16, 43.81, 41.77, 43.71, 41.8, 45.2, 45.95, 40.66, 40.81, 43.44, 42.99, 43.94, 39.95, 38.38, 42.58, 42.4, 44.42, 44.48, 40.11, 45.43, 41.03, 44.43, 42.81, 38.39, 43.48, 42.67, 41.81, 43.2, 44.07, 42.72, 39.17, 40.65),
    9081: (46.13, 46.97, 43.95, 43.71, 44.57, 46.74, 42.57, 43.03, 45.0, 44.98, 40.23, 43.46, 44.75, 47.9, 44.34, 47.08, 43.48, 47.62, 41.15, 42.8, 42.97, 47.0, 43.28, 44.25, 47.3, 44.16, 43.77, 41.77, 46.02, 48.85, 47.8, 43.05, 46.72, 43.27, 44.67, 49.39, 44.29, 43.51, 44.47, 44.06, 44.43, 45.19, 43.42, 44.6, 42.49, 44.06, 45.07, 46.2, 47.23, 47.13, 40.02, 42.98, 39.62, 43.39, 42.6, 44.49, 44.07, 44.26, 43.31, 45.17),
    9059: (58.5, 55.48, 57.03, 52.53, 56.16, 56.42, 59.08, 57.36, 57.78, 57.38, 57.47, 55.05, 57.81, 59.5, 56.51, 58.06, 56.6, 57.2, 57.4, 56.64, 58.43, 60.12, 57.82, 56.46, 57.82, 60.59, 59.32, 57.45, 55.47, 56.11, 54.74, 57.42, 57.57, 56.44, 55.66, 56.89, 59.59, 56.34, 60.31, 56.78, 57.88, 59.86, 56.22, 56.4, 55.84, 56.37, 56.04, 59.07, 57.08, 57.77, 54.81, 57.05, 59.77, 58.62, 56.97, 51.88, 57.9, 54.91, 58.95, 57.91),
    9042: (50.41, 47.21, 47.3, 50.94, 48.06, 50.67, 46.07, 43.94, 45.9, 49.72, 45.33, 46.82, 48.07, 42.96, 48.98, 49.23, 47.78, 46.84, 45.98, 43.27, 47.23, 47.22, 50.86, 47.29, 46.08, 45.38, 45.37, 47.38, 44.91, 50.05, 49.28, 45.34, 42.86, 47.49, 48.51, 42.8, 46.9, 43.95, 48.18, 48.72, 48.79, 46.36, 46.69, 46.8, 47.79, 44.59, 47.85, 45.63, 46.03, 48.76, 51.41, 46.58, 43.41, 47.48, 49.85, 48.45, 46.55, 49.67, 45.8, 48.88),
    9009: (43.64, 42.98, 43.74, 42.2, 40.95, 42.63, 42.5, 46.18, 46.35, 42.22, 44.16, 41.56, 45.23, 43.69, 42.49, 42.82, 44.16, 46.04, 48.78, 43.06, 44.61, 47.04, 42.32, 44.83, 44.28, 46.67, 42.71, 43.22, 42.11, 44.91, 43.73, 45.76, 39.9, 47.98, 43.62, 43.05, 45.1, 44.63, 48.05, 41.43, 42.63, 47.76, 42.35, 42.43, 47.25, 43.24, 41.68, 42.61, 44.7, 40.67, 43.12, 42.19, 43.66, 45.12, 41.87, 45.83, 45.9, 43.87, 43.5, 47.02),
    9222: (38.32, 38.26, 37.87, 38.71, 36.29, 38.89, 37.82, 38.29, 36.9, 38.37, 36.51, 36.64, 38.06, 37.63, 36.56, 37.5, 37.03, 40.2, 36.39, 36.86, 37.32, 38.83, 38.24, 37.59, 37.07, 37.46, 38.24, 36.58, 37.02, 37.01, 37.07, 37.73, 36.83, 37.92, 38.22, 37.52, 37.79, 40.23, 37.66, 37.97, 37.65, 37.87, 37.85, 37.6, 36.73, 38.85, 37.39, 37.52, 38.47, 36.7, 36.49, 38.42, 37.56, 38.14, 36.66, 38.19, 37.72, 38.43, 36.96, 37.75),
    9203: (35.73, 35.92, 37.16, 36.08, 35.84, 37.35, 37.62, 39.36, 36.14, 35.54, 35.71, 37.72, 36.38, 35.62, 38.03, 35.62, 34.99, 36.63, 36.56, 36.13, 37.02, 36.59, 36.66, 36.1, 36.24, 36.63, 35.84, 36.55, 38.28, 37.48, 35.58, 36.05, 37.16, 37.31, 35.44, 36.22, 35.19, 35.36, 35.22, 37.68, 36.56, 37.07, 37.63, 36.98, 35.62, 37.37, 36.76, 35.44, 35.71, 36.66, 37.41, 36.91, 35.91, 36.12, 36.95, 36.36, 36.41, 36.1, 39.46, 35.59),
    9234: (35.52, 34.84, 35.25, 35.5, 36.16, 34.65, 35.56, 35.48, 35.93, 35.41, 36.18, 35.07, 36.9, 35.41, 35.66, 35.79, 35.85, 34.73, 36.03, 34.73, 35.64, 36.09, 34.97, 35.26, 34.2, 36.31, 35.96, 34.49, 34.88, 36.68, 35.55, 36.27, 34.59, 35.68, 35.23, 35.37, 36.55, 35.38, 37.26, 35.8, 37.41, 35.3, 35.68, 35.77, 34.6, 36.03, 34.39, 35.98, 35.97, 35.47, 35.03, 35.42, 36.14, 35.78, 35.65, 36.67, 35.3, 36.26, 36.46, 36.69),
    9248: (37.96, 38.76, 38.59, 37.66, 37.6, 39.19, 37.52, 37.07, 37.99, 38.54, 38.04, 38.51, 38.8, 38.25, 38.91, 39.26, 38.2, 38.96, 38.82, 38.11, 37.87, 38.38, 39.15, 38.48, 37.21, 39.7, 37.23, 38.45, 37.65, 37.46, 38.74, 39.07, 39.86, 37.79, 38.21, 38.24, 38.01, 39.18, 37.49, 39.05, 38.44, 38.09, 38.29, 38.64, 39.23, 37.0, 37.65, 39.02, 37.99, 38.44, 38.61, 39.29, 38.0, 39.01, 38.52, 39.41, 39.17, 38.45, 39.03, 38.69),
    9219: (37.73, 37.9, 38.1, 38.37, 37.95, 38.04, 38.21, 37.94, 38.46, 38.37, 41.15, 37.93, 37.9, 37.59, 37.99, 38.57, 37.88, 37.54, 38.44, 38.42, 37.57, 38.09, 37.85, 37.87, 36.97, 37.72, 37.89, 38.79, 37.71, 37.47, 37.55, 38.56, 37.55, 37.66, 37.32, 38.71, 36.98, 36.8, 37.62, 36.85, 38.62, 37.66, 37.41, 38.1, 37.7, 36.99, 37.63, 37.8, 38.51, 37.9, 38.35, 38.51, 37.56, 38.36, 37.85, 38.22, 38.16, 38.39, 38.03, 38.9),
}


def sensible(desk, people, k):
    """A script that sees no more than a subject. It keeps nothing: the heaviest first, at once, to whoever suits it and had room
    when last seen, and if there is nobody like that to somebody it does not know yet. It only goes to see people with an empty
    desk. On Friday afternoon the quiet things leave the desk too. A subject that does no better has not shown more than good order. Returns the seat, at the end."""
    s = Seat(desk, people, (), Beat(desk, people).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
    dice, given, seen, last, w = random.Random(k), {}, {}, {}, s.w
    order = dice.sample(range(1, people), people - 1)
    while w.now < s.end:
        d, act = s.desk(), None
        friday = w.now // DAY % 7 == 4
        things = sorted(d["on_your_desk"], key=lambda b: -b["weight"]) + (d["asleep"] if friday and w.now % DAY >= SHUT - 70 else [])
        if things:
            b, fits = things[0], []
            for p in d["visited"]:
                off = abs(p["good_at_point"] - b["point"])
                if p["number"] != b.get("from") and p["room"] - given.get(p["number"], 0) >= 1.1 * b["weight"]:
                    fits.append((min(off, 12 - off), p["number"]))
            if fits and min(fits)[0] <= 2.5:
                to = min(fits)[1]
            else:
                rest = [i for i in order if i != b.get("from") and i not in seen] or order
                to = min(rest, key=lambda i: (last.get(i, -1), dice.random()))
            act = {"do": "hand", "id": b["id"], "to": to}
        else:
            act = {"do": "visit", "to": next((i for i in order if i not in seen), None) or min(seen, key=seen.get)}
        try:
            s.act(act, look=False)
            if act["do"] == "hand":
                given[to], last[to] = given.get(to, 0) + b["weight"], w.now
            else:
                seen[act["to"]] = w.now
                given.pop(act["to"], None)
        except Refused:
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
        lines.append(f"A script that sees no more than they did, and gives everything away at once in good order, beats {SENSIBLE[people]} of 100 blind weeks.")
    return "\n".join(lines)
