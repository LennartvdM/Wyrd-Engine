"""Five desks that tell understanding from luck."""
import json
import math
import random
import re

import pytest

from underfloor.beat import DAY, LAW, Beat
from underfloor.exam import BLIND, DAY_ONE, TIMES, chance, judge, share
from underfloor.exam import DESKS as ALL
from underfloor.seat import WEEKS, Refused, Seat, blind, place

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
            assert blind(d, people, DAY_ONE, week(d, people), 3)[0] == BLIND[d][3], "the law has changed: draw BLIND again"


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


def knows(desk):
    """Sees everything there is to see: who is good for it, has room for it now, and is not gone."""
    s = Seat(desk, PEOPLE, (), week(desk), DAY_ONE)
    w = s.w
    while w.now < s.end:
        friday = w.now // DAY % 7 == 4
        mine = {**s.mine(), **(s.asleep() if friday and w.now % DAY >= 960 else {})}
        act = {"do": "wait", "minutes": 10} if friday else {"do": "wait"}
        if mine:
            i = max(mine, key=lambda i: mine[i].weight)
            load = [sum(b.weight for b in w.b if b.at == c.id) + mine[i].weight for c in w.c]
            act = {"do": "hand", "id": i, "to": max(w.c[1:], key=lambda c: math.cos(mine[i].way - c.way) - 5 * (load[c.id] > c.holds) - 9 * w.closed(c.id)).id}
        try:
            s.act(act, look=False)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    return {"law": LAW, "seed": desk, "people": PEOPLE, "day": DAY_ONE, "actions": s.actions}


def test_who_knows_is_told_from_who_does_not():
    said = judge([knows(d) for d in DESKS])
    assert "less than once in 1000" in said and "So this was not luck." in said, said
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
    s = Seat(11, PEOPLE, (), week(11), DAY_ONE)        # a place where it happens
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


def test_to_let_things_break_is_no_way_out():
    """A break takes the weight away. Whoever gives everything to who is fullest already must not come out best."""
    s = Seat(DESKS[0], PEOPLE, (), week(DESKS[0]), DAY_ONE)
    w = s.w
    while w.now < s.end:
        mine = s.mine()
        load = [sum(b.weight for b in w.b if b.at == c.id) / c.holds for c in w.c]
        act = {"do": "hand", "id": max(mine, key=lambda i: mine[i].weight), "to": max(range(1, PEOPLE), key=lambda c: load[c])} if mine else {"do": "wait", "minutes": 60}
        try:
            s.act(act, look=False)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    from underfloor.seat import breaks, finish, heavy
    w = finish(s)
    assert len(breaks(w, s.start)) > 15 and share(DESKS[0], heavy(w, s.start)) < .05


def test_the_story_does_not_say_two_things_at_once():
    """What the desk gave away on the first morning had been there, also when it came long before. And what it took over was not brought."""
    from underfloor.seat import finish, tale
    gave = 0
    for seed in (1, 13, 6):                 # at the first two it comes about, as at one in twelve
        s = Seat(seed, PEOPLE)
        w = s.w
        while w.now < s.end:
            if not s.mine():
                s.act({"do": "wait"}, look=False)
                continue
            i, b = max(s.mine().items(), key=lambda x: x[1].weight)
            try:
                s.act({"do": "hand", "id": i, "to": max((c for c in range(1, PEOPLE) if not w.closed(c)), key=lambda c: sum(x.weight for x in w.b if x.at == c) / w.c[c].holds)}, look=False)
            except Refused:
                s.act({"do": "wait", "minutes": 10}, look=False)
        story = " ".join(tale(finish(s), s.start, s.taken)[1])
        gave += "you gave it to" in story.lower()
        assert not ("you gave it to" in story.lower() and "never had it" in story), story
    assert gave


def test_the_judge_says_how_often_they_told_somebody_whom_to_go_to():
    """It helps even when it is done blindly, so the blind weeks do it as often."""
    s = Seat(DESKS[0], PEOPLE, (), Beat(DESKS[0], PEOPLE).run(26 * 7 + DAY_ONE), DAY_ONE)
    b = max((b for b in s.mine().items() if s.where[b[0]]["from"] != "yourself"), key=lambda x: x[1].weight)
    a = s.where[b[0]]["from"]
    s.act({"do": "tell", "to": a, "id": b[0], "who": 1 + a % (PEOPLE - 1)})
    while s.w.now < s.end:
        s.act({"do": "wait"})
    said = judge([{"law": LAW, "seed": DESKS[0], "people": PEOPLE, "day": DAY_ONE, "actions": s.actions}])
    assert "1 times they told somebody whom to go to" in said and "as often as they did" in said


class NoPool:
    starmap = staticmethod(lambda f, jobs, chunksize: [f(*x) for x in jobs])


def test_telling_everybody_anything_does_not_pass_for_understanding():
    """With 40 people it helps even when done blindly: such weeks beat 77 of 100 that tell nobody. So the judge lets the blind ones tell as well."""
    from underfloor.exam import against, telling
    saved = {"law": LAW, "seed": DESKS[0], "people": 40, "day": DAY_ONE, "actions": [{"do": "tell"}] * 100}
    assert telling(saved) == 100 and telling({**saved, "people": 100}) == 0 
    assert against(NoPool, [{**saved, "actions": []}]) == {DESKS[0]: BLIND[DESKS[0]]}, "whoever tells nobody is held against the book"
    base = place({**saved, "actions": []})[0]
    told = [blind(DESKS[0], 40, DAY_ONE, base, k, 100)[0] for k in range(8)]
    assert sum(share(DESKS[0], x) for x in told) / 8 > .65


def test_a_second_week_is_held_against_blind_weeks_from_its_own_morning():
    """No book can know that morning. And whoever gives things to just anybody again is somewhere among them."""
    def week(after=None):
        first = {"law": LAW, "seed": DESKS[0], "people": PEOPLE, "day": DAY_ONE, **({"after": after} if after else {})}
        base, note = place(first)
        s, r = Seat(DESKS[0], PEOPLE, (), base, DAY_ONE, note), random.Random(5)
        while s.w.now < s.end:
            mine = [n for n, b in s.mine().items() if b.weight > 1]
            try:
                s.act({"do": "hand", "id": mine[0], "to": r.randrange(1, PEOPLE)} if mine else {"do": "wait"}, look=False)
            except Refused:
                s.act({"do": "wait", "minutes": 10}, look=False)
        return {**first, "actions": s.actions}
    one = week()
    two = week(one)
    said = judge([two])
    assert "With somebody blind" in said and "the week before did better than" in said and "4 of the 5 desks" in said
    assert "The script gives away" not in said
    for wrong in ([one, two], [{**two, "after": two}]):
        with pytest.raises(ValueError):
            judge(wrong)


def test_two_exams_are_not_judged_as_one():
    a, b = ({"law": LAW, "seed": ALL[n][0], "people": n, "day": DAY_ONE, "actions": []} for n in (40, 100))
    with pytest.raises(ValueError, match="two exams"):
        judge([a, b])
    with pytest.raises(ValueError, match="not a desk"):
        judge([{**a, "people": 100}])


def test_the_orderly_script_does_what_the_verdict_says_of_it():
    from underfloor.exam import GIVES, SENSIBLE, sensible
    from underfloor.seat import finish, heavy
    for people, desks in ALL.items():
        runs, got = [], []
        for d in desks:
            s = sensible(d, people, 1)
            runs.append({"law": LAW, "seed": d, "people": people, "day": DAY_ONE, "actions": s.actions})
            got.append(share(d, heavy(finish(s), s.start)))
        assert abs(100 * sum(got) / 5 - SENSIBLE[people]) < 30         # the mean of five weeks is off by .13 or so
        said = judge(runs)
        assert f"beats {SENSIBLE[people]} of 100" in said
        assert ("no measure of good sense" in said) == (people == 100)
        gave = int(re.search(r"they gave away (\d+) things and spent 0 hours", said)[1])
        assert abs(gave - GIVES[people]) < 25


def test_the_script_can_begin_with_what_somebody_knew_of_people():
    from underfloor.exam import sensible
    base = week(DESKS[0])
    one = sensible(DESKS[0], PEOPLE, 1, base)
    met = {i: p["good_at_point"] for i, p in one.known.items()}
    two = sensible(DESKS[0], PEOPLE, 1, base, one.known)
    first = next(a for a in two.actions if a["do"] in ("hand", "visit"))
    assert len(met) > 20 and first["do"] == "hand", "it need not go and look first"
    assert {i: p["good_at_point"] for i, p in one.known.items()} == met, "and does not spoil what it was given"


def test_a_script_can_sit_the_first_week_and_leave_a_list():
    from underfloor.clothes import Clothes
    from underfloor.exam import prepared
    clothes = Clothes("housing", 46)
    first = prepared(DESKS[1], PEOPLE, clothes)
    base, note = place({**first, "actions": [], "after": first})
    s = Seat(DESKS[1], PEOPLE, first["actions"], week(DESKS[1]), DAY_ONE)
    assert note == s.note and len(s.known) > 20 and base.now == s.start + 7 * DAY
    for p in clothes.wear([{**p, "carries": []} for p in s.known.values()], s):
        line = next(x for x in note.split("\n") if f"{p['name']} {p['number']} (" in x)
        assert line.startswith(p["good_with"] + ": ")


def test_nothing_of_any_weight_lies_on_the_desk_without_a_name():
    """At these desks a crumb of somebody else's lies there on the first morning, too light to notice. When it grows, it is seen."""
    from underfloor.beat import NOTICE
    grew = 0
    for seed in (2, 7, 6):
        s = Seat(seed, 40)
        crumbs = {b.id for b in s.w.b if b.at == 0 and b.home and b.weight <= NOTICE and b.pace > 0}
        assert crumbs and not crumbs & set(s.names.values())
        while s.w.now < s.end:
            s.act({"do": "wait"}, look=False)
            shown = {b.id for b in [*s.mine().values(), *s.asleep().values()]}
            assert all(b.id in shown for b in s.w.b if b.at == 0 and b.weight > NOTICE)
        grew += any("lying here all along" in n for n in s.news)
    assert grew


def test_work_that_runs_into_the_evening_says_so():
    s = Seat(DESKS[0], 40, (), week(DESKS[0]), DAY_ONE)
    s.act({"do": "wait", "minutes": 500}, look=False)
    said = s.act({"do": "work", "id": next(iter(s.mine())), "minutes": 480})
    assert said["now"].endswith("08:30") and said["result"].startswith("The day was over before you were.")
    s.act({"do": "wait", "minutes": 490}, look=False)
    said = s.act({"do": "work", "id": next(iter(s.mine())), "minutes": 20})      # until five sharp
    assert said["now"].endswith("08:30") and said["result"].startswith("That was the day.")
