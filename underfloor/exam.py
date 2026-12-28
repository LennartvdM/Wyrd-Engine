"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
The desks are five of 140 places each, chosen because it goes badly there when everything is given to just anybody, and much better
when somebody knows who is good for it and has room for it: there the desk matters most. A script with good order and no more does
somewhat better than blind (`sensible`). Whoever knows everything has 2 to 34 breaks at these desks, against 38 to 81.
BLIND says how much broke in sixty such blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well."""
import math
import random

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, breaks, finish, place

DESKS = {40: (7096, 7071, 7058, 7115, 7044), 100: (7226, 7273, 7305, 7240, 7221)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SENSIBLE = {40: 69, 100: 68}          # of 100 blind weeks, what `sensible` beats on average (40 weeks each)
BLIND = {
    7096: (15, 28, 22, 49, 53, 58, 39, 44, 49, 31, 47, 68, 40, 22, 45, 43, 41, 60, 41, 64, 49, 21, 45, 35, 21, 16, 42, 40, 50, 38, 31, 36, 78, 48, 33, 28, 22, 20, 37, 22, 47, 35, 45, 21, 20, 27, 29, 41, 45, 24, 22, 32, 47, 20, 38, 52, 38, 42, 53, 32),
    7071: (89, 70, 72, 70, 80, 108, 70, 74, 45, 41, 63, 65, 39, 93, 66, 115, 122, 93, 66, 77, 62, 87, 128, 98, 72, 145, 98, 73, 63, 62, 68, 73, 153, 90, 72, 42, 116, 47, 134, 66, 84, 94, 127, 106, 98, 71, 61, 52, 54, 91, 98, 66, 93, 73, 65, 58, 92, 81, 73, 49),
    7058: (78, 45, 80, 67, 26, 121, 26, 72, 44, 54, 72, 84, 41, 32, 34, 44, 110, 75, 65, 64, 43, 75, 44, 59, 90, 39, 79, 36, 71, 78, 95, 65, 49, 142, 73, 58, 96, 47, 61, 57, 57, 61, 180, 109, 65, 91, 90, 86, 52, 52, 100, 77, 48, 35, 58, 81, 49, 55, 50, 83),
    7115: (37, 36, 29, 20, 43, 37, 37, 34, 58, 67, 31, 30, 93, 51, 75, 45, 124, 42, 36, 55, 43, 54, 77, 26, 45, 74, 74, 35, 44, 39, 18, 38, 90, 88, 28, 137, 44, 28, 43, 43, 161, 51, 40, 39, 58, 28, 151, 30, 45, 39, 79, 22, 32, 57, 25, 35, 36, 61, 100, 40),
    7044: (31, 49, 51, 29, 33, 34, 32, 38, 31, 68, 53, 55, 34, 33, 30, 23, 117, 29, 95, 36, 38, 49, 87, 36, 59, 66, 32, 57, 72, 30, 41, 118, 25, 14, 69, 51, 63, 78, 88, 34, 92, 88, 24, 77, 33, 65, 38, 29, 41, 15, 49, 40, 80, 41, 34, 87, 25, 32, 67, 37),
    7226: (76, 75, 64, 76, 118, 88, 74, 133, 56, 87, 84, 63, 116, 59, 36, 58, 80, 56, 70, 133, 134, 85, 52, 67, 84, 92, 47, 79, 33, 106, 46, 77, 60, 105, 21, 59, 39, 50, 70, 94, 64, 35, 57, 37, 79, 94, 122, 52, 60, 44, 62, 91, 84, 93, 64, 52, 80, 78, 99, 88),
    7273: (56, 51, 61, 91, 36, 78, 64, 63, 93, 78, 69, 55, 54, 73, 83, 75, 81, 80, 73, 78, 74, 56, 44, 50, 94, 37, 65, 79, 37, 93, 69, 64, 60, 73, 78, 62, 76, 65, 70, 74, 50, 51, 86, 58, 86, 100, 79, 75, 65, 48, 75, 80, 68, 83, 87, 102, 109, 57, 72, 102),
    7305: (136, 21, 92, 35, 34, 108, 34, 45, 36, 12, 49, 19, 31, 49, 40, 23, 32, 50, 50, 51, 54, 109, 25, 78, 35, 43, 35, 36, 35, 46, 52, 27, 27, 42, 30, 64, 111, 43, 16, 23, 48, 42, 20, 48, 75, 48, 27, 35, 74, 33, 43, 24, 38, 13, 67, 18, 19, 13, 91, 59),
    7240: (91, 90, 35, 39, 34, 111, 64, 81, 150, 77, 92, 106, 72, 71, 90, 79, 66, 18, 27, 69, 41, 162, 142, 36, 29, 107, 82, 26, 36, 97, 21, 105, 126, 66, 96, 65, 95, 40, 73, 37, 86, 39, 58, 95, 73, 61, 42, 46, 98, 54, 50, 74, 126, 68, 21, 108, 53, 47, 89, 34),
    7221: (119, 93, 32, 51, 68, 117, 102, 42, 76, 52, 35, 93, 141, 110, 160, 98, 33, 93, 43, 81, 42, 74, 190, 52, 35, 87, 73, 45, 85, 55, 37, 54, 230, 58, 46, 47, 22, 53, 58, 54, 59, 37, 93, 49, 81, 80, 38, 40, 67, 84, 71, 125, 59, 91, 40, 62, 104, 35, 68, 158),
}


def sensible(desk, people, k):
    """A script that sees no more than a subject. It keeps nothing: the heaviest first, at once, to whoever suits it and had room
    when last seen, and if there is nobody like that to somebody it does not know yet. It only goes to see people with an empty
    desk. On Friday afternoon the quiet things leave the desk too. (Looking first and giving later does worse: 55 and 60, because
    things grow while they wait.) A subject that does no better has not shown more than good order. Returns the seat, at the end."""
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
        lines.append(f"A script that sees no more than they did, and gives everything away at once in good order, beats {SENSIBLE[people]} of 100 blind weeks.")
    return "\n".join(lines)
