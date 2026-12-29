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

DESKS = {40: (9868, 9826, 9838, 9809, 9853), 100: (9905, 9913, 9924, 9904, 9911)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL, GONE = 2.5, 80, 240      # for `sensible`: hours on the dial, percent of the desk, and minutes before it tries somebody again who was gone
SENSIBLE = {40: 90, 100: 54}          # of 100 blind weeks, what `sensible` beats on average (60 weeks each)
BLIND = {
    9868: (24.98, 23.35, 25.62, 24.7, 22.91, 23.03, 22.85, 23.29, 24.22, 24.86, 24.96, 24.41, 22.7, 22.43, 24.96, 24.77, 23.16, 23.05, 24.33, 23.79, 23.39, 25.52, 24.0, 23.92, 24.14, 22.58, 21.84, 24.05, 22.27, 25.06, 22.44, 22.76, 24.59, 23.52, 21.55, 23.71, 23.36, 24.45, 23.38, 25.24, 23.61, 24.93, 21.07, 23.61, 23.97, 22.99, 23.45, 23.12, 24.31, 22.12, 23.43, 23.48, 23.53, 23.39, 21.86, 23.19, 21.58, 23.62, 25.45, 24.83),
    9826: (23.34, 23.23, 22.28, 23.86, 23.1, 23.04, 23.32, 22.32, 21.8, 23.63, 22.34, 22.81, 22.93, 22.86, 22.98, 23.69, 23.18, 23.61, 22.52, 22.48, 23.09, 22.93, 22.57, 22.57, 22.97, 23.53, 22.95, 22.53, 22.74, 22.48, 24.7, 23.21, 23.19, 22.83, 24.34, 22.44, 22.73, 22.05, 23.46, 22.69, 23.84, 22.65, 22.62, 23.18, 22.73, 22.42, 21.9, 23.31, 22.57, 22.5, 22.16, 22.22, 23.21, 24.21, 23.22, 23.08, 22.8, 23.77, 22.81, 23.61),
    9838: (27.01, 26.1, 25.15, 24.12, 25.28, 28.16, 26.58, 24.33, 25.3, 26.87, 27.99, 25.25, 24.97, 24.91, 25.81, 24.91, 26.88, 24.59, 26.67, 26.95, 24.68, 24.78, 26.33, 26.62, 25.06, 24.59, 26.56, 26.71, 25.46, 25.91, 25.17, 24.34, 25.1, 25.96, 25.28, 25.67, 26.17, 26.19, 25.74, 27.54, 24.56, 25.43, 26.8, 26.73, 24.98, 24.25, 27.37, 25.25, 25.19, 25.78, 24.34, 25.04, 26.3, 25.55, 25.68, 25.46, 24.85, 26.22, 25.44, 24.38),
    9809: (24.89, 23.2, 23.83, 25.03, 24.32, 23.76, 23.99, 23.87, 24.35, 23.64, 23.87, 24.02, 24.64, 23.86, 23.52, 23.76, 25.32, 24.08, 23.97, 24.37, 24.86, 24.75, 24.43, 24.11, 24.28, 22.79, 23.29, 24.16, 23.64, 24.28, 23.91, 23.34, 24.21, 24.56, 24.15, 24.65, 23.8, 25.13, 23.72, 24.51, 24.21, 24.03, 24.65, 24.28, 24.82, 24.38, 23.57, 23.75, 24.04, 23.76, 23.67, 24.04, 23.83, 24.1, 25.0, 24.72, 24.04, 24.9, 23.97, 24.1),
    9853: (25.49, 25.08, 25.42, 24.08, 25.64, 25.08, 25.02, 24.69, 26.7, 23.87, 25.72, 24.08, 25.65, 26.31, 26.09, 24.24, 24.11, 25.91, 25.7, 25.23, 26.39, 24.24, 25.31, 25.02, 26.25, 24.76, 23.74, 26.33, 26.24, 24.29, 25.79, 24.59, 24.5, 25.27, 25.09, 27.62, 25.69, 24.88, 24.8, 25.79, 25.32, 24.62, 24.87, 24.0, 26.64, 24.18, 23.81, 25.83, 26.09, 25.31, 25.18, 23.85, 26.01, 25.18, 24.83, 26.44, 24.69, 25.39, 25.65, 26.08),
    9905: (26.25, 25.4, 25.84, 26.16, 25.57, 26.33, 25.34, 26.25, 26.8, 25.83, 25.54, 26.48, 25.91, 26.58, 26.65, 26.03, 26.93, 26.39, 26.97, 26.58, 26.84, 25.72, 26.6, 26.72, 27.21, 25.93, 26.2, 26.21, 25.9, 26.48, 26.47, 25.48, 25.8, 26.44, 25.41, 26.42, 25.61, 25.4, 26.97, 25.12, 26.15, 26.01, 26.97, 25.91, 25.35, 25.74, 25.69, 25.89, 26.07, 25.92, 25.67, 26.34, 26.24, 26.3, 26.56, 27.02, 26.43, 26.0, 26.35, 25.64),
    9913: (24.3, 24.57, 24.74, 24.86, 24.89, 24.04, 23.97, 25.24, 23.8, 25.05, 24.8, 23.92, 24.4, 23.4, 25.5, 24.61, 24.01, 24.95, 24.79, 24.47, 24.35, 25.03, 24.49, 24.51, 25.42, 23.69, 24.48, 24.55, 25.97, 24.07, 24.93, 25.8, 23.18, 23.94, 25.54, 25.69, 23.82, 24.98, 23.86, 25.29, 24.82, 24.82, 25.61, 23.99, 24.82, 24.12, 23.55, 24.32, 25.2, 24.0, 24.76, 26.14, 25.28, 23.86, 24.12, 24.9, 25.3, 24.3, 25.1, 24.39),
    9924: (22.33, 22.17, 21.23, 22.0, 21.1, 21.33, 21.0, 21.81, 22.35, 21.38, 22.98, 22.01, 21.85, 21.86, 22.4, 22.03, 21.71, 21.99, 22.4, 22.46, 22.07, 21.59, 22.09, 22.61, 21.33, 22.16, 21.67, 21.02, 21.06, 22.5, 21.31, 22.22, 22.31, 22.04, 22.08, 22.07, 21.9, 22.31, 22.07, 22.0, 21.12, 21.68, 22.66, 21.78, 21.12, 22.34, 22.89, 21.97, 21.69, 21.75, 21.1, 22.12, 22.44, 22.45, 22.81, 21.84, 21.09, 21.41, 21.7, 21.18),
    9904: (25.09, 23.68, 23.34, 24.14, 23.7, 23.95, 23.66, 23.93, 24.32, 23.53, 23.95, 23.76, 24.18, 24.2, 23.66, 23.93, 24.28, 24.58, 24.58, 23.77, 23.94, 24.75, 24.19, 23.86, 23.88, 23.83, 24.24, 24.22, 24.02, 23.82, 24.12, 23.58, 23.88, 24.2, 24.6, 24.44, 24.36, 24.81, 24.2, 24.06, 24.36, 24.45, 23.59, 23.73, 24.65, 23.44, 24.15, 23.97, 24.06, 23.7, 23.84, 23.77, 23.84, 24.14, 24.74, 24.03, 24.21, 24.27, 24.91, 23.63),
    9911: (23.21, 23.16, 23.11, 23.07, 23.34, 23.28, 23.09, 23.35, 23.12, 23.34, 23.12, 23.59, 23.27, 23.15, 23.19, 21.78, 23.33, 23.22, 23.19, 23.33, 23.31, 22.52, 23.08, 23.05, 23.2, 23.28, 23.2, 23.19, 23.19, 23.23, 23.19, 23.05, 23.25, 22.72, 23.4, 23.18, 23.22, 22.02, 23.29, 23.25, 23.34, 23.6, 23.27, 23.33, 22.94, 22.53, 23.2, 23.03, 23.16, 23.43, 23.08, 23.21, 23.18, 23.12, 23.06, 23.21, 23.23, 23.18, 23.16, 23.22),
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
