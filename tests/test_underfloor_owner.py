"""The owner sees everything, and it is true."""
import json
import math
import random
import statistics as st

from underfloor.beat import LAW
from underfloor.clothes import Clothes
from underfloor.owner import SPREAD, debrief, page, text
from underfloor.seat import Refused, Seat, breaks, finish


def sat(aim, seed=3, dice=0, days=7):
    """A week in which everything goes to somebody. aim: None is just anybody, else whoever fits best of those who are there."""
    r, s = random.Random(dice), Seat(seed, 40)
    while s.w.now < s.end and s.w.now < s.start + days * 1440:
        mine = s.mine()
        n = max(mine, key=lambda n: mine[n].weight, default=None)
        try:
            s.act({"do": "hand", "id": n, "to": max((c for c in range(1, 40) if not s.w.closed(c)), key=lambda c: math.cos(mine[n].way - s.w.c[c].way)) if aim else r.randrange(1, 40)} if n else {"do": "wait"}, look=False)
        except Refused:
            s.act({"do": "wait", "minutes": 10}, look=False)
    return {"law": LAW, "seed": seed, "people": 40, "day": 2, "actions": s.actions}, s


def test_the_page_tells_the_week_that_was_and_no_other():
    saved, s = sat(None, 59)
    d, w = debrief(saved, Clothes("school")), finish(s)
    assert [b["t"] + s.start for b in d["broke"]] == [e[0] for e in breaks(w, s.start)]
    assert len(d["hands"]) == sum(a["do"] == "hand" for a in saved["actions"])
    assert len(w.ways) == len(w.events)


def test_just_anybody_comes_to_a_half_and_who_fits_best_to_nearly_all():
    blind = [debrief(sat(None, seed, seed)[0]) for seed in range(20, 32)]
    aims = [d["aim"] for d in blind]
    assert abs(st.mean(aims) - .5) < .04 and sum(abs(d["aim"] - .5) > d["blind"] for d in blind) <= 2
    assert all(d["blind"] == 2 * SPREAD / len(d["hands"]) ** .5 for d in blind)
    best = debrief(sat(True)[0])
    assert best["aim"] > .85 and "not luck" in text(best) and "cannot be told" in text(blind[aims.index(sorted(aims)[6])])


def test_the_subject_hears_its_own_aim():
    saved, s = sat(None)
    said = s.desk()["verdict"]["each_thing_you_gave_away_fitted_better_than_with_so_many_of_100_others"]
    assert said == round(100 * debrief(saved)["aim"])


def test_a_note_cannot_become_part_of_the_page():
    saved, _ = sat(True)
    saved["actions"].append({"do": "note", "text": "</script><script>alert(1)</script>"})
    html = page(debrief(saved, Clothes("housing")))
    assert "<script>alert" not in html and "/*DATA*/" not in html and "http://" not in html.replace("http://www.w3.org/2000/svg", "")


def test_an_unfinished_week_can_be_read_too():
    d = debrief(sat(True, days=2)[0])
    assert not d["over"] and d["hands"]
    json.dumps(d)
    nothing = debrief({"law": LAW, "seed": 3, "people": 40, "day": 2, "actions": []})
    assert nothing["aim"] is None and "Nothing was handed" in text(nothing)


def test_a_week_run_again_with_nothing_changed_is_the_same_week():
    from underfloor.again import moments, plan, rerun, w_start
    from underfloor.seat import place
    saved, s = sat(None, 62)
    base = place(saved)[0]
    steps, after = plan(saved, base)
    assert after.w.events == s.w.events and w_start(saved) == base.now
    assert rerun(saved, base, steps, len(steps)) == len(breaks(finish(s), s.start))
    for i, k in moments(saved, base)[2]:
        assert i in steps[k][3]                     # the desk really had it then


def test_one_thing_done_differently():
    from underfloor.again import moments, rerun, what_if
    from underfloor.seat import place
    saved, _ = sat(None, 62)
    found = what_if(saved, 2)
    assert found["looked_at"] and found["broke"] == len(debrief(saved)["broke"])
    for m in found["moments"]:
        assert max(m["others"]) < min(m["nothing"] + [found["broke"]]) and m["gave"] not in m["best"]
    base = place(saved)[0]
    steps, _, at = moments(saved, base)
    gone = {t: g for t, *_, g in steps}
    assert any(gone.values()) and not any(set(m["best"]) & gone[m["t"]] for m in found["moments"]), "nothing could have been given to them"
    i, k = at[0]
    assert rerun(saved, base, steps, k, i, 7) == rerun(saved, base, steps, k, i, 7)
    d = debrief(saved, Clothes("housing"), found)
    assert "made the difference" in text(d) and "made the difference" not in text(debrief(saved))
    assert "/*DATA*/" not in page(d)


def test_what_the_subject_never_saw_has_the_same_name_for_owner_and_subject():
    """What they did see is called as they knew it."""
    s = Seat(3, 40)
    s.act({"do": "wait"})
    s._until(s.end)
    c, saved = Clothes("housing"), {"law": LAW, "seed": 3, "people": 40, "day": 2, "actions": [{"do": "wait"}]}
    said = c.wear(s.desk(), s)["verdict"]["what_did_most_harm"][0].split(".")[0]
    knew = [n for n, i in s.names.items() if i == s.of["x1"]]
    assert knew or said == debrief(saved, Clothes("housing"))["story"][0].split(".")[0]
    assert s.where["x1"]["point"] % .5 == 0
