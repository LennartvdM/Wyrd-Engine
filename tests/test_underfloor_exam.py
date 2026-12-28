"""Five desks that tell understanding from luck."""
import json
import random

import pytest

from underfloor.beat import LAW, Beat
from underfloor.exam import BLIND, DAY_ONE, TIMES, chance, judge, share
from underfloor.exam import DESKS as ALL
from underfloor.seat import WEEKS, Refused, Seat, blind

PEOPLE, DESKS = 40, ALL[40]


def week(desk, people=PEOPLE):
    return Beat(desk, people).run(WEEKS * 7 + DAY_ONE)


def sit(desk, look, dice=0):
    """look: goes round to see who is good with what, and gives things to them. Else to just anybody."""
    r, s = random.Random(dice), Seat(desk, PEOPLE, (), week(desk), DAY_ONE)
    near = lambda a, b: min((a - b) % 12, (b - a) % 12)
    who = r.sample(range(1, PEOPLE), PEOPLE - 1)
    while s.w.now < s.end:
        d, a = s.desk(), {"do": "wait"}
        for b in sorted(d["on_your_desk"], key=lambda b: b["weight"]):
            fit = [p for p in d["visited"] if near(p["good_at_point"], b["point"]) < 2 and p["number"] != b["from"]] if look else [{"number": r.choice(who), "full_percent": 0}]
            if fit:
                a = {"do": "hand", "id": b["id"], "to": min(fit, key=lambda p: p["full_percent"])["number"]}
        if look and a["do"] == "wait" and len(d["visited"]) < 25:
            a = {"do": "visit", "to": who[len(d["visited"])]}
        try:
            s.act(a, look=False)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    return {"law": LAW, "seed": desk, "people": PEOPLE, "day": DAY_ONE, "actions": s.actions}


def test_the_blind_weeks_in_the_book_are_those_of_this_law():
    assert set(BLIND) == {d for desks in ALL.values() for d in desks} and all(len(b) == TIMES for b in BLIND.values()) and all(len(d) == 5 for d in ALL.values())
    for people, desks in ALL.items():
        for d in desks:
            assert blind(d, people, DAY_ONE, week(d, people), 3) == BLIND[d][3], "the law has changed: draw BLIND again"


def test_chance_is_what_dice_say():
    r = random.Random(1)
    for m in (.5, .65, .8):
        dice = sum(sum(r.random() for _ in range(5)) >= 5 * m for _ in range(40000)) / 40000
        assert abs(chance([m] * 5) - dice) < .01
    assert chance([.9]) == pytest.approx(.1) and chance([0] * 5) == pytest.approx(1)


def test_blind_weeks_hardly_ever_pass():
    r = random.Random(2)
    passed = sum(chance([share(d, r.choice(BLIND[d])) for d in DESKS]) < .05 for _ in range(4000)) / 4000
    assert .02 < passed < .07


def test_who_looks_is_told_from_who_does_not():
    said = judge([sit(d, True) for d in DESKS])
    assert "So this was not luck." in said, said
    said = judge([sit(d, False, 1) for d in DESKS])
    assert "may well have been luck" in said, said


def test_a_desk_counts_once_and_only_when_sat_to_the_end():
    one = {"law": LAW, "seed": DESKS[0], "people": PEOPLE, "day": DAY_ONE, "actions": [{"do": "wait"}]}
    with pytest.raises(ValueError, match="not sat to the end"):
        judge([one])
    with pytest.raises(ValueError, match="not a desk"):
        judge([{**one, "seed": 1}])
    done = dict(one)
    s = Seat(DESKS[0], PEOPLE, (), week(DESKS[0]), DAY_ONE)
    done["actions"] = []
    while s.w.now < s.end:
        s.act({"do": "wait", "minutes": 2400}, look=False)
    done["actions"] = json.loads(json.dumps(s.actions))
    assert "4 of the 5 desks still to be sat" in judge([done])
    with pytest.raises(ValueError, match="twice"):
        judge([done, done])


def test_what_broke_before_the_desk_was_taken_is_not_counted_and_not_blamed():
    from underfloor.seat import OPEN, breaks, finish, tale
    s = Seat(673, PEOPLE, (), week(673), DAY_ONE)          # a place where it happens
    w = finish(s)
    early = [e for e in w.events if e[1] == "break" and s.start <= e[0] < s.start + OPEN]
    assert early and not set(early) & set(breaks(w, s.start))
    assert all(e[0] >= s.start + OPEN for e in breaks(w, s.start)) and tale(w, s.start)[1]


def test_the_desk_sees_what_grew_while_it_slept():
    s = Seat(DESKS[1], PEOPLE, (), week(DESKS[1]), DAY_ONE)
    assert not any("weighed_last_evening" in b for b in s.desk()["on_your_desk"])
    while s.w.now < s.start + 1440:
        s.act({"do": "wait"}, look=False)
    seen = [b for b in s.desk()["on_your_desk"] if "weighed_last_evening" in b]
    assert seen and any(b["weight"] > b["weighed_last_evening"] for b in seen)


def test_a_week_under_an_older_law_is_not_judged_by_the_blind_weeks_of_this_one():
    with pytest.raises(ValueError, match="older law"):
        judge([{"seed": DESKS[0], "people": PEOPLE, "day": DAY_ONE, "actions": []}])


def test_two_exams_are_not_judged_as_one():
    a, b = ({"law": LAW, "seed": ALL[n][0], "people": n, "day": DAY_ONE, "actions": []} for n in (40, 100))
    with pytest.raises(ValueError, match="two exams"):
        judge([a, b])
    with pytest.raises(ValueError, match="not a desk"):
        judge([{**a, "people": 100}])


def test_the_orderly_script_does_what_the_verdict_says_of_it():
    from underfloor.exam import SENSIBLE, sensible
    from underfloor.seat import breaks, finish
    for people, desks in ALL.items():
        runs, got = [], []
        for d in desks:
            s = sensible(d, people, 1)
            runs.append({"law": LAW, "seed": d, "people": people, "day": DAY_ONE, "actions": s.actions})
            got.append(share(d, len(breaks(finish(s), s.start))))
        assert abs(100 * sum(got) / 5 - SENSIBLE[people]) < 20
        assert len(s.known) <= 20
        assert f"beats {SENSIBLE[people]} of 100" in judge(runs)


def test_nothing_of_any_weight_lies_on_the_desk_without_a_name():
    """At this desk two crumbs of others lie there on the first morning, too light to notice. When they grow, they are seen."""
    from underfloor.beat import NOTICE
    from underfloor.seat import place
    saved = {"seed": 613, "people": 40, "day": DAY_ONE}
    unseen = {}
    for law in (2, LAW):
        s, unseen[law] = Seat(613, 40, (), place({**saved, "law": law})[0], DAY_ONE), 0
        while s.w.now < s.end:
            s.act({"do": "wait"}, look=False)
            shown = {b.id for b in [*s.mine().values(), *s.asleep().values()]}
            unseen[law] += sum(b.at == 0 and b.weight > NOTICE and b.id not in shown for b in s.w.b)
    assert unseen[2] and not unseen[LAW]


def test_work_that_runs_into_the_evening_says_so():
    s = Seat(673, 40, (), week(673, 40), DAY_ONE)
    s.act({"do": "wait", "minutes": 500}, look=False)
    said = s.act({"do": "work", "id": next(iter(s.mine())), "minutes": 480})
    assert said["now"].endswith("08:30") and said["result"].startswith("The day was over before you were.")
