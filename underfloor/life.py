"""The beat held against real life. Any record of who handed something to whom, and when, will do: mail, tickets, a register.

Nothing here has a unit, so that a busy place and a quiet one can be compared. Time is counted in events of the whole place: that
takes out nights, holidays and seasons. And everything is also measured with the moments shuffled over the same hand-overs. What
is left after shuffling says who works with whom, what is gone was the beat.

The log is read here and goes nowhere."""
import csv
import math
import random
import statistics
from collections import Counter, defaultdict
from datetime import datetime

from .beat import DAY, Beat

SETTLE = 26                         # weeks before anybody looks
MEASURES = {                        # how each is told to the owner
    "gets": "what one person gets comes in bursts",
    "sends": "what one person passes on goes in bursts",
    "pair": "between two people it goes in bursts",
    "memory": "a long silence follows a long silence",
    "day": "who was busy on one day is so on the next, times what chance gives",
    "week": "and five days later",
    "month": "and twenty days later",
    "wakes": "after three quiet days people begin by giving, times what is usual",
    "top": "the busiest tenth of the people get",
    "favourite": "of what somebody passes on, their favourite gets",
    "same": "it goes to the same one as the last time",
    "back": "it goes to whoever last came to them",
    "soon": "the same, when that was less than an hour ago",
    "both": "pairs in which it goes both ways",
    "endless": "between two it goes back and forth more than ten times in a row",
    "new": "in the second half, between two who never had to do with each other",
}
REAL = {                            # the same in the mail of two real places, half a year each: four departments of a research institute (from, to), and a factory
    "gets": (.14, .20, .23), "sends": (.19, .24, .21), "pair": (.18, .25, .19), "memory": (.07, .10, .13), "day": (1.11, 1.31, 1.09),
    "week": (1.00, 1.21, 1.01), "month": (.99, 1.02, 1.03), "wakes": (.88, 1.03, 1.11), "top": (.28, .43, .40), "favourite": (.37, .46, .32),
    "same": (.28, .38, .25), "back": (.31, .40, .37), "soon": (.51, .65, .53), "both": (.64, .79, .75), "endless": (.01, .02, .04),
    "new": (.03, .20, .04), "lasts": (.48, .86, .68)}
LATER = {"day": 1, "week": 5, "month": 20}
SHARES = ("top", "favourite", "same", "back", "soon", "both", "endless", "new", "lasts")


def read(file):
    """A csv with the columns when, from and to. when: a date and time, or a number of seconds."""
    with open(file, newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        if not {"when", "from", "to"} <= set(rows.fieldnames or ()):
            raise ValueError("The first line must name the columns: when,from,to")
        out = {}
        for n, r in enumerate(rows, 2):
            try:
                t = float(r["when"])
            except ValueError:
                try:
                    t = datetime.fromisoformat(r["when"].strip()).timestamp()
                except ValueError:
                    raise ValueError(f"Line {n}: {r['when']!r} is not a time. Write 2026-01-31 14:05, or seconds.") from None
            if r["from"] and r["to"] and r["from"] != r["to"]:
                out.setdefault((t, r["from"]), []).append(r["to"])
    dice = random.Random(1)             # one mail to ten people is one mail. Which of the ten counts, chance decides
    out = [(t, a, dice.choice(to)) for (t, a), to in out.items()]
    if len(out) < 500:
        raise ValueError(f"There are {len(out)} hand-overs in it. Below 500 this says nothing.")
    return sorted(out, key=lambda e: e[0])


def passes(seed, people, weeks=26):
    """The same record of a place under the law: who gave something to whom. What somebody finished goes back to whose it is, and
    that counts too: in mail it is the answer, in a hospital the patient who comes back to the ward."""
    w = Beat(seed, people).run((SETTLE + weeks) * 7)
    return [(e[0], e[3], e[4]) for e in w.events if e[1] in ("pass", "done") and e[0] >= SETTLE * 7 * DAY and e[3] != e[4]]


def shuffled(log, k=1):
    order = [e[1:] for e in log]
    random.Random(k).shuffle(order)
    return [(e[0], *o) for e, o in zip(log, order)]


def _burst(at):
    """Goh and Barabasi's, corrected for short rows (Kim and Jo, 2016). 0: as chance would. 1: all at once. Below 0: like a clock."""
    gaps = [b - a for a, b in zip(at, at[1:])]
    n, r = len(gaps), statistics.pstdev(gaps) / statistics.mean(gaps)
    return (math.sqrt(n + 1) * r - math.sqrt(n - 1)) / ((math.sqrt(n + 1) - 2) * r + math.sqrt(n - 1))


def _memory(at):
    g = [b - a for a, b in zip(at, at[1:])]
    return statistics.correlation(g[:-1], g[1:]) if len(set(g[:-1])) > 1 < len(set(g[1:])) else 0


def _ebb(sent, times, day):
    """Whoever passes on much today, how much more than usual do they so many days later? 1: no more than chance would have it.
    Days on which hardly anybody does anything do not count. It does not matter how much of what happened is in the record."""
    many = Counter(int(t // day) for t in times)
    usual = statistics.median(many.values())
    days = [d for d in sorted(many) if many[d] > usual / 3]
    if len(days) < 60:
        return dict.fromkeys(LATER)
    at, total = {d: i for i, d in enumerate(days)}, sum(many[d] for d in days)
    share, seen, due = [many[d] / total for d in days], Counter(), Counter()
    for mine in sent.values():
        if len(mine) >= 60:
            did = Counter(at[d] for i in mine if (d := int(times[i] // day)) in at)
            for k, lag in LATER.items():
                seen[k] += sum(n * did[i + lag] for i, n in did.items())
                due[k] += sum(did.values()) ** 2 * sum(x * y for x, y in zip(share, share[lag:]))
    return {k: seen[k] / due[k] if due[k] else None for k in LATER}


def _wakes(log, day):
    """Who has not been in the record for three days or more on which others were: is the first thing after that something they pass
    on, or do they get something? Set against what each of them does more often anyway. 1: no difference."""
    many, own = Counter(int(t // day) for t, _, _ in log), defaultdict(list)
    usual = statistics.median(many.values())
    at = {d: i for i, d in enumerate(d for d in sorted(many) if many[d] > usual / 3)}
    for t, a, b in log:
        if (i := at.get(int(t // day))) is not None:
            own[a].append((i, 1)), own[b].append((i, 0))
    first = due = n = 0
    for x in own.values():
        if len(x) >= 60:
            gives = sum(k for _, k in x) / len(x)
            for (i, _), (j, k) in zip(x, x[1:]):
                if j - i > 3:
                    first, due, n = first + k, due + gives, n + 1
    return first / due if n >= 30 and due else None


def measure(log, day=DAY):
    """day: how long one is in the record."""
    sent, got, pair = defaultdict(list), defaultdict(list), defaultdict(list)
    last_from, last_to, seen, turns, rows = {}, {}, set(), {}, []
    same, back, soon, new, came = [], [], [], [], {}
    for i, (t, a, b) in enumerate(log):
        sent[a].append(i), got[b].append(i), pair[a, b].append(i)
        if a in last_to:
            same.append(last_to[a] == b)
        if a in last_from:
            back.append(last_from[a] == b)
            if t - came[a] < day / 24:
                soon.append(last_from[a] == b)
        who, n = turns.get(p := frozenset((a, b)), (a, 0))
        if n and who == a:                  # the same one again: whatever went on between them is over
            rows.append(n)
        turns[p] = a, 1 if who == a else n + 1
        if i >= len(log) / 2:
            new.append((a, b) not in seen)
        last_to[a], last_from[b], came[b] = b, a, t
        seen.add((a, b))
    rows += [n for _, n in turns.values()]
    mean = lambda x: statistics.mean(x) if (x := list(x)) else None
    most = Counter()
    for (a, _), at in pair.items():
        most[a] = max(most[a], len(at))
    crowd = sorted((len(x) for x in got.values()), reverse=True)
    return {"gets": mean(_burst(x) for x in got.values() if len(x) >= 30), "sends": mean(_burst(x) for x in sent.values() if len(x) >= 30),
            "pair": mean(_burst(x) for x in pair.values() if len(x) >= 15), "memory": mean(_memory(x) for x in got.values() if len(x) >= 60),
            **_ebb(sent, [e[0] for e in log], day), "wakes": _wakes(log, day), "top": sum(crowd[:max(1, len(set(sent) | set(got)) // 10)]) / len(log), "favourite": mean(most[a] / len(x) for a, x in sent.items() if len(x) >= 20),
            "same": mean(same), "back": mean(back), "soon": mean(soon), "both": mean((b, a) in pair for a, b in pair), "endless": sum(n for n in rows if n > 10) / len(log), "new": mean(new)}


def circles(log, each=None, seed=1):
    """With how many somebody has to do, and how often two of those have to do with each other, times what chance gives. Chance: everybody
    keeps as many, but not the same ones. each: take only so many hand-overs per person, by chance, for who says more meets more."""
    dice, people = random.Random(seed), {x for e in log for x in e[1:]}
    log = dice.sample(log, min(len(log), round((each or len(log)) * len(people))))
    often = Counter(frozenset(e[1:]) for e in log)
    ties = [tuple(sorted(p, key=str)) for p, n in often.items() if n >= 3]      # twice may be chance

    def closed(ties):
        near = defaultdict(set)
        for a, b in ties:
            near[a].add(b), near[b].add(a)
        shares = [sum(b in near[a] for a in x for b in x if a != b) / (len(x) * (len(x) - 1)) for x in near.values() if len(x) > 1]
        return sum(shares) / max(1, len(shares))

    true, there = closed(ties), set(map(frozenset, ties))
    for _ in range(20 * len(ties)):                     # two pairs swap partners, again and again
        i, j = dice.randrange(len(ties)), dice.randrange(len(ties))
        (a, b), (c, d) = ties[i], ties[j][::dice.choice((1, -1))]
        if len({a, b, c, d}) == 4 and not {frozenset((a, d)), frozenset((c, b))} & there:
            there -= {frozenset((a, b)), frozenset((c, d))}
            there |= {frozenset((a, d)), frozenset((c, b))}
            ties[i], ties[j] = (a, d), (c, b)
    by_chance = closed(ties)
    return 2 * len(often) / len(people), true / by_chance if by_chance else None


def lasts(log, day=DAY, apart=5, each=10, seed=1):
    """Of what somebody passes on, the share that goes to one with whom they already had to do in the four weeks that began twenty weeks
    before. Counted among those who were there both times, with as much said by each in both: who says more is found again sooner."""
    dice, blocks, start = random.Random(seed), defaultdict(list), log[0][0]
    for t, a, b in log:
        blocks[int((t - start) // (28 * day))].append((a, b))
    take = each * len({x for e in log for x in e[1:]})
    blocks = {i: dice.sample(x, min(take, len(x))) for i, x in blocks.items()}
    there = {i: {p for e in x for p in e} for i, x in blocks.items()}
    out = []
    for i in blocks:
        if i - apart in blocks:
            both, met = there[i] & there[i - apart], {frozenset(e) for e in blocks[i - apart]}
            now = [frozenset(e) in met for e in blocks[i] if both.issuperset(e)]
            if len(now) >= 50:
                out.append(sum(now) / len(now))
    return statistics.mean(out) if out else None


def against(log, seeds=(11, 12, 13)):
    """What a real record and places of the same size under the law have in common, as text for the owner."""
    n = len({x for e in log for x in e[1:]})
    size = min(150, max(12, n))
    real, chance = measure(log, 86400), measure(shuffled(log), 86400)
    runs = [passes(s, size) for s in seeds]
    law = [measure(r) for r in runs]
    say = lambda k, x: "-" if x is None else f"{100 * x:.0f}%" if k in SHARES else f"{x:.2f}"
    out = [f"The record: {len(log)} hand-overs between {n} people. The law: {len(seeds)} places of {size} people, half a year each.", "",
           f"{'':68}{'record':>8}{'shuffled':>10}{'the law':>16}{'an institute':>16}{'a factory':>11}"]
    known = lambda k: f"{f'{say(k, REAL[k][0])} to {say(k, REAL[k][1])}':>16}{say(k, REAL[k][2]):>11}"
    for k, what in MEASURES.items():
        have = [m[k] for m in law if m[k] is not None]
        span = f"{say(k, min(have))} to {say(k, max(have))}" if have else "-"
        near = have and real[k] is not None and min(have) - .1 <= real[k] <= max(have) + .1
        out.append(f"{what:68}{say(k, real[k]):>8}{say(k, chance[k]):>10}{span:>16}{known(k)}" + ("" if near or real[k] is None or not have else "   far off"))
    here, there = circles(log), [circles(r, len(log) / n) for r in runs]            # as much said by each, or it is no comparison
    for k, (what, far) in enumerate((("with how many somebody has to do", 1.5), ("how often two of those have to do with each other, times chance", 2))):
        have = [x[k] for x in there if x[k]]
        if here[k] and have:
            out.append(f"{what:68}{here[k]:>8.1f}{'':>10}{f'{min(have):.1f} to {max(have):.1f}':>16}" + ("" if min(have) / far <= here[k] <= max(have) * far else "   far off"))
    here, there = lasts(log, 86400), [x for r in runs if (x := lasts(r)) is not None]
    if here is not None and there:
        out.append(f"{'it goes to one they already had to do with twenty weeks before':68}{f'{100 * here:.0f}%':>8}{'':>10}{f'{100 * min(there):.0f}% to {100 * max(there):.0f}%':>16}{known('lasts')}" + ("" if min(there) - .1 <= here <= max(there) + .1 else "   far off"))
    return "\n".join(out + ["", "An institute, a factory: the mail of four departments of a research institute, and of a company that makes things (160 people). Two real places, to see how far apart those lie.", "Bursts: 0 is as chance would have it, 1 is all at once. Times what chance gives: 1 is chance. Shuffled: the same hand-overs at each other's moments.", "Far off: more than .1, or 10 of 100, outside what the places under the law come to."])
