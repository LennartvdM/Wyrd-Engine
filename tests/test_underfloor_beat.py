"""The law without names. What is tested here is what comes out, because none of it was put in."""
import random
import re
import statistics as st
from functools import lru_cache
from pathlib import Path

from underfloor import beat
from underfloor.beat import DAY, Beat

SEEDS = range(1, 7)


@lru_cache
def half_year(seed, off=()):
    return Beat(seed, 100, off=off).run(126)


def calls(w, since=56):
    return [e for e in w.events if e[1] == "pass" and e[4] == 0 and e[0] >= since * DAY]


def office(t):
    return (t // DAY // 7 * 5 + t // DAY % 7) * 510 + t % DAY - 510


def burstiness(times):
    gaps = [b - a for a, b in zip(times, times[1:])]
    m, s = st.mean(gaps), st.pstdev(gaps)
    return (s - m) / (s + m)


def root(w, i):
    while w.all[i].cause is not None:
        i = w.all[i].cause
    return i


def test_the_same_first_day_gives_the_same_half_year():
    assert Beat(4, 40).run(30).events == Beat(4, 40).run(30).events


def test_calls_come_in_bursts_and_random_moments_do_not():
    real, dull = [], []
    for s in SEEDS:
        t = [office(e[0]) for e in calls(half_year(s))]
        r = random.Random(s)
        real.append(burstiness(t))
        dull.append(burstiness(sorted(r.randrange(t[0] // 10, t[-1] // 10 + 1) * 10 for _ in t)))
    assert st.mean(real) > .2 > .05 > st.mean(dull)


def test_much_comes_back_and_much_is_never_heard():
    for s in SEEDS:
        w = half_year(s)
        got = [root(w, e[2]) for e in calls(w)]
        assert len(set(got)) < len(got) * .7, "mostly the same troubles again"
        heard = {e[2] for e in calls(w, 0)}
        broke = [e for e in w.events if e[1] == "break" and e[0] >= 56 * DAY]
        assert .1 < sum(e[2] not in heard for e in broke) / len(broke) < .9


def test_no_place_dies_out_and_none_runs_away():
    for s in SEEDS:
        w = half_year(s)
        weekly = [sum(e[1] == "break" and e[0] // DAY // 7 == k for e in w.events) for k in range(8, 18)]
        assert 0 < st.mean(weekly) < 60 and len(w.b) < 1500


def test_an_empty_desk_costs_more_than_one_that_remembers_who_helped():
    def remembers(w, c, pile):
        b = max(pile, key=lambda b: b.weight)
        looks, mem = int(b.way % 6.283 / 6.283 * 8), w.__dict__.setdefault("mem", {"sent": {}, "good": {}, "read": 0})
        for _, what, i, *_ in w.events[mem["read"]:]:
            if what in ("done", "break") and i in mem["sent"]:
                k = mem["sent"].pop(i)
                mem["good"][k] = mem["good"].get(k, 0) + (1 if what == "done" else -1)
        mem["read"] = len(w.events)
        to = max(range(1, len(w.c)), key=lambda j: (mem["good"].get((looks, j), 0), c.ties.get(j, 0)))
        w.hand(b, c, to)
        mem["sent"][b.id] = (looks, to)
        return b

    def harm(choose):
        return sum(e[1] == "break" and e[0] >= 28 * DAY for s in SEEDS for e in Beat(s, 100, choose=choose).run(91).events)
    assert harm(remembers) < .8 * harm(lambda w, c, pile: None)


def test_it_does_not_know_what_any_of_it_is():
    law = Path(beat.__file__).read_text().split("def page(")[0].lower()
    assert not re.search(r"heating|boiler|rent|flat\b|funeral|tenant|parcel|leak|invoice|patient|customer", law)


def test_the_page_stands_on_its_own():
    html = beat.page(2, 30, 2)
    assert "/*DATA*/" not in html and not re.search(r"https?://", html)
