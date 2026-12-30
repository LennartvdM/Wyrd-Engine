"""The law without names. What is tested here is what comes out, because none of it was put in."""
import cmath
import copy
import json
import math
import random
import re
import statistics as st
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pytest

from underfloor import beat
from underfloor.beat import DAY, LAW, Beat
from underfloor.owner import debrief, text
from underfloor.seat import Refused, Seat, breaks, finish

SEEDS = range(1, 7)


@lru_cache
def half_year(seed, off=()):
    return Beat(seed, 100, off=off).run(224)          # it has settled after half a year


def calls(w, since=56):
    return [e for e in w.events if e[1] == "pass" and e[4] == 0 and e[0] >= since * DAY]


def test_the_same_first_day_gives_the_same_half_year():
    assert Beat(4, 40).run(30).events == Beat(4, 40).run(30).events


def test_what_people_get_comes_in_bursts_and_at_random_moments_it_does_not():
    from underfloor.life import measure, shuffled
    real, dull = [], []
    for s in SEEDS:
        log = [(e[0], e[3], e[4]) for e in half_year(s).events if e[1] in ("pass", "done") and e[0] >= 126 * DAY and e[3] != e[4]]
        real.append(measure(log)["gets"])
        dull.append(measure(shuffled(log))["gets"])
    assert st.mean(real) > .15 > .05 > abs(st.mean(dull))


def test_much_comes_back_and_much_breaks_unheard():
    new = every = unheard = broken = 0
    for s in SEEDS:
        w = half_year(s)
        got = [e[2] for e in calls(w)]
        new, every = new + len(set(got)), every + len(got)
        heard = {}
        for e in calls(w, 0):
            heard.setdefault(e[2], []).append(e[0])
        broke = [e for e in w.events if e[1] == "break" and e[0] >= 154 * DAY]
        broken += len(broke)
        unheard += sum(not any(0 <= e[0] - t < 14 * DAY for t in heard.get(e[2], ())) for e in broke)
    assert .2 < unheard / broken < .97
    assert new < every * .75, "a good part of it was here before"


def test_a_place_neither_dies_out_nor_runs_away_and_is_soon_what_it_will_be():
    for s in SEEDS:
        w = half_year(s)
        weekly = [st.mean(w.weighs[k * 7 * DAY // beat.STEP:(k + 1) * 7 * DAY // beat.STEP]) for k in range(32)]
        assert .8 < st.mean(weekly[26:]) / st.mean(weekly[20:26]) < 1.25
        broke = sum(e[1] == "break" and e[0] >= 182 * DAY for e in w.events) / 6
        assert .5 < broke < 60


def test_they_stand_waiting_on_monday_though_nobody_said_so():
    """At a desk that has room for them. One that keeps everything is full on Monday, and then nobody comes."""
    came = [0] * 7

    def pass_it_on(w, c, pile):
        for b in sorted(pile, key=lambda b: -b.weight):
            if b.weight > beat.NOTICE:
                for j in dice.sample(range(1, 40), 39):
                    if not w.closed(j) and w.hand(b, c, j):
                        return b
    for s in range(1, 7):
        dice, w = random.Random(s), Beat(s, 40).run(126)
        w.choose = pass_it_on
        for e in calls(w.run(56), 126):
            came[e[0] // DAY % 7] += 1
    assert came[0] > 1.25 * st.mean(came[1:5]) and not came[5] + came[6]


def test_it_matters_that_somebody_is_there():
    """Whoever only sends things round leaves the place lighter than an empty desk. Doing it well is for the exam."""
    from underfloor.seat import heavy

    def week(s, choose):                    # the same past for both, and then one week
        w = copy.deepcopy(half_year(s))
        w.choose = choose
        return heavy(w.run(7), 224 * DAY)

    def pass_it_on(w, c, pile):
        k[0] = k[0] % 99 + 1
        b = max(pile, key=lambda b: b.weight)
        w.hand(b, c, k[0])
        return b
    k = [0]
    assert st.mean(week(s, pass_it_on) for s in SEEDS) < .95 * st.mean(week(s, lambda w, c, pile: None) for s in SEEDS)


def test_it_does_not_know_what_any_of_it_is():
    law = Path(beat.__file__).read_text().split("def page(")[0].lower()
    assert not re.search(r"heating|boiler|rent|flat\b|funeral|tenant|parcel|leak|invoice|patient|customer", law)


def test_the_page_stands_on_its_own():
    html = beat.page(2, 30, 2)
    assert "/*DATA*/" not in html and not re.search(r"https?://", html)


# -- the seat ------------------------------------------------------------------------
def test_nobody_is_at_the_desk_in_the_weekend():
    s = Seat(3, 40)
    seen = set()
    while not s.desk()["over"]:
        seen.add(s.desk()["now"][:3])
        s.act({"do": "visit", "to": 5})
    assert seen == {"Wed", "Thu", "Fri", "Mon", "Tue"}


def takes(s, but=()):
    """Somebody who would take something at this moment."""
    return next(j for j in range(1, s.people) if j not in but and s.w.awake(s.w.c[j]) and not s.w.closed(j) and s.w.engaged.get(j) != s.w.now)


def played(seed=3):
    s = Seat(seed, 40)
    s.act({"do": "visit", "to": 5})
    s.act({"do": "work", "id": s.desk()["on_your_desk"][0]["id"], "minutes": 60})
    s.act({"do": "hand", "id": s.desk()["on_your_desk"][0]["id"], "to": takes(s)})
    while not s.desk()["over"]:
        s.act({"do": "wait"})
    return s


def test_the_same_actions_give_the_same_week():
    s = played()
    again = Seat(3, 40, s.actions)
    assert again.w.events == s.w.events and again.desk() == s.desk()
    assert "How full everybody was" in text(debrief({"law": LAW, "seed": 3, "people": 40, "day": 2, "actions": s.actions}))
    assert breaks(finish(s), s.start) == breaks(finish(again), again.start)


def test_the_subject_is_told_nothing_a_desk_would_not_notice():
    s = Seat(3, 40)
    told = json.dumps([s.desk(), s.act({"do": "visit", "to": 5}), s.act({"do": "wait"})])
    for word in ("way", "pace", "home", "break_", "score"):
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
            assert s.w.b[s.names[v]].at == 0 or s.names[v] not in {b.id for b in s.mine().values()}
            return
    raise AssertionError("nobody carried anything")


def test_after_the_last_day_there_is_nothing_more_to_do_and_the_subject_is_told():
    s = played()
    d = s.desk()
    assert d["now"] == "Tue 17:00" and d["verdict"]["broke_in_the_whole_place"] == len(breaks(finish(copy.deepcopy(s)), s.start))
    assert "verdict" not in Seat(3, 40).desk()
    t = Seat(3, 40, day=0)
    assert t.desk()["now"] == "Mon 08:30" and t.end - t.start == 4 * DAY + 1020
    for bad in ({"do": "wait"}, {}, {"do": "hand", "id": "c1", "to": 5}):
        try:
            s.act(bad)
        except Refused:
            continue
        raise AssertionError(bad)


def test_a_saved_week_does_not_hang_on_what_counts_as_news():
    s = Seat(5, 40)
    while s.w.now < s.end:
        s.act({"do": "wait"}, look=False)
    assert len(s.actions) > 9 and all(a["minutes"] >= 10 for a in s.actions)
    t = Seat(5, 40)
    for a in s.actions:
        t.news.append("something else that is told nowadays")
        t.act(a, look=False)
    assert t.w.events == s.w.events and t.w.now == s.w.now


def test_done_is_only_said_of_what_stayed_away_and_last_evening_only_of_what_was_there():
    away = shown = 0
    for seed in (2, 7, 9):
        s, r, out = Seat(seed, 40), random.Random(3), {}
        while s.w.now < s.end:
            m, was = s.mine(), len(s.news)
            try:
                act = {"do": "hand", "id": r.choice(list(m)), "to": r.randrange(1, 40)} if m else {"do": "wait", "minutes": 30}
                i = s.of.get(act.get("id"))
                s.act(act, look=False)
                if i is not None:
                    out[act["id"]] = i, s.w.now
            except Refused:
                s.act({"do": "wait", "minutes": 10}, look=False)
            for x in s.news[was:]:
                who, to = re.search(r"Number (\d+) lets you know", x), re.search(r"You had given it to number (\d+)", x)
                assert not to or who[1] != to[1]
                if one := re.search(r"lets you know: (c\d+) is done", x):
                    i, since = out[one[1]]
                    away += 1
                    assert not any(e[2] == i and e[1] == "pass" and e[4] == 0 and e[0] >= since for e in s.w.events[-20000:]), x
            for b in s.desk()["on_your_desk"] if s.w.now < s.end else ():
                if "weighed_last_evening" in b:
                    shown += 1
                    assert b["came"] == "before you" or s.where[b["id"]]["from"] == "yourself" or not any(e[2] == s.of[b["id"]] and e[1] == "pass" and e[4] == 0 and e[0] // DAY == s.w.now // DAY for e in s.w.events[-3000:])
    assert away > 3 and shown > 20


def test_a_break_always_lets_something_out():
    """Somebody full of crumbs, each too light to be noticed, once had the same one break every ten minutes for days."""
    w = Beat(5, 40)
    for weight in (3, .15, .1, .04):
        b = w.b[0]
        b.weight = weight
        w.snap(b)
        assert 0 < b.weight <= min(beat.NOTICE, weight / 2) and b.at == b.home


def test_the_desk_hears_it_when_something_it_gave_away_breaks():
    s = Seat(3, 40)
    n, b = next(iter(s.mine().items()))
    to = takes(s)
    s.w.c[to].holds, s.w.c[to].speed = .01, 0       # nothing stays whole with this one
    assert "has it now" in s.act({"do": "hand", "id": n, "to": to})["result"]
    assert any("not pleased" in x or "With what you gave" in x and "it was too much" in x for x in s.news + s.act({"do": "wait", "minutes": 120})["news"])


def test_it_is_the_same_place_a_year_later():
    """Now and then a place is in a crisis for months, so what is compared is the middle one of seven."""
    change = []
    for s in range(7):
        weekly = [0] * 78
        for e in Beat(s, 40).run(546).events:
            weekly[e[0] // DAY // 7] += e[1] == "break"
        change.append((1 + st.mean(weekly[-20:])) / (1 + st.mean(weekly[26:46])))
    assert .5 < st.median(change) < 1.7


# -- the clothes ---------------------------------------------------------------------
def test_the_clothes_never_touch_the_week():
    from underfloor.clothes import Clothes, names
    assert len(names()) >= 2
    told = []
    for name in names():
        s, naked, c = Seat(3, 40), Seat(3, 40), Clothes(name)
        first = next(iter(s.mine()))
        for a in ({"do": "work", "id": first, "minutes": 60}, {"do": "visit", "to": 5}, {"do": "wait"}):
            r = s.act(a)
            before = json.dumps(r)
            told.append(json.dumps(c.wear(r, s)))
            assert json.dumps(r) == before, "the answer itself is left alone"
            assert naked.act(a) == r
        assert s.w.events == naked.w.events
        for word in ("point", "loud"):
            assert f'"{word}' not in told[-1], "in words, or not at all"
        assert "point" in json.dumps(c.wear(s.desk(), s, True)), "the page draws with it"
    assert told[0] != told[3]


def test_what_somebody_says_and_who_can_do_it_are_on_the_same_dial():
    from underfloor.clothes import Clothes, names
    for name in names():
        c, s = Clothes(name), Seat(3, 40)
        naked, d = s.desk(), c.wear(s.desk(), s)
        for a, b in zip(naked["on_your_desk"], d["on_your_desk"]):
            assert b["about"] in c.things[int(a["point"])] and a["weight"] == b["weight"] and b.get("from") == a["from"]
        r = s.act({"do": "visit", "to": 7})["result"]
        assert c.wear(r, s)["good_with"] == c.kinds[int(r["good_at_point"])]
        assert "point: 0" not in c.help(__import__("underfloor.seat").seat.HELP) and "good at" in c.help(__import__("underfloor.seat").seat.HELP)


def test_clothes_of_your_own_need_twelve_lines(tmp_path):
    from underfloor.clothes import Clothes
    f = tmp_path / "mine.txt"
    f.write_text("A bakery\n" + "\n".join(f"thing {n} | the {n}th loaf" for n in range(12)))
    assert Clothes(f).title == "A bakery"
    f.write_text("A bakery\nbread | the loaf")
    try:
        Clothes(f)
    except ValueError as e:
        assert "twelve lines" in str(e)
    else:
        raise AssertionError


def test_what_was_said_stays_said():
    from underfloor.clothes import Clothes
    s, c = Seat(3, 40), Clothes("school")
    n = next(iter(s.mine()))
    s.news.append(f"Wed 08:30  Number 5 comes with something: {n}.")
    first = c.wear(s.desk(), s)["news"][-1]
    s.where[n]["point"] = (s.where[n]["point"] + 1) % 12
    assert c.wear(s.desk(), s)["news"][-1] == first and "Esther (5)" in first
    assert c.wear(s.desk(), s)["on_your_desk"][0]["about"] not in first


# -- what people tell ----------------------------------------------------------------
def test_everything_they_tell_happened():
    s, told = Seat(35, 40), 0
    while not s.desk()["over"] and told < 25:
        new = len(s.names)
        s.act({"do": "wait"})
        for n in list(s.names)[new:]:
            d = s.where[n]
            b, who, tells = s.w.b[s.of[n]], d["from"], d.get("tells", "")
            told += bool(tells)
            if m := re.search(r"I have it from number (\d+)", tells):
                assert any(e[1:5] == ("pass", b.id, int(m[1]), who) for e in s.w.events)
            if m := re.search(r"it was number (\d+) who got it done", tells):
                assert [e for e in s.w.events if e[1] in ("done", "break") and e[2] == b.id and e[0] < s.w.now][-1][3] == int(m[1])
            if m := re.search(r"Last time it broke, .*?Number (\d+) had it then", tells):
                assert [e for e in s.w.events if e[1] in ("done", "break") and e[2] == b.id and e[0] < s.w.now][-1][4] == int(m[1])
    assert told > 5


def test_when_what_you_gave_makes_something_else_break_you_are_told():
    said = 0
    for seed in (1, 5, 6):
        s, r = Seat(seed, 40), random.Random(1)
        while s.w.now < s.end:
            m = s.mine()
            try:
                s.act({"do": "hand", "id": max(m, key=lambda n: m[n].weight), "to": r.randrange(1, 40)} if m else {"do": "wait"}, look=False)
            except Refused:
                s.act({"do": "wait", "minutes": 10}, look=False)
        for x in s.news:
            if one := re.search(r"With what you gave number (\d+) it was too much: something else broke there", x):
                said += 1
                z = int(one[1])
                assert any(e[1] == "break" and e[4] == z and e[0] >= s.start and any(f[1:5] == ("pass", f[2], 0, z) and 0 <= e[0] - f[0] <= 10 and f[2] != e[2] for f in s.w.events[-9000:]) for e in s.w.events[-9000:])
    assert said > 3


def test_what_they_say_became_of_what_you_gave_them_is_what_became_of_it():
    heard = Counter()
    for seed in range(2, 12):
        s = Seat(seed, 40)
        for n in range(70):
            if s.w.now >= s.end:
                break
            mine = sorted(s.desk()["on_your_desk"], key=lambda x: -x["weight"])
            who = n // 2 % 8 + 1
            try:
                r = s.act({"do": "hand", "id": mine[0]["id"], "to": who} if mine and n % 2 == 0 else {"do": "visit", "to": who})
            except Refused:
                continue
            said = r["result"].get("about_what_you_gave", "") if isinstance(r["result"], dict) else ""
            for c in re.findall(r"I still have (c\d+)", said):
                heard["still"] += 1
                assert s.w.b[s.of[c]].at == who
                assert (f"I still have {c}, but it weighs next to nothing now." in said) == (s.w.b[s.of[c]].weight <= beat.NOTICE), "a visit does not show it then"
            for c, z in re.findall(r"left of (c\d+) was not for me. I gave it to number (\d+)", said):
                heard["on"] += 1
                assert any(e[1:5] == ("pass", s.of[c], who, int(z)) and e[0] >= s.start for e in s.w.events)
            for c in re.findall(r"(c\d+) is done", said):
                heard["done"] += 1
                assert any(e[1:4] == ("done", s.of[c], who) and e[0] >= s.start for e in s.w.events)
            if isinstance(r["result"], dict) and r["result"]["greets_you"] == "coolly":
                assert not said
        if heard["still"] and heard["on"] and heard["done"]:
            return
    assert False, heard


def test_who_does_not_trust_the_desk_says_nothing_and_who_does_says_more():
    s = Seat(2, 40)
    n, b = next((n, b) for n, b in s.mine().items() if s.where[n]["from"] != "yourself")
    who, said = s.where[n]["from"], []
    for tie in (.05, .3, 1.5):
        s.w.c[who].ties[0] = tie
        said.append(s._tells(b, who))
    assert said[0] == "" and said[1] and said[2].startswith(said[1])


def test_at_the_end_the_worst_of_it_is_told_from_hand_to_hand():
    from underfloor.clothes import Clothes
    from underfloor.seat import tale
    s = played(2)
    w = finish(copy.deepcopy(s))
    first, story = tale(w, s.start)
    assert first is not None and "It broke with" in " ".join(story)
    d = s.desk()["verdict"]["what_did_most_harm"]
    assert d == story
    dressed = " ".join(Clothes("school").wear(s.desk(), s)["verdict"]["what_did_most_harm"])
    assert "X1" not in dressed and "umber" not in dressed
    assert tale(Beat(1, 10), 0) == (None, [])


def test_a_thing_that_turned_is_still_known_as_what_it_was():
    s = Seat(74, 40)
    a = max(s.desk()["on_your_desk"], key=lambda x: x["weight"] if x["from"] != "yourself" else 0)
    s.act({"do": "hand", "id": a["id"], "to": (to := takes(s))})
    seen = [x for x in s.act({"do": "visit", "to": to})["result"]["carries"] if s.of[x["id"]] == s.of[a["id"]]]
    assert all(x["you_knew_it_as"] == a["id"] for x in seen)
    for n in range(60):
        mine = s.desk()["on_your_desk"]
        try:
            s.act({"do": "hand", "id": mine[0]["id"], "to": n // 2 % 8 + 1} if mine and n % 2 == 0 else {"do": "visit", "to": n // 2 % 8 + 1})
        except Refused:
            pass
    knew = {n: x["you_knew_it_as"] for n, x in s.where.items() if "you_knew_it_as" in x}
    assert knew and all(s.of[n] == s.of[o] and n != o for n, o in knew.items())


def test_nothing_leaves_the_desk_without_a_word():
    s, gone = Seat(74, 40), 0
    while not s.desk()["over"]:
        before, seen = s.mine(), len(s.news)
        s.act({"do": "wait", "minutes": 60})
        for n, b in before.items():
            if n not in s.mine() and b.id not in {x.id for x in s.mine().values()}:
                gone += 1
                assert any(re.search(rf"\b{n}\b", x) for x in s.news[seen:]), n
    assert gone


def test_what_was_taken_over_is_no_longer_seen_there():
    s = Seat(74, 40)
    for n in range(1, 40):
        if r := s.act({"do": "visit", "to": n})["result"]["carries"]:
            s.act({"do": "take", "id": r[0]["id"]})
            assert r[0]["id"] not in [x["id"] for x in s.known[n]["carries"]]
            return
    raise AssertionError


# -- knowing exactly, and handing over -------------------------------------------------
def test_who_trusts_the_desk_tells_exactly_and_what_it_had_in_hand_it_knows():
    s, off = Seat(74, 40), {0: [], 1: [], 2: []}
    s.w.c[1].ties[0] = .1
    hour = lambda way: way % math.tau / math.tau * 12
    far = lambda a, b: min((a - b) % 12, (b - a) % 12)
    for b in s.w.b:
        for n in range(1, 40):
            off[s._trust(n)].append(far(s._point(b.way, b.id, n), hour(b.way)))
    assert max(off[2]) <= .26 and max(off[1]) <= 1.02 < max(off[0]) <= 1.79
    a = max(s.desk()["on_your_desk"], key=lambda x: x["weight"])
    s.act({"do": "work", "id": a["id"], "minutes": 10})
    now = next(x for x in s.desk()["on_your_desk"] if x["id"] == a["id"])
    assert far(now["point"], hour(s.w.b[s.of[a["id"]]].way)) <= .26


def test_the_next_one_finds_the_place_as_it_was_left_and_the_note():
    from underfloor.seat import place
    s = Seat(3, 40)
    s.act({"do": "note", "text": "first thoughts"})
    while s.w.now < s.end:
        s.act({"do": "wait"}, look=False)
    s.act({"do": "note", "text": "Ask number 7 about c3. <b>"})
    saved = {"law": LAW, "seed": 3, "people": 40, "day": 2, "actions": s.actions}
    base, note = place({"law": LAW, "seed": 3, "people": 40, "day": 2, "after": saved})
    assert note == "Ask number 7 about c3. <b>" and base.now == s.start + 7 * DAY
    assert base.events[:len(s.w.events)] == s.w.events, "the same place, a week on"
    n = Seat(3, 40, (), base, 2, note)
    assert n.desk()["note_of_the_one_before_you"] == note and n.desk()["now"] == "Wed 08:30" and not n.desk()["visited"]
    from underfloor.clothes import Clothes
    assert Clothes("school").wear(n.desk(), n)["note_of_the_one_before_you"] == note, "their own words"
    while n.w.now < n.end:
        n.act({"do": "wait"}, look=False)
    assert "How full everybody was" in text(debrief({"law": LAW, "seed": 3, "people": 40, "day": 2, "after": saved, "actions": n.actions}))


def test_a_note_takes_no_time_and_changes_nothing():
    a, b = Seat(3, 40), Seat(3, 40)
    a.act({"do": "note", "text": "x"})
    assert a.w.now == b.w.now and a.act({"do": "wait"})["news"] == b.act({"do": "wait"})["news"]
    for text in ("", 3, None, "x" * 8001):
        try:
            a.act({"do": "note", "text": text})
        except Refused:
            continue
        raise AssertionError(text)


def test_somebody_can_look_after_a_quiet_thing_of_the_desk():
    s, k = Seat(5, 40), 0
    while not (quiet := s.desk()["asleep"]) or s.w.now % DAY > 900:     # what somebody has done for the desk goes quiet
        mine, k = [b for b in s.desk()["on_your_desk"] if b["from"] == "yourself"], k + 1
        try:
            s.act({"do": "hand", "id": mine[0]["id"], "to": k % 39 + 1} if mine else {"do": "wait"}, look=False)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    assert quiet and all(b["weight"] <= 2 and s.w.b[s.of[b["id"]]].home == 0 for b in quiet)
    n = quiet[0]["id"]
    try:
        s.act({"do": "work", "id": n, "minutes": 10})
        raise AssertionError
    except Refused:
        pass
    s.w.c[to := takes(s)].ties[0] = 1.5
    s.act({"do": "hand", "id": n, "to": to})
    assert s.w.b[s.of[n]].at == to and n not in [b["id"] for b in s.desk()["asleep"]]
    assert f"I still have {n}" in s.act({"do": "visit", "to": to})["result"]["about_what_you_gave"]
    for _ in range(120 * DAY // beat.STEP):
        if s.w.b[s.of[n]].at == 0:
            break
        s.w.step()
    assert s.w.b[s.of[n]].at == 0, "in the end it is back where it lives"


def test_nobody_is_given_anything_in_their_sleep():
    """What is finished, or broke, is back with whose it is at once, also at night."""
    w = Beat(3, 40).run(60)
    for t, what, i, a, z, _ in w.events:
        w.now = t
        assert what != "pass" or w.awake(w.c[z])
        assert what != "done" or z == w.b[i].home


def test_the_first_day_is_uneven_and_nobody_has_more_than_they_can_hold():
    """In real mail the busiest tenth get a third to a half of it. With as many things for everybody it came to a quarter, and nobody
    was much busier than the others. But whose things weigh too much when they are only just worth a look would break every ten minutes for ever."""
    from underfloor.life import passes
    for s in range(1, 60):
        w = Beat(s, 40)
        own = [sum(b.home == c.id for b in w.b) for c in w.c]
        assert all(n * beat.NOTICE < c.holds for n, c in zip(own, w.c)), s
        assert max(own) > 2 * 4 and min(own) < 3 and 120 < sum(own) < 200
    def apart(s):
        busy = Counter(z for _, _, z in passes(s, 100))
        return st.pstdev([math.log(busy[c] + 1) for c in range(100)])
    assert 1.2 < st.mean(apart(s) for s in (11, 12, 13)) < 2, "mail: 1.3 to 1.9, and .8 when everybody has the same"


def test_a_week_sat_under_another_law_is_refused_and_not_run_by_this_one():
    from underfloor.seat import place
    assert place({"law": LAW, "seed": 3, "people": 40, "day": 2})[0].events == Beat(3, 40).run(184).events
    for saved in ({"seed": 3, "people": 40, "day": 2}, {"law": LAW - 1, "seed": 3, "people": 40, "day": 2}):
        with pytest.raises(ValueError, match="this is law"):
            place(saved)


def test_nothing_in_the_law_can_be_missed():
    """Without some of it, it is chaos. Without the rest things go round twice as much, or hardly at all."""
    def month(off):
        runs = [[e for e in Beat(s, 60, off=off).run(119).events if e[0] >= 63 * DAY] for s in range(1, 13)]
        return [st.median(sum(e[1] == what for e in r) for r in runs) for what in ("break", "pass")]
    broke, went = month(())
    assert all(month((x,))[0] > 2 * broke for x in ("home", "learn"))
    assert month(("room",))[0] > 1.1 * broke       # the weakest of them since law 12. Against the mail it still counts (NOTES, 0.61.0)
    assert month(("begin",))[1] > 1.4 * went
    assert month(("heard",))[1] > 1.4 * went and month(("moved",))[1] < .7 * went


def test_a_night_is_not_blamed_on_the_work_and_what_sleeps_is_said_to_sleep():
    """Two agents took "This morning: it gets heavier" for being of no use, and one was told that a thing on their list was not on their desk."""
    s = Seat(3, 40)
    n, b = max(s.mine().items(), key=lambda x: x[1].weight)
    b.home, b.pace, b.way = 0, 1, s.w.c[0].way
    s._pass_time(beat.DAY // 3)
    b.weight, b.at = .4, 0
    said = s.act({"do": "work", "id": n, "minutes": 60 if s.w.now % DAY > 960 else 480})["result"]
    assert "This morning" in said and "it gets heavier" not in said.lower()
    asleep = next(iter(s.asleep()), None)
    if asleep:
        with pytest.raises(Refused, match="asleep"):
            s.act({"do": "work", "id": asleep})


def test_nobody_begins_for_a_trifle_and_who_begins_goes_on():
    """The rule of law 12. Somebody who had not begun does nothing until enough presses, and after that they go on with less than that."""
    w, went_on = Beat(5, 40).run(63), 0
    for _ in range(7 * 144):
        on, n = set(w.on), len(w.events)
        presses = {c.id: sum(b.weight for b in w.b if b.at == c.id and b.weight > beat.NOTICE) for c in w.c}
        w.step()
        for e in w.events[n:]:
            if e[1] in ("pass", "done") and e[3]:
                enough = presses[e[3]] >= beat.START * w.c[e[3]].holds - 1e-9
                assert e[3] in on or enough
                went_on += not enough
    assert went_on > 20


def test_without_healing_people_trust_more_and_more_of_the_others_for_ever():
    def arrows(seed, off=()):
        w, out = Beat(seed, 60, off=off), []
        for _ in range(2):
            w.run(273)
            out.append(sum(abs(t) for c in w.c for t in c.ties.values()) - sum(map(abs, w.c[0].ties.values())))
        return out[1] / out[0]
    assert st.mean(arrows(s) for s in (1, 2, 3)) + .15 < st.mean(arrows(s, ("heal",)) for s in (1, 2, 3))


def test_who_has_done_their_own_is_gone_until_something_weighs_on_them_again():
    from underfloor.life import measure
    w = Beat(3, 60).run(63)
    for _ in range(14 * DAY // beat.STEP):
        was, n = {j for j in w.gone if j}, len(w.events)              # at a desk there is always somebody
        busy = {b.at for b in w.b if b.weight > beat.NOTICE}
        w.step()
        assert not any(e[1] == "pass" and e[4] in was - busy and e[4] in w.gone for e in w.events[n:])
    def same(s, off=()):
        w = Beat(s, 60, off=off).run(182)
        return measure([(e[0], e[3], e[4]) for e in w.events if e[1] in ("pass", "done") and e[0] >= 63 * DAY and e[3] != e[4]])["same"]
    assert st.mean(same(s) for s in range(1, 7)) < st.mean(same(s, ("gone",)) for s in range(1, 7)) - .04, "without it everything goes to the same one"


def test_what_is_no_use_to_somebody_goes_straight_back_and_not_to_them_again():
    """In mail six in ten answers within an hour of getting something go to whoever it came from. It is what the law lacked longest."""
    w, straight, own = Beat(5, 40).run(182), 0, 0
    for _ in range(14 * 144):
        was, n = {b.id: (b.at, list(b.path), set(b.no), b.way) for b in w.b}, len(w.events)
        w.step()
        for t, what, i, a, z, _ in w.events[n:]:
            b, (at, path, no, way) = w.b[i], was[i]
            if what == "pass" and at == a:              # it can only go through one pair of hands in a step
                assert z not in no, "who gave it back is not asked again"
                if b.no - no == {a}:
                    straight += 1
                    assert z == path[-2] and b.home != a and math.cos(way - w.c[a].way) <= 0
                own += b.home == a and a in b.no
    assert straight > 50 and not own


def test_what_you_give_to_who_is_no_use_for_it_comes_back_and_you_are_told():
    s = Seat(3, 40)
    i, b = max(s.mine().items(), key=lambda x: x[1].weight)
    s.w.c[7].way, s.w.c[7].hours, s.w.c[7].days = b.way + math.pi, (0, DAY), 7
    s.w.gone.discard(7)
    s.w.on.add(7)                                   # they are at it already
    for x in s.w.b:
        if x.at == 7:
            x.weight = .01
    b.home = 9
    s.act({"do": "hand", "id": i, "to": 7})
    s._until(s.w.now + 30)
    assert b.at == 0 and 7 in b.no
    assert any("Number 7 gives" in x and "straight back" in x for x in s.news)
    assert s.where[max((n for n, k in s.names.items() if k == b.id), key=lambda n: int(n[1:]))]["you_knew_it_as"] == i


def test_where_people_ask_around_hardly_anything_breaks_and_the_law_itself_does_not_change():
    from underfloor.ask import text, trial
    assert Beat(4, 40).run(20).events == Beat(4, 40, ask=0).run(20).events and not Beat(4, 40).ask
    rows = trial(40, (1, 2, 3, 4), (0, 1))
    law, asked = (st.mean(r["breaks"] for r in rows if r["share"] == x) for x in (0, 1))
    assert law > 3 and asked < law / 4
    assert "nobody (the law)" in text(rows, 40) and "everybody" in text(rows, 40)


def test_a_little_straying_helps_and_the_law_itself_does_not_change():
    from underfloor.ask import text, trial
    assert Beat(4, 40).run(20).events == Beat(4, 40, stray=0).run(20).events
    assert Beat(4, 40, stray=.1).run(20).events == Beat(4, 40, stray=.1).run(20).events != Beat(4, 40).run(20).events
    rows = trial(40, (1, 2, 3, 4), (0, .03), what="stray")
    law, strays = (st.mean(r["breaks"] for r in rows if r["share"] == x) for x in (0, .03))
    assert law > 3 and strays < .8 * law
    assert "never (the law)" in text(rows, 40, "stray") and "3 of 100" in text(rows, 40, "stray")


def test_who_says_they_know_nobody_does_know_nobody():
    """And when the one they would go to is only gone or full, that is what they say. Found by an agent."""
    said = Counter()
    for seed in range(1, 9):
        s = Seat(seed, 40)
        for b in sorted(s.w.b, key=lambda b: -b.weight):
            c = s.w.c[b.at]
            if not b.at or b.weight < .1 or math.cos(b.way - c.way) > 0 or not s._trust(b.at):
                continue
            free = [j for j in range(1, 40) if j != b.at and j not in b.no and abs(c.ties.get(j, 0)) > .5 and math.cos(cmath.phase(c.ties[j]) - b.way) > .5]
            words = s._tells(b, b.at)
            said["nobody"] += "know nobody" in words
            said["gone"] += "gone, or full" in words
            assert not ("know nobody" in words and free), (seed, b.id, words, free)
    assert said["nobody"] > 5 and said["gone"] > 1, said


def test_the_desk_can_tell_somebody_whom_to_go_to():
    """They think of that one from then on, for that kind of thing, and the desk carries nothing."""
    went = tried = 0
    for seed in range(1, 7):
        s = Seat(seed, 40)
        w = s.w
        stuck = [b for b in w.b if b.at and b.weight > .4 and w.awake(w.c[b.at]) and math.cos(b.way - w.c[b.at].way) < 0 and not s._knows(b.at, b)]
        for b in stuck[:2]:
            a = b.at
            if s.w.now >= s.end or not s.act({"do": "visit", "to": a}):
                continue
            v = next((v for v in s.known[a]["carries"] if s.of[v["id"]] == b.id), None)
            who = max((c for c in range(1, 40) if c != a and c not in b.no and not w.closed(c)), key=lambda c: math.cos(b.way - w.c[c].way))
            if not v or b.at != a or not w.awake(w.c[a]):
                continue
            before = w._likes(w.c[a], who, b)
            try:
                said = s.act({"do": "tell", "to": a, "id": v["id"], "who": who})
            except Refused:
                continue
            tried += 1
            assert said["result"] == f"Number {a} will think of number {who} for this." and s.told[-1]["aim"] > .8
            s.act({"do": "wait", "minutes": 600})
            went += any(e[1] == "pass" and e[2] == b.id and e[3:5] == (a, who) and e[0] >= s.told[-1]["t"] for e in w.events)
        for bad in ({"to": 3, "id": "v99", "who": 4}, {"to": 3, "id": "v99", "who": 3}, {"to": 0, "id": "v99", "who": 3}):
            with pytest.raises(Refused):
                s.act({"do": "tell", **bad})
        again = Seat(seed, 40, s.actions)
        assert again.w.events == w.events
    assert tried >= 4 and went >= tried / 2, (tried, went)


def test_nobody_goes_away_from_something_that_still_weighs():
    """An agent at the exam noticed it: people were gone and still had things. They went when one of theirs was done, whatever else they had."""
    w, seen = Beat(5, 40).run(182), 0
    for _ in range(7 * 144):
        before, had = set(w.gone), {}
        for b in w.b:
            if b.weight > beat.NOTICE:
                had.setdefault(b.at, set()).add(b.id)
        w.step()
        for j in w.gone - before:
            seen += 1
            assert len(had[j]) == 1, f"{j} went and still had {had[j]}"
    assert seen > 25


def test_nobody_can_give_anything_to_who_is_gone_and_a_visit_says_so():
    s = Seat(3, 40)
    s.act({"do": "wait"})
    gone = next(j for j in sorted(s.w.gone) if j and s.w.awake(s.w.c[j]))
    before = s.w.now
    with pytest.raises(Refused, match="gone"):
        s.act({"do": "hand", "id": next(iter(s.mine())), "to": gone})
    assert s.w.now == before, "asking costs nothing"
    seen = s.act({"do": "visit", "to": gone})["result"]
    assert seen.get("gone", False) == (gone in s.w.gone)
    s.w.gone.add(0)
    assert not s.w.closed(0), "who sits at the desk is there"


def test_the_desk_gives_nothing_by_itself():
    """When somebody comes to the desk, whoever sits there decides for themselves what they get in return."""
    s = Seat(3, 40)
    while s.w.now < s.end:
        s.act({"do": "wait"}, look=False)
    assert not [e for e in s.w.events if e[0] >= s.start and e[1] == "pass" and e[3] == 0]


def test_it_beats_like_mail_does():
    """Four departments of a research institute, one mail one hand-over: gets .19 to .20, sends .22 to .27, memory .10 to .12,
    favourite .33 to .44, back .33 to .42, both .70 to .82, who is busy today is so tomorrow
    1.25 to 1.49 times what chance gives, after five days 1.13 to 1.24, after twenty 1.04 to 1.09, between two in bursts of .21 to .28, and after three quiet days people begin by giving
    .87 to .97 times as often as is usual for them."""
    from underfloor.life import measure, passes
    m = [measure(passes(s, 100)) for s in (11, 12)]
    m = {k: st.mean(x[k] for x in m) for k in m[0]}
    assert m["gets"] > .1 and m["sends"] > .1 and .05 < m["memory"] < .3
    assert 1.1 < m["day"] < 1.6 and 1.05 < m["week"] < 1.4 and m["day"] > m["week"] > m["month"] > .95
    assert .3 < m["favourite"] < .5 and .15 < m["back"] < .45 and m["both"] > .5 and m["same"] < .55
    assert .15 < m["pair"] < .38 and m["wakes"] > .4


def test_you_are_told_when_something_of_your_own_broke_elsewhere():
    """It is back on the desk at once, also in the weekend. Whoever sits there should not have to guess why."""
    some = 0
    for seed in range(13, 19):
        s, told = Seat(seed, 40), 0
        w = s.w
        while w.now < s.end:
            mine = {**s.mine(), **s.asleep()}
            seen = len(s.news)
            full = lambda c: sum(b.weight for b in w.b if b.at == c) / w.c[c].holds
            try:                                    # to who is fullest already, for it is rare
                s.act({"do": "hand", "id": max(mine, key=lambda n: (w.b[s.of[n]].home == 0, mine[n].weight)), "to": max((c for c in range(1, 40) if not w.closed(c)), key=full)} if mine else {"do": "wait"}, look=False)
            except Refused:
                s.act({"do": "wait", "minutes": 10}, look=False)
            told += sum("is back with you" in x for x in s.news[seen:])
        own = [e for e in w.events if e[1] == "break" and e[0] >= s.start + 510 and e[4] and w.b[e[2]].home == 0]
        some += len(own)
        assert told == len(own), seed
    assert some
