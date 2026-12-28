"""The law without names. What is tested here is what comes out, because none of it was put in."""
import copy
import json
import math
import random
import re
import statistics as st
from functools import lru_cache
from pathlib import Path

from underfloor import beat
from underfloor.beat import DAY, Beat
from underfloor.seat import Refused, Seat, breaks, finish, report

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


def test_much_comes_back_and_much_breaks_unheard():
    for s in SEEDS:
        w = half_year(s)
        got = [root(w, e[2]) for e in calls(w)]
        assert len(set(got)) < len(got) * .7, "mostly the same troubles again"
        heard = {}
        for e in calls(w, 0):
            heard.setdefault(e[2], []).append(e[0])
        broke = [e for e in w.events if e[1] == "break" and e[0] >= 56 * DAY]
        unheard = sum(not any(0 <= e[0] - t < 14 * DAY for t in heard.get(e[2], ())) for e in broke)
        assert .2 < unheard / len(broke) < .8


def test_a_place_neither_dies_out_nor_runs_away_and_is_soon_what_it_will_be():
    early, late = [], []
    for s in SEEDS:
        weekly = [sum(e[1] == "break" and e[0] // DAY // 7 == k for e in half_year(s).events) for k in range(18)]
        early.append(st.mean(weekly[4:11]))
        late.append(st.mean(weekly[11:]))
        assert 20 < st.mean(weekly[4:]) < 150
    assert .6 < st.mean(late) / st.mean(early) < 1.6


def test_monday_is_heavier_though_nobody_said_so():
    per_day = [0] * 7
    for s in SEEDS:
        for e in calls(half_year(s)):
            per_day[e[0] // DAY % 7] += 1
    assert per_day[0] > 1.3 * st.mean(per_day[1:5]) and not per_day[5] + per_day[6]


def sees(w, c, pile):
    b = max(pile, key=lambda b: b.weight)
    full = {i.id: 0 for i in w.c}
    for x in w.b:
        full[x.at] += x.weight
    w.hand(b, c, max(w.c[1:], key=lambda x: math.cos(b.way - x.way) * x.speed / (1 + full[x.id])).id)
    return b


def test_seeing_what_somebody_needs_is_worth_a_great_deal():
    def harm(choose):
        n = 0
        for s in SEEDS:                     # the same past for both, and then one week
            w = copy.deepcopy(half_year(s))
            w.choose = choose
            n += sum(e[1] == "break" and e[0] >= 126 * DAY for e in w.run(7).events)
        return n
    assert harm(sees) < .7 * harm(lambda w, c, pile: None)


def test_it_does_not_know_what_any_of_it_is():
    law = Path(beat.__file__).read_text().split("def page(")[0].lower()
    assert not re.search(r"heating|boiler|rent|flat\b|funeral|tenant|parcel|leak|invoice|patient|customer", law)


def test_the_page_stands_on_its_own():
    html = beat.page(2, 30, 2)
    assert "/*DATA*/" not in html and not re.search(r"https?://", html)


# -- the seat ------------------------------------------------------------------------
def played(seed=3):
    s = Seat(seed, 40)
    s.act({"do": "visit", "to": 5})
    s.act({"do": "work", "id": s.desk()["on_your_desk"][0]["id"], "minutes": 60})
    s.act({"do": "hand", "id": s.desk()["on_your_desk"][0]["id"], "to": 5})
    while not s.desk()["over"]:
        s.act({"do": "wait"})
    return s


def test_the_same_actions_give_the_same_week():
    s = played()
    again = Seat(3, 40, s.actions)
    assert again.w.events == s.w.events and again.desk() == s.desk()
    assert "Broke this week" in report({"seed": 3, "people": 40, "actions": s.actions})
    assert breaks(finish(s), s.start) == breaks(finish(again), again.start)


def test_the_subject_is_told_nothing_a_desk_would_not_notice():
    s = Seat(3, 40)
    told = json.dumps([s.desk(), s.act({"do": "visit", "to": 5}), s.act({"do": "wait"})])
    for word in ("way", "pace", "cause", "home", "root", "break_", "score"):
        assert f'"{word}' not in told
    for n, b in s.mine().items():
        true = b.way % math.tau / math.tau * 12
        off = abs(s.where[n]["point"] - true)
        assert min(off, 12 - off) < 2.2


def test_a_visit_shows_only_what_is_there_now_and_it_can_be_taken():
    s = Seat(3, 40)
    for to in range(1, 40):
        r = s.act({"do": "visit", "to": to})
        there = {b.id for b in s.w.b if b.at == to}
        assert all(s.names[v["id"]] in there for v in r["result"]["carries"])
        if r["result"]["carries"]:
            v = r["result"]["carries"][0]["id"]
            assert s.act({"do": "take", "id": v})["result"].startswith("You have it")
            assert s.w.all[s.names[v]].at == 0 or s.names[v] not in {b.id for b in s.mine().values()}
            return
    raise AssertionError("nobody carried anything")


def test_after_friday_there_is_nothing_more_to_do():
    s = played()
    for bad in ({"do": "wait"}, {}, {"do": "hand", "id": "c1", "to": 5}):
        try:
            s.act(bad)
        except Refused:
            continue
        raise AssertionError(bad)


def test_the_desk_is_told_no_and_hears_what_it_did():
    s = Seat(3, 40)
    b = next(iter(s.mine().values()))
    n = next(n for n, x in s.mine().items() if x is b)
    full = s.w.c[5]
    full.holds = .01                        # nobody has room for anything with this one
    r = s.act({"do": "hand", "id": n, "to": 5})
    assert "says no" in r["result"] and b.at == 0 and s.w.now > s.start + 510
    assert [e[1:5] for e in s.w.events if e[1] == "refuse"][-1] == ("refuse", b.id, 0, 5)
    assert s.actions[-1]["do"] == "hand", "a no is part of the week, and is replayed"
    full.holds = 100
    weight = b.weight
    assert "has it now" in s.act({"do": "hand", "id": n, "to": 5})["result"]
    assert max(e[5] for e in s.w.events if e[1] == "pass" and e[2] == b.id) >= weight
    b.weight, b.at, full.holds, full.speed = 5, 5, .01, 0
    b.path = [b.home, 0, 5]
    s.given[b.id], s.given_to[b.id] = n, 5
    assert any("not pleased" in x for x in s.act({"do": "wait", "minutes": 60})["news"])


def test_sending_things_round_is_much_worse_than_looking_who_it_is_for():
    def round_and_round():
        k = [0]

        def pass_it_on(w, c, pile):
            k[0] = k[0] % 99 + 1
            b = max(pile, key=lambda b: b.weight)
            w.hand(b, c, k[0])
            return b
        return pass_it_on

    def harm(choose):
        n = 0
        for s in SEEDS:
            w = copy.deepcopy(half_year(s))
            w.choose = choose()
            n += sum(e[1] == "break" and e[0] >= 126 * DAY for e in w.run(7).events)
        return n
    assert harm(lambda: sees) < .7 * harm(round_and_round)
