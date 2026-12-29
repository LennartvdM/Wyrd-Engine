"""Which single decision made the difference? The law keeps nothing hidden and rolls no dice, so the week can be run again with one
thing done differently and all the rest as it was.

One change shakes everything, also when it means nothing, and the more so the earlier it comes. So around every moment the week is
also run with changes that mean nothing: a little idleness. Only when every other person who fits does better than every one of
those, and better than the week as it was, is it called a difference. After a change the subject would have gone on otherwise; here
they stick to their plan, which makes every change look worse than it is. So what is found counts, and what is not found says little."""
import copy
import statistics
from collections import Counter

from .beat import DAY
from .seat import Refused, Seat, breaks, finish, fit, place, when

THINGS, MOMENTS, OTHERS = 3, 4, 5       # how many things that did harm, moments for each, and other people to give it to


def _held(s):
    return {b.id: n for n, b in {**s.asleep(), **s.mine()}.items()}


def plan(saved, base):
    """The decisions with their time, about things instead of names: names are given in the order in which things come. And who
    was gone then, for nothing can be given to them."""
    s, out = Seat(saved["seed"], saved["people"], (), copy.deepcopy(base), saved.get("day", 0)), []
    for a in saved["actions"]:
        held = {n: i for i, n in _held(s).items()}
        out.append((s.w.now, a, held.get(a.get("id"), s.names.get(a.get("id"))), set(held.values()) - {None}, set(s.w.gone)))
        s.act(a, look=False)
    return out, s


def rerun(saved, base, steps, at, thing=None, to=None, idle=10):
    """The same week with something else in the place of step `at`: this thing to somebody else, or, without one, a little idleness first."""
    s = Seat(saved["seed"], saved["people"], (), copy.deepcopy(base), saved.get("day", 0))
    w = s.w

    def do(a):
        try:
            s.act(a, look=False)
        except Refused:
            if w.now < s.end:
                s.act({"do": "wait", "minutes": 10}, look=False)
    for k, (t, a, i, *_) in enumerate(steps):
        if w.now >= s.end:
            break
        if k == at:
            do({"do": "hand", "id": _held(s)[thing], "to": to} if thing is not None else {"do": "wait", "minutes": idle})
            if thing is not None and a["do"] == "hand" and i == thing:
                continue
        if k >= at:
            until = steps[k + 1][0] if k + 1 < len(steps) else s.end
            if a["do"] == "wait":                       # what was a wait makes up for lost time
                if w.now < until:
                    do({"do": "wait", "minutes": until - w.now if until // DAY == w.now // DAY else DAY})
                continue
            if i is not None and a["do"] not in ("take", "tell"):
                a = {**a, "id": _held(s)[i]} if i in _held(s) else {"do": "wait", "minutes": 10}
            if w.now >= s.end:
                break
        do(a)
    return len(breaks(finish(s), s.start))


def moments(saved, base):
    """When the desk had something in hand that did harm later. The last chance of each time it lay there."""
    steps, s = plan(saved, base)
    w = finish(s)
    harm = Counter(e[2] for e in breaks(w, s.start))
    out = []
    for i, _ in harm.most_common():
        had = [k for k, x in enumerate(steps) if i in x[3]]
        last = [k for k in had if k + 1 not in had or steps[k + 1][0] // DAY != steps[k][0] // DAY]
        if last and len({x[0] for x in out}) < THINGS:
            after = lambda k: sum(e[2] == i for e in breaks(w, s.start) if steps[k][0] <= e[0] < steps[k][0] + 4 * DAY)
            out += [(i, k) for k in sorted(last, key=lambda k: (-after(k), -k))[:MOMENTS] if after(k)]
    return steps, w, out


def _one(job):
    return rerun(*_shared, *job)


def _share(*x):
    global _shared
    _shared = x


def what_if(saved, workers=None):
    """The moments that made a difference, the greatest first. Each: when, which thing, to whom it went (None: it was left where it
    was), how much breaks with others who fit it, and how much with changes that mean nothing."""
    from multiprocessing import Pool
    base = place(saved)[0]
    steps, w, found = moments(saved, base)
    jobs, about = [], {}
    for i, k in found:
        t, a, j, _, gone = steps[k]
        gave = a["to"] if a["do"] == "hand" and j == i else None
        way = next((w.ways[x] for x, e in enumerate(w.events) if e[2] == i and e[0] >= t and e[1] in ("pass", "break")), w.b[i].first)
        best = [c for c in sorted(range(1, saved["people"]), key=lambda c: -fit(w, way, c)) if c != gave and c not in gone][:OTHERS]
        about[i, k] = {"t": t, "when": when(t), "thing": i, "way": way, "gave": gave, "fits": gave and fit(w, way, gave), "best": best}
        jobs += [((max(0, k - d), None, None, m), (i, k), "nothing") for d, m in ((0, 10), (0, 20), (0, 30), (2, 10), (2, 20))] + [((k, i, c), (i, k), "others") for c in best]
    out = {"broke": len(breaks(w, w_start(saved))), "looked_at": len(about), "moments": []}
    if jobs:
        with Pool(workers, _share, (saved, base, steps)) as p:
            for g, (_, m, what) in zip(p.map(_one, [j[0] for j in jobs], chunksize=1), jobs):
                about[m].setdefault(what, []).append(g)
    out["moments"] = sorted((m for m in about.values() if max(m["others"]) < min(m["nothing"] + [out["broke"]])), key=lambda m: statistics.mean(m["others"]))
    return out


def w_start(saved):
    """When the week began, on the clock of the law."""
    from .seat import WEEKS
    d, x = WEEKS * 7 + saved.get("day", 0), saved
    while x.get("after"):
        x = x["after"]
        d += 7
    return d * DAY
