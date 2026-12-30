"""The law held against a record of who handed something to whom."""
import random
import re

import pytest

from underfloor.life import MEASURES, REAL, against, measure, passes, read, shuffled


def by_chance(n=6000, people=20, seed=1):
    r = random.Random(seed)
    t, out = 0, []
    while len(out) < n:
        t += r.expovariate(1 / 600)
        a, b = r.sample(range(people), 2)
        out.append((t, a, b))
    return out


def test_chance_has_no_beat():
    m = measure(by_chance())
    assert all(abs(m[k]) < .05 for k in ("gets", "sends", "pair", "memory"))
    assert all(.93 < m[k] < 1.07 for k in ("day", "week", "month"))
    assert .02 < m["same"] < .09 and m["both"] > .99


def test_a_busy_week_is_seen_the_next_day_and_not_three_weeks_later():
    r, log = random.Random(3), []
    for person in range(10):                # each has a busy week now and then, and little to do in between
        for week in range(40):
            for _ in range(r.choice((2, 2, 2, 30))):
                log.append((week * 7 * 1440 + r.randrange(7 * 1440), person, r.choice([p for p in range(10) if p != person])))
    m = measure(sorted(log))
    assert m["day"] > 1.5 and m["day"] > m["week"] + .3 and m["month"] < 1.2
    assert measure(sorted(log)[:200])["day"] is None, "too few days to say"


def test_shuffling_leaves_who_and_whom_and_takes_the_beat():
    log = passes(11, 60)
    a, b = measure(log), measure(shuffled(log))
    assert a["favourite"] == b["favourite"] and a["both"] == b["both"] and a["top"] == b["top"]
    assert a["gets"] > .1 > .05 > abs(b["gets"])


def test_a_burst_and_a_clock_are_told_apart():
    r = random.Random(2)
    clock = [(i, i % 5, (i + 1) % 5) for i in range(1000)]
    assert measure(clock)["gets"] < -.8
    bursts, t = [], 0
    for _ in range(200):
        a, b = r.sample(range(12), 2)
        for _ in range(r.randint(5, 40)):
            t += 1
            bursts.append((t, a, b))
    assert measure(bursts)["gets"] > .4


def test_what_never_ends_between_two_is_counted():
    talk = [("a", "b"), ("b", "a")] * 10                       # twenty times to and fro, and then a hundred short ones
    log = [(i, *e) for i, e in enumerate(talk + [(f"x{k // 2}", "y") for k in range(80)])]
    assert measure(log)["endless"] == .2 and measure(by_chance())["endless"] < .05


def test_a_record_is_read_and_a_poor_one_is_refused(tmp_path):
    f = tmp_path / "log.csv"
    f.write_text("when,from,to\n" + "\n".join(f"2026-01-{1 + i // 40:02} 10:{i % 60:02},p{i % 7},p{(i * 3 + 1) % 7}" for i in range(900)))
    log = read(f)
    assert log == sorted(log, key=lambda e: e[0]) and all(a != b for _, a, b in log)
    said = against(log, seeds=(11,))
    assert all(what in said for what in MEASURES.values())
    assert set(REAL) == {*MEASURES, "lasts"} and all(lo <= hi for lo, hi, _ in REAL.values())
    assert re.search(r"less than an hour ago .* 51% to 65% +53%", said), "two real places stand next to it"
    one = "".join(f"{i // 10},a{i // 10 % 9},b{i % 10}\n" for i in range(6000))
    f.write_text("when,from,to\n" + one)
    assert len(read(f)) == 600, "one mail to ten people is one mail"
    for bad, why in (("a,b,c\n1,2,3\n", "when,from,to"), ("when,from,to\nsoon,a,b\n", "Line 2"), ("when,from,to\n1,a,b\n", "Below 500")):
        f.write_text(bad)
        with pytest.raises(ValueError, match=why):
            read(f)


def test_circles_are_seen_and_chance_is_none():
    from underfloor.life import circles
    dice = random.Random(3)
    teams = [(i, a := dice.randrange(60), a // 6 * 6 + (a + dice.randrange(1, 6)) % 6 if dice.random() < .9 else (a + dice.randrange(1, 60)) % 60) for i in range(6000)]
    anybody = [(i, a := dice.randrange(60), (a + dice.randrange(1, 60)) % 60) for i in range(6000)]
    assert circles(teams)[1] > 3 and .8 < circles(anybody)[1] < 1.25
    assert circles(anybody, 10)[0] < circles(anybody)[0], "who says less meets fewer"


def test_who_keeps_the_same_few_is_told_from_who_changes_them():
    from underfloor.life import lasts
    dice = random.Random(3)
    keeps = [(i * 40, a := dice.randrange(60), (a + dice.randrange(1, 4)) % 60) for i in range(8000)]
    changes = [(i * 40, a := dice.randrange(60), (a + 1 + i // 1000 * 4 + dice.randrange(3)) % 60) for i in range(8000)]
    assert lasts(keeps) > .85 and lasts(changes) < .3
    assert lasts(keeps[:2000]) is None, "too short a record to say"
