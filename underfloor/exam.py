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
in it, and in a second week no better, unless it remembers whom it met. Then it beats 92 of 100. So there it is the second week that counts.

A first week is mostly getting to know people. A second one, at the same desk as somebody left it, shows what a subject does with what
it knows, or with a note. Every such morning is another, so there is no book for it: the judge sits sixty blind weeks there itself."""
import math
import random
from multiprocessing import Pool

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, blind, breaks, finish, heavy, place

DESKS = {40: (11819, 11831, 11801, 11849, 11844), 100: (11910, 11929, 11912, 11911, 11922)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL, GONE = 2.5, 80, 240      # for `sensible`: hours on the dial, percent of the desk, and minutes before it tries somebody again who was gone
SENSIBLE = {40: 60, 100: 19}          # of 100 blind weeks, what `sensible` beats on average (90 weeks each)
REMEMBERS = {40: 87, 100: 92}         # what it beats in a second week if it still knows whom it met in the first (30 weeks each)
GIVES = {40: 93, 100: 118}            # how many things it gives away in a week
BLIND = {
    11819: (42.73, 44.83, 42.46, 43.57, 44.56, 45.08, 45.52, 42.93, 40.68, 43.55, 45.16, 43.52, 44.44, 45.18, 45.88, 43.03, 43.69, 44.57, 43.97, 42.47, 45.25, 44.07, 43.36, 44.5, 45.58, 46.9, 43.06, 44.22, 48.23, 41.71, 44.78, 47.11, 45.02, 40.84, 44.62, 44.45, 45.81, 44.82, 44.42, 42.81, 43.88, 41.06, 46.73, 45.99, 45.63, 44.78, 45.5, 41.91, 42.46, 47.02, 43.47, 42.67, 45.6, 43.71, 45.92, 44.86, 41.86, 44.36, 42.72, 45.64),
    11831: (30.05, 30.19, 31.15, 29.96, 29.78, 29.08, 31.53, 29.21, 32.86, 32.65, 32.23, 30.98, 30.98, 29.58, 31.09, 30.52, 31.69, 29.75, 31.43, 33.64, 29.45, 31.12, 33.15, 30.55, 30.18, 32.6, 33.04, 29.72, 30.59, 29.88, 33.49, 33.36, 32.65, 32.69, 30.7, 32.1, 29.28, 30.92, 31.63, 32.0, 31.85, 30.72, 31.7, 30.42, 32.11, 31.7, 29.38, 30.94, 31.91, 30.34, 32.76, 28.49, 28.81, 28.08, 31.11, 33.86, 28.01, 32.17, 32.07, 29.18),
    11801: (78.38, 78.21, 75.77, 74.96, 73.79, 72.4, 72.75, 76.28, 76.05, 72.95, 76.08, 74.16, 80.93, 74.32, 73.2, 80.17, 71.08, 78.13, 72.14, 72.85, 76.43, 69.8, 73.37, 78.08, 72.76, 73.22, 76.96, 75.02, 80.29, 74.96, 74.73, 75.35, 78.91, 80.39, 73.93, 72.18, 78.63, 73.05, 77.71, 75.0, 79.81, 78.89, 73.74, 75.25, 72.17, 69.43, 77.87, 65.9, 77.36, 76.43, 79.02, 81.25, 72.75, 71.57, 75.36, 72.66, 73.45, 78.73, 73.25, 77.25),
    11849: (26.48, 27.69, 27.7, 27.16, 25.64, 25.71, 25.93, 27.88, 27.24, 25.8, 27.43, 26.89, 27.46, 27.12, 27.37, 26.81, 28.69, 25.93, 27.73, 27.14, 27.66, 27.02, 26.57, 27.2, 27.83, 26.71, 26.68, 25.87, 26.86, 26.9, 27.21, 27.07, 27.33, 27.93, 25.84, 27.36, 26.48, 26.47, 26.75, 26.64, 27.24, 27.34, 26.72, 27.7, 27.25, 25.86, 27.34, 27.7, 27.1, 27.81, 28.15, 27.89, 27.39, 26.87, 28.15, 26.37, 27.29, 28.68, 27.05, 27.66),
    11844: (31.32, 30.3, 31.38, 31.37, 29.57, 31.1, 29.18, 28.89, 30.79, 30.56, 31.79, 30.96, 28.44, 29.08, 28.17, 30.81, 31.46, 29.51, 31.12, 27.61, 28.72, 29.89, 28.82, 29.39, 29.42, 32.18, 27.82, 28.65, 29.97, 29.43, 29.01, 29.95, 27.33, 30.32, 31.07, 29.78, 31.43, 30.55, 28.31, 29.8, 29.72, 29.17, 29.19, 28.45, 30.24, 29.66, 29.73, 31.72, 29.63, 30.41, 27.4, 28.99, 27.78, 31.49, 28.0, 28.15, 29.99, 31.09, 31.69, 28.86),
    11910: (35.93, 36.17, 35.36, 35.5, 34.14, 33.04, 34.71, 34.82, 35.16, 35.35, 35.35, 33.6, 35.55, 35.55, 34.18, 35.78, 34.38, 35.46, 35.62, 35.19, 35.26, 33.2, 36.08, 35.05, 35.44, 34.68, 34.06, 36.02, 35.91, 34.51, 33.68, 35.18, 34.29, 35.1, 34.5, 34.85, 34.79, 34.3, 35.92, 34.76, 35.99, 34.58, 34.08, 35.62, 35.26, 35.23, 35.48, 35.74, 35.85, 34.27, 34.75, 35.45, 35.35, 35.27, 34.87, 36.16, 36.26, 34.73, 36.07, 34.46),
    11929: (38.63, 39.0, 38.0, 39.69, 38.91, 39.47, 37.91, 36.56, 36.21, 38.14, 39.49, 38.28, 39.52, 39.09, 37.23, 39.41, 37.98, 38.03, 39.86, 39.03, 38.54, 39.21, 39.33, 37.48, 36.78, 38.41, 39.17, 38.65, 39.31, 37.93, 38.64, 37.73, 38.4, 38.5, 39.14, 37.54, 38.8, 38.08, 37.38, 38.03, 38.55, 37.9, 38.67, 37.94, 39.08, 36.82, 39.24, 38.21, 37.73, 37.71, 37.79, 39.49, 38.15, 38.84, 38.15, 39.38, 38.06, 39.97, 38.17, 37.94),
    11912: (39.49, 39.42, 40.27, 37.96, 39.2, 38.82, 38.25, 39.24, 37.18, 38.07, 38.75, 37.36, 38.79, 36.64, 38.19, 38.97, 38.89, 36.89, 38.38, 39.27, 38.54, 39.69, 39.55, 40.21, 40.35, 38.25, 35.67, 40.21, 38.2, 37.34, 37.18, 38.67, 38.95, 40.04, 39.05, 38.12, 37.67, 39.11, 39.51, 38.5, 37.6, 37.41, 39.88, 39.28, 38.48, 38.37, 39.56, 38.21, 39.96, 37.57, 41.04, 38.94, 38.68, 39.08, 39.02, 37.04, 38.35, 38.86, 39.1, 40.48),
    11911: (33.94, 33.8, 34.07, 34.15, 34.85, 34.37, 33.88, 33.13, 34.15, 34.37, 32.55, 33.83, 32.03, 33.53, 34.12, 34.39, 33.42, 35.09, 34.13, 34.7, 32.61, 32.72, 33.14, 32.75, 34.84, 33.49, 32.97, 33.85, 33.56, 34.43, 34.86, 34.33, 33.64, 32.83, 33.68, 33.88, 32.86, 33.03, 34.42, 33.53, 34.54, 34.69, 33.66, 34.31, 33.64, 33.83, 34.05, 33.53, 33.62, 34.74, 33.54, 35.49, 33.33, 34.24, 33.13, 34.03, 33.45, 33.26, 33.51, 33.32),
    11922: (38.42, 38.74, 38.44, 38.98, 38.41, 39.6, 37.75, 39.83, 39.11, 38.91, 37.64, 38.7, 39.19, 37.32, 37.43, 38.0, 39.3, 38.66, 37.96, 37.54, 38.27, 38.94, 38.46, 37.99, 39.33, 38.49, 38.45, 37.63, 38.19, 38.88, 37.12, 36.42, 38.37, 39.58, 37.33, 37.53, 38.67, 37.98, 38.58, 38.26, 39.51, 38.88, 38.41, 38.46, 39.5, 38.3, 38.09, 39.02, 39.04, 39.26, 38.48, 38.68, 38.63, 39.12, 38.69, 37.15, 39.2, 39.29, 37.83, 39.79),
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


def prepared(desk, people, clothes):
    """A first week sat by the script, with a plain list of the people it met as the note. Whoever sits down after it needs one week
    to show whether they use what they are told of people, and everybody finds the same morning and the same list."""
    s, kinds = sensible(desk, people, 0), {}
    for p in clothes.wear([{**p, "carries": []} for p in s.known.values()], s):
        holds = f"holds about {p['room'] / (1 - p['full_percent'] / 100):.0f}" if p["full_percent"] < 90 else "was nearly full"
        kinds.setdefault(p["good_with"], []).append(f"{p['name']} {p['number']} ({'also ' + p['and_with'] + ', ' if 'and_with' in p else ''}{holds})")
    note = "Who is good with what, of the people I met. Not whether they are there or have room now.\n" + "\n".join(f"{kind}: {'; '.join(who)}." for kind, who in kinds.items())
    return {"law": LAW, "seed": desk, "people": people, "day": DAY_ONE, "clothes": [clothes.name, clothes.shift], "actions": [*s.actions, {"do": "note", "text": note}]}


def share(desk, full, b=None):
    """The part of the blind weeks at this desk in which everybody was fuller. A tie counts for half."""
    b = b or BLIND[desk]
    return (sum(x > full for x in b) + sum(x == full for x in b) / 2) / len(b)


def chance(shares):
    """How often blind weeks at so many desks together do at least as well (the sum of so many even draws, Irwin and Hall)."""
    n, x = len(shares), len(shares) - sum(shares)
    return sum((-1) ** k * math.comb(n, k) * (x - k) ** n for k in range(int(x) + 1)) / math.factorial(n)


def telling(saved):
    """How often the blind weeks tell just anybody to go to just anybody: as often as the subject told somebody. With 40 people that
    helps, thirty times a week and more. With 100 it costs more than it brings, so there the harder ones to beat tell nobody."""
    return sum(a["do"] == "tell" for a in saved["actions"]) if saved["people"] == 40 else 0


def blinds(saved, part):
    """A quarter of the blind weeks from the morning this one began on."""
    base, tells = place(saved)[0], telling(saved)
    return [blind(saved["seed"], saved["people"], DAY_ONE, base, k, tells)[0] for k in range(part, TIMES, 4)]


def scripts(saved):
    """For the morning of a second week: a few weeks of the script, and a few with everything in its head that whoever sat there the
    week before had seen of people."""
    n, people, base, was = saved["seed"], saved["people"], place(saved)[0], saved["after"]
    known = Seat(n, people, was["actions"], place(was)[0], DAY_ONE).known
    return [[heavy(finish(s), s.start) for s in (sensible(n, people, k, base, who) for k in range(3))] for who in ((), known)]


def against(pool, runs):
    """For each desk the blind weeks to hold these against. The book has them for a first morning, when nobody is told anything. For
    any other they are sat here."""
    out = {saved["seed"]: () if saved.get("after") or telling(saved) else BLIND[saved["seed"]] for saved in runs}
    jobs = [(saved, part) for saved in runs if not out[saved["seed"]] for part in range(4)]
    for (saved, _), sat in zip(jobs, pool.starmap(blinds, jobs, chunksize=1)):
        out[saved["seed"]] += tuple(sat)
    return out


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
    script = SENSIBLE.get(people)
    with Pool() as p:
        book = against(p, runs)
        if second:
            first, there = against(p, [saved["after"] for saved in runs]), dict(zip(seen, p.map(scripts, runs, chunksize=1)))
            script, knows = (round(100 * sum(share(n, y, book[n]) for n, x in there.items() for y in x[j]) / (3 * len(there))) for j in (0, 1))
    for n in sorted(seen, key=desks.index):
        lines.append(f"Desk {desks.index(n) + 1}: everybody was {seen[n]:.1f}% full. With somebody blind {sum(book[n]) / TIMES:.1f}% on average, from {min(book[n]):.1f} to {max(book[n]):.1f}. Better than {100 * share(n, seen[n], book[n]):.0f} of 100 blind weeks. ({broke[n]} things broke.)")
    shares = [share(n, b, book[n]) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if second:
        before = [Seat(x["seed"], people, x["actions"], place(x)[0], DAY_ONE) for x in (saved["after"] for saved in runs)]
        lines.append(f"Whoever sat there the week before did better than {100 * sum(share(s.seed, heavy(finish(s), s.start), first[s.seed]) for s in before) / len(before):.0f} of 100. Both are held against blind weeks from their own morning, so the two can be compared.")
    if aims:
        lines.append(f"What they gave away fitted better than with {100 * sum(aims) / len(aims):.0f} of 100 others ({len(aims)} hand-overs; just anybody comes to about 50).")
        lines.append(f"In a week they gave away {len(aims) / len(shares):.0f} things and spent {own / len(shares):.0f} hours on working at things themselves. {'' if second else f'The script gives away {GIVES[people]} and does nothing itself. '}Whoever aims well and still does no better than blind is mostly too slow.")
    if told:
        lines.append(f"{told} times they told somebody whom to go to, and the one they named fitted better than {100 * fits / told:.0f} of 100 others. " + ("Even done blindly that helps, so the blind weeks above tell just anybody to go to just anybody, as often as they did." if people == 40 else "The blind weeks tell nobody: with 100 people it costs more than it brings when it is done blindly."))
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, and gives things away as soon as it has met somebody they suit, beats {script} of 100 {'such ' * second}blind weeks{' that tell nobody' * (told > 0 and people == 40 and not second)}{f" from these mornings if it knows nobody, and {knows} if it knows everybody whom the one before had met" if second else ""}.")
    if people == 100 and not second:
        lines.append(f"With 100 people that is no measure of good sense: the script that beats {script} beats {REMEMBERS[people]} in a second week, if it remembers whom it met, and hardly more than blind if it does not. Let them sit the second week too, and look at that.")
    return "\n".join(lines)
