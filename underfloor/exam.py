"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

There are two exams: with 40 people, nearly all of whom you can get to know in a week, and with 100, where you cannot.
What counts is how full everybody was in those seven days (`seat.heavy`). What broke is told too, but it is mostly luck.
The desks are five of 100 places, and of 40 with 100 people, chosen before anybody sat there, because it makes most difference
there whether everything goes to just anybody or to who is good for it and has room for it. They were chosen so that no way to
understand nothing (ask the next at once, or come back in ten minutes, or in thirty) does better there than the one in the book.
BLIND says how full everybody was in sixty blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well.
Whoever knows everything beats all of them, and an empty desk none.

An orderly script that sees what a subject sees beats 96 of 100 blind weeks with 40 people. There is hardly anything above that, so
that exam tells good order from none. With 100 it beats 78, and in a second week 76 if it remembers nobody and 91 if it remembers whom
it met: there it shows whether somebody uses what they know of people.

A first week is mostly getting to know people. A second one, at the same desk as somebody left it, shows what a subject does with what
it knows, or with a note. Every such morning is another, so there is no book for it: the judge sits sixty blind weeks there itself."""
import math
import random
from multiprocessing import Pool

from .beat import DAY, LAW, Beat
from .seat import SHUT, WEEKS, Refused, Seat, blind, breaks, finish, heavy, place

DESKS = {40: (12116, 12110, 12102, 12140, 12143), 100: (12214, 12227, 12204, 12218, 12211)}         # by the number of people
DAY_ONE, TIMES = 2, 60
SUITS, FULL, GONE = 2.5, 80, 240      # for `sensible`: hours on the dial, percent of the desk, and minutes before it tries somebody again who was gone
SENSIBLE = {40: 96, 100: 78}          # of 100 blind weeks, what `sensible` beats on average (90 weeks each)
REMEMBERS = {40: 100, 100: 91}         # what it beats in a second week if it still knows whom it met in the first (30 weeks each)
GIVES = {40: 89, 100: 126}            # how many things it gives away in a week
BLIND = {
    12116: (28.67, 29.8, 28.97, 29.65, 29.02, 29.05, 30.19, 29.32, 30.38, 29.2, 29.65, 29.48, 29.17, 29.0, 29.27, 28.68, 30.1, 29.0, 30.39, 29.23, 29.0, 29.52, 29.22, 29.4, 29.4, 29.86, 29.24, 29.5, 29.12, 28.3, 29.09, 29.02, 28.71, 30.33, 29.2, 29.89, 29.43, 28.85, 29.16, 28.67, 28.97, 29.42, 28.23, 28.83, 29.85, 29.81, 29.16, 28.27, 29.38, 30.72, 28.99, 29.62, 29.29, 28.48, 29.23, 29.12, 29.77, 28.96, 29.79, 28.98),
    12110: (35.72, 36.26, 36.0, 35.09, 35.54, 35.97, 36.62, 36.4, 35.69, 35.68, 35.71, 35.07, 35.76, 34.88, 36.01, 35.27, 35.98, 35.97, 36.29, 36.35, 36.78, 34.42, 36.73, 35.49, 36.29, 35.43, 37.32, 36.24, 35.52, 36.09, 35.75, 36.42, 36.71, 35.86, 36.12, 36.11, 36.16, 36.47, 34.43, 35.93, 34.67, 36.06, 35.61, 34.38, 36.49, 36.04, 36.27, 37.33, 36.74, 36.09, 35.99, 35.97, 36.32, 36.88, 35.92, 36.19, 35.11, 36.59, 36.36, 36.41),
    12102: (58.22, 56.54, 56.86, 56.04, 57.5, 57.32, 57.35, 58.88, 56.65, 56.73, 56.53, 57.61, 57.0, 57.76, 56.42, 57.53, 57.71, 56.23, 57.78, 57.72, 57.69, 57.68, 56.17, 57.2, 57.21, 57.12, 57.0, 57.42, 56.09, 56.38, 56.34, 56.45, 56.29, 58.86, 55.62, 58.0, 56.31, 56.89, 56.3, 58.7, 57.16, 58.2, 59.1, 58.01, 55.76, 57.33, 58.51, 57.6, 55.74, 57.02, 57.59, 58.0, 56.69, 56.95, 56.65, 57.07, 57.82, 56.17, 57.82, 57.92),
    12140: (43.14, 42.32, 43.15, 40.39, 43.25, 40.59, 41.38, 43.59, 41.42, 42.3, 45.06, 43.56, 43.26, 45.12, 43.69, 44.47, 42.53, 42.22, 43.88, 43.71, 43.7, 42.25, 42.82, 45.05, 43.13, 42.84, 43.28, 43.6, 43.05, 39.65, 43.53, 40.95, 41.71, 41.22, 42.16, 42.42, 42.55, 41.17, 42.62, 41.33, 42.3, 41.68, 43.47, 45.57, 44.8, 42.09, 42.23, 42.64, 44.44, 41.73, 43.3, 42.5, 44.07, 43.07, 43.36, 43.05, 42.68, 40.52, 41.48, 43.39),
    12143: (23.25, 24.35, 23.59, 23.37, 24.03, 23.45, 23.66, 23.75, 22.91, 23.21, 23.09, 22.47, 23.44, 23.11, 22.97, 23.16, 23.12, 23.69, 23.35, 23.3, 24.37, 24.06, 23.08, 23.77, 23.47, 23.15, 23.9, 23.68, 23.45, 23.09, 23.55, 23.45, 23.44, 23.47, 23.92, 24.04, 23.98, 22.6, 23.09, 23.08, 23.18, 23.22, 24.23, 23.3, 23.11, 23.88, 22.94, 23.47, 23.4, 23.61, 22.89, 23.86, 23.89, 24.45, 23.61, 23.65, 23.36, 24.22, 23.68, 23.22),
    12214: (39.94, 40.21, 40.16, 39.65, 41.17, 39.97, 40.16, 40.28, 40.2, 40.03, 40.25, 40.44, 40.08, 39.76, 40.11, 40.16, 40.5, 40.26, 40.5, 39.57, 39.61, 40.33, 40.0, 41.14, 39.87, 40.32, 40.57, 40.31, 40.89, 39.82, 39.53, 40.28, 39.94, 41.16, 39.74, 40.38, 39.27, 40.03, 39.37, 40.68, 40.27, 39.82, 40.13, 39.8, 40.08, 39.14, 40.19, 40.15, 40.66, 40.34, 41.18, 40.48, 40.31, 40.33, 41.11, 41.05, 40.62, 38.76, 40.65, 39.9),
    12227: (32.94, 32.74, 33.89, 33.2, 33.09, 33.32, 34.15, 33.43, 34.27, 32.83, 33.84, 33.17, 34.5, 32.46, 32.08, 33.29, 33.81, 33.41, 33.6, 34.05, 32.82, 34.02, 32.73, 31.94, 33.38, 34.41, 33.15, 34.34, 34.18, 33.25, 34.64, 32.76, 34.12, 33.06, 33.48, 32.47, 33.68, 33.7, 33.04, 34.37, 33.35, 33.18, 34.36, 33.38, 33.72, 34.98, 34.18, 33.65, 33.83, 33.58, 34.25, 33.03, 33.64, 33.52, 32.86, 33.56, 34.57, 32.82, 33.99, 33.05),
    12204: (30.95, 31.38, 31.38, 31.31, 31.39, 31.42, 30.62, 31.39, 31.27, 30.81, 31.94, 30.76, 32.07, 32.62, 32.34, 31.93, 30.63, 31.49, 31.01, 31.45, 30.15, 31.29, 31.0, 31.81, 32.31, 30.66, 31.46, 30.54, 31.23, 31.69, 31.72, 30.56, 31.02, 32.46, 30.73, 32.51, 30.93, 31.28, 33.29, 32.05, 31.32, 31.18, 32.38, 30.69, 31.2, 30.42, 30.82, 32.83, 32.33, 30.83, 31.16, 31.72, 31.39, 31.7, 31.91, 30.35, 31.12, 32.36, 31.94, 31.37),
    12218: (33.94, 33.42, 33.86, 33.23, 34.21, 34.38, 35.29, 34.4, 33.74, 33.56, 34.31, 34.37, 33.91, 33.69, 35.05, 33.96, 33.47, 34.65, 33.68, 33.65, 34.57, 33.73, 33.2, 35.67, 32.17, 35.33, 34.27, 35.07, 33.67, 34.39, 33.12, 34.62, 34.63, 34.59, 34.07, 33.96, 34.62, 34.29, 35.26, 33.97, 34.71, 34.28, 33.43, 34.19, 34.03, 33.55, 34.69, 34.35, 34.25, 33.53, 34.85, 35.02, 34.32, 34.56, 34.73, 34.23, 34.3, 34.66, 34.63, 33.74),
    12211: (43.21, 43.11, 44.29, 43.73, 44.77, 42.91, 44.3, 43.78, 43.04, 43.01, 44.75, 44.12, 45.22, 43.61, 43.48, 42.63, 44.68, 44.36, 44.4, 44.2, 43.83, 44.83, 42.8, 43.63, 42.57, 44.82, 43.75, 43.18, 43.86, 44.16, 44.2, 44.34, 42.43, 42.97, 42.57, 43.77, 43.63, 45.42, 44.45, 42.67, 43.44, 43.9, 43.08, 43.4, 42.52, 43.6, 42.49, 43.99, 41.58, 42.01, 44.56, 45.06, 43.1, 43.74, 42.05, 43.5, 43.73, 43.52, 43.57, 44.59),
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
    """How often the blind weeks tell just anybody to go to just anybody: as often as the subject told somebody. Thirty times a week and
    more, that helps even when done blindly."""
    return sum(a["do"] == "tell" for a in saved["actions"])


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
        lines.append(f"{told} times they told somebody whom to go to, and the one they named fitted better than {100 * fits / told:.0f} of 100 others. " + "Even done blindly that helps, so the blind weeks above tell just anybody to go to just anybody, as often as they did.")
    if len(shares) < len(desks):
        lines.append(f"Not an answer yet: {len(desks) - len(shares)} of the {len(desks)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite.")
        lines.append(f"A script that sees no more than they did, and gives things away as soon as it has met somebody they suit, beats {script} of 100 {'such ' * second}blind weeks{' that tell nobody' * (told > 0 and not second)}{f" from these mornings if it knows nobody, and {knows} if it knows everybody whom the one before had met" if second else ""}.")
    if people == 100 and not second:
        lines.append(f"With 100 people nobody can know them all in a week. In a second week the script beats {REMEMBERS[people]} if it remembers whom it met, and no more than in the first if it does not. Let them sit that one too: it shows whether they use what they know.")
    return "\n".join(lines)
