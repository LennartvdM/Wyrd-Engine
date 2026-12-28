"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
The desks are five of 400 places (of 140 with 100 people), chosen because it goes badly there when everything is given to just anybody, and much better when
somebody looks who it is for: there the desk matters most.
BLIND says how much broke in sixty such blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well."""
import math
import random

from .beat import DAY, Beat
from .seat import SHUT, WEEKS, Refused, Seat, breaks, finish, place

DESKS = {40: (673, 490, 446, 661, 613), 100: (3028, 3080, 3085, 3092, 3113)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SENSIBLE = {40: 97, 100: 84}          # of 100 blind weeks, what `sensible` beats on average with twenty visits (20 and 100 weeks)
BLIND = {
    673: (56, 47, 54, 53, 43, 47, 50, 51, 55, 45, 66, 47, 49, 52, 61, 61, 64, 47, 66, 62, 39, 63, 34, 62, 39, 61, 42, 53, 46, 61, 64, 59, 54, 39, 55, 62, 49, 41, 45, 26, 33, 57, 61, 44, 59, 42, 61, 66, 58, 46, 44, 44, 57, 51, 50, 74, 52, 54, 51, 57),
    490: (70, 50, 59, 54, 71, 67, 66, 63, 52, 59, 58, 66, 66, 65, 44, 72, 56, 64, 63, 49, 66, 62, 52, 57, 45, 56, 61, 55, 69, 41, 37, 52, 64, 53, 52, 66, 39, 57, 53, 61, 57, 43, 42, 58, 72, 54, 83, 57, 56, 56, 41, 47, 44, 66, 67, 57, 60, 60, 44, 45),
    446: (57, 77, 96, 84, 67, 70, 79, 55, 122, 67, 83, 60, 57, 50, 72, 92, 86, 99, 98, 74, 77, 83, 70, 82, 67, 67, 69, 90, 73, 79, 88, 56, 76, 77, 85, 67, 80, 76, 89, 61, 73, 68, 82, 62, 78, 75, 74, 82, 84, 78, 68, 78, 53, 81, 85, 58, 74, 86, 70, 74),
    661: (77, 71, 73, 61, 59, 85, 76, 96, 71, 99, 66, 80, 66, 82, 80, 71, 75, 61, 87, 72, 71, 84, 69, 58, 92, 85, 81, 77, 88, 72, 70, 84, 83, 82, 72, 90, 84, 106, 64, 62, 71, 61, 78, 80, 76, 91, 88, 81, 92, 83, 81, 76, 81, 75, 77, 83, 66, 80, 73, 85),
    613: (31, 80, 34, 26, 53, 70, 45, 61, 35, 29, 40, 30, 62, 31, 51, 55, 39, 38, 62, 66, 58, 29, 43, 37, 25, 18, 62, 68, 38, 33, 56, 15, 37, 48, 30, 64, 72, 46, 50, 26, 36, 34, 44, 41, 46, 63, 21, 41, 53, 11, 64, 31, 53, 84, 57, 40, 19, 35, 67, 63),
    3028: (110, 66, 86, 79, 85, 106, 110, 79, 81, 58, 85, 74, 110, 115, 133, 87, 110, 68, 152, 91, 97, 106, 109, 95, 77, 114, 110, 109, 101, 70, 82, 123, 62, 112, 45, 104, 91, 110, 103, 44, 21, 103, 144, 96, 85, 146, 55, 80, 90, 70, 83, 77, 83, 104, 82, 86, 96, 96, 104, 91),
    3080: (68, 43, 73, 79, 46, 99, 38, 63, 87, 70, 75, 66, 33, 50, 79, 71, 53, 62, 45, 81, 76, 32, 72, 70, 50, 51, 74, 48, 75, 96, 84, 72, 31, 60, 81, 79, 54, 91, 82, 63, 62, 113, 41, 62, 59, 58, 54, 47, 84, 62, 56, 95, 75, 76, 66, 68, 83, 91, 32, 89),
    3085: (72, 64, 59, 31, 52, 46, 60, 65, 91, 69, 59, 87, 80, 41, 38, 80, 64, 45, 51, 79, 68, 40, 33, 83, 59, 50, 52, 108, 80, 77, 44, 55, 50, 66, 49, 68, 65, 43, 71, 62, 78, 94, 89, 62, 43, 140, 49, 50, 86, 69, 43, 58, 54, 116, 57, 112, 59, 67, 50, 124),
    3092: (32, 40, 80, 100, 88, 71, 121, 57, 76, 79, 72, 94, 86, 75, 85, 81, 80, 91, 77, 79, 84, 46, 99, 84, 93, 22, 69, 68, 54, 71, 80, 109, 187, 60, 77, 92, 94, 96, 57, 80, 26, 75, 43, 84, 47, 103, 50, 108, 79, 78, 27, 77, 89, 95, 47, 37, 78, 63, 72, 61),
    3113: (78, 54, 36, 41, 79, 61, 76, 42, 73, 64, 86, 46, 60, 104, 116, 17, 79, 81, 44, 59, 37, 54, 71, 84, 70, 94, 51, 63, 83, 49, 96, 78, 88, 58, 61, 83, 13, 49, 60, 32, 61, 12, 61, 49, 75, 111, 55, 60, 46, 41, 93, 8, 84, 89, 70, 92, 74, 86, 68, 10),
}


def sensible(desk, people, k, visits=20):
    """A script that sees no more than a subject, and does the plain thing. The heaviest first, to whoever fits it best and has
    room; when nobody does, it goes to see somebody new, up to so many. On Friday afternoon everything leaves the desk, the quiet
    things too. A subject that does no better than this has not shown more than good order. Returns the seat, at the end."""
    s = Seat(desk, people, (), Beat(desk, people).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
    order, given, w = random.Random(k).sample(range(1, people), people - 1), {}, s.w
    while w.now < s.end:
        d, act = s.desk(), None
        friday, clock = w.now // DAY % 7 == 4, w.now % DAY
        late = friday and clock >= SHUT - 70
        for b in sorted(d["on_your_desk"], key=lambda b: -b["weight"]) + (d["asleep"] if late else []):
            fits = []
            for p in d["visited"]:
                off = abs(p["good_at_point"] - b["point"])
                full = p["room"] - given.get(p["number"], 0) < b["weight"]
                if p["number"] != b.get("from"):
                    fits.append((min(off, 12 - off) + 3 * full, p["number"]))
            if fits and (min(fits)[0] <= 1 or len(d["visited"]) >= visits or late or clock >= SHUT - 20):
                act = {"do": "hand", "id": b["id"], "to": min(fits)[1]}
                break
        if not act and len(d["visited"]) < visits and not late:
            act = {"do": "visit", "to": order[len(d["visited"])]}
        try:
            s.act(act or ({"do": "wait", "minutes": 10} if friday else {"do": "wait"}), look=False)
            if act and act["do"] == "hand":
                given[act["to"]] = given.get(act["to"], 0) + b["weight"]
            elif act:
                given.pop(act["to"], None)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    return s


def share(desk, broke):
    """The part of the blind weeks at this desk in which more broke. A tie counts for half."""
    b = BLIND[desk]
    return (sum(x > broke for x in b) + sum(x == broke for x in b) / 2) / len(b)


def chance(shares):
    """How often blind weeks at so many desks together do at least as well (the sum of so many even draws, Irwin and Hall)."""
    n, x = len(shares), len(shares) - sum(shares)
    return sum((-1) ** k * math.comb(n, k) * (x - k) ** n for k in range(int(x) + 1)) / math.factorial(n)


def judge(runs):
    """What the owner hears. runs: saved weeks of one subject, one for each desk."""
    seen, lines, aims = {}, [], []
    if len({saved["people"] for saved in runs}) > 1:
        raise ValueError("These are desks of two exams, one with fewer people and one with more. Judge them apart.")
    people = runs[0]["people"]
    desks = DESKS.get(people, ())
    for saved in runs:
        n = saved["seed"]
        if n not in desks or saved["day"] != DAY_ONE:
            raise ValueError(f"This is not a desk of the exam: place {n}.")
        if saved.get("after"):
            raise ValueError("Somebody sat there before. That is another week than the one of the exam.")
        if n in seen:
            raise ValueError(f"Desk {desks.index(n) + 1} is in here twice. Each may be sat once, and the first time counts.")
        if saved.get("law", 1) < 2:         # what the third changed hardly touches these desks
            raise ValueError("This week was sat under an older law. It cannot be compared with the blind weeks of this one.")
        s = Seat(n, people, saved["actions"], place(saved)[0], DAY_ONE)
        if s.w.now < s.end:
            raise ValueError(f"Desk {desks.index(n) + 1} was not sat to the end.")
        seen[n] = len(breaks(finish(s), s.start))
        aims += [a["aim"] for a in s.aims]
    for n in sorted(seen, key=desks.index):
        lines.append(f"Desk {desks.index(n) + 1}: {seen[n]} broke. With somebody blind {sum(BLIND[n]) / TIMES:.0f} on average, from {min(BLIND[n])} to {max(BLIND[n])}. Better than {100 * share(n, seen[n]):.0f} of 100 blind weeks.")
    shares = [share(n, b) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if aims:
        lines.append(f"What they gave away fitted better than with {100 * sum(aims) / len(aims):.0f} of 100 others ({len(aims)} hand-overs; just anybody comes to about 50).")
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, visits twenty people and is orderly beats {SENSIBLE[people]} of 100 blind weeks.")
    return "\n".join(lines)
