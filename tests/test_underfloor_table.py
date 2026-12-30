"""Two who decide for themselves in one place."""
import json
import random
import socket
import threading
import time
import urllib.request

import pytest

from underfloor.beat import Beat
from underfloor.seat import Refused, heavy
from underfloor.table import Table, again, helped, serve, text


def play(t, me, wait=.002, until=None):
    r, s = random.Random(me), t.seats[me]
    while t.w.now < (until or t.end):
        time.sleep(r.random() * wait)
        with t.lock:
            mine, seen = list(s.mine()), [x["id"] for p in s.known.values() for x in p["carries"]]
        x, to = r.random(), r.randrange(1, t.people + 1)
        a = ({"do": "hand", "id": r.choice(mine), "to": to} if mine and x < .6 else {"do": "visit", "to": to} if x < .7 else {"do": "take", "id": r.choice(seen)} if seen and x < .8
             else {"do": "say", "text": f"hello {me}"} if x < .83 else {"do": "work", "id": mine[0], "minutes": r.choice((30, 120))} if mine and x < .95 else {"do": "wait", "minutes": r.choice((10, 60))})
        try:
            t.act(me, a)
        except Refused:
            pass


def both(t, f):
    hands = [threading.Thread(target=f, args=(t, me), daemon=True) for me in t.seats]
    [h.start() for h in hands]
    [h.join(120) for h in hands]
    assert not any(h.is_alive() for h in hands), "one of them waits for ever"


@pytest.fixture(scope="module")
def base():
    return Beat(3, 40).run(26 * 7 + 2)


def test_the_same_order_gives_the_same_week_whoever_was_quicker(base):
    t = Table(3, 40, base=base)
    both(t, play)
    u = again(json.loads(json.dumps(t.saved())))
    assert u.w.events == t.w.events and u.log == t.log and len(t.log) > 50
    for me in t.seats:
        a, b = t.seats[me], u.seats[me]
        assert (a.news, a.where, a.actions, a.heard) == (b.news, b.where, b.actions, b.heard)
    assert "What they said to each other" in text(u) and f"number {t.second}" in text(u)


def test_two_who_only_wait_are_nobody(base):
    t = Table(3, 40, base=base)
    def waits(t, me):
        while t.w.now < t.end:
            t.act(me, {"do": "wait", "minutes": 480})
    both(t, waits)
    assert t.w.now == t.end
    assert heavy(t.finished(), t.start) == t.without()["nobody"][0]


def test_time_stands_still_until_both_have_decided(base):
    t = Table(3, 40, base=base)
    first = threading.Thread(target=t.act, args=(0, {"do": "wait", "minutes": 60}), daemon=True)
    first.start()
    time.sleep(.3)
    began = t.start + 510
    assert t.w.now == began and first.is_alive()
    t.act(t.second, {"do": "wait", "minutes": 10})
    time.sleep(.2)
    assert t.w.now == began + 10 and first.is_alive()
    t.act(t.second, {"do": "wait", "minutes": 50})
    first.join(5)
    assert not first.is_alive() and t.w.now == began + 60


def test_the_other_one_sees_from_where_they_sit(base):
    t = Table(3, 40, base=base)
    s = t.seats[t.second]
    assert {t.w.b[i].home for i in s.own.values()} == {t.second}
    assert all(b.at == t.second for b in s.mine().values())
    with pytest.raises(Refused, match="That is you"):
        t.act(t.second, {"do": "visit", "to": t.second})
    with pytest.raises(Refused):
        t.act(0, {"do": "visit", "to": 40})
    assert t.log == [], "what was refused did not happen"
    t.act(t.second, {"do": "say", "text": "I am here"})
    assert t.seats[0].heard[0]["text"] == "I am here" and t.seats[0].heard[0]["from"] == t.second and not s.heard
    b = t.w.b[next(iter(s.own.values()))]
    b.at, b.weight, b.path = t.second, .5, [t.second]
    s._look()
    name = next(n for n, x in s.mine().items() if x is b)
    hands = [threading.Thread(target=t.act, args=(t.second, {"do": "hand", "id": name, "to": 40}), daemon=True), threading.Thread(target=t.act, args=(0, {"do": "wait", "minutes": 10}), daemon=True)]
    [h.start() for h in hands]
    [h.join(5) for h in hands]
    assert b.at == 0 and any(f"Number {t.second} comes with something" in x for x in t.seats[0].news)
    assert "You are number" in helped(t, t.second) and "You have the desk" in helped(t, 0)
    assert all("same measure everywhere" not in helped(t, me) and "What weighs 10 for you" in helped(t, me) for me in t.seats)


def test_it_goes_on_without_whoever_walks_off_until_they_are_back(base):
    t = Table(3, 40, base=base)
    h = threading.Thread(target=t.act, args=(0, {"do": "wait", "minutes": 120}), daemon=True)
    h.start()
    time.sleep(.2)
    began = t.w.now
    assert not t.go_on_without(60) and t.w.now == began, "that was not long"
    assert t.go_on_without(.1) and t.w.now == began + 10
    time.sleep(.1)
    assert t.go_on_without(60) and t.w.now == began + 20, "who is away stays away"
    away = t.seats[t.second]
    assert sum("went on without you" in x for x in away.news) == 1
    t.act(t.second, {"do": "wait", "minutes": 30})
    time.sleep(.1)
    assert t.w.now == began + 50 and not t.go_on_without(60), "now they are back"
    t.act(t.second, {"do": "wait", "minutes": 70})
    h.join(5)
    assert not h.is_alive() and not t.go_on_without(0), "nobody waits for anybody"
    u = again(json.loads(json.dumps(t.saved())))
    assert u.w.events == t.w.events and u.seats[t.second].news == away.news


def test_nothing_disappears_without_a_word_and_both_hear_what_broke(base):
    t = Table(3, 40, base=base)

    def turn(mine, other):
        hands = [threading.Thread(target=t.act, args=(0, mine), daemon=True), threading.Thread(target=t.act, args=(t.second, other), daemon=True)]
        [h.start() for h in hands]
        [h.join(5) for h in hands]
    turn({"do": "wait", "minutes": 30}, {"do": "visit", "to": 40})
    seen = t.seats[t.second].known[0]["carries"]
    i = t.seats[t.second].of[seen[0]["id"]]
    turn({"do": "wait", "minutes": 10}, {"do": "take", "id": seen[0]["id"]})
    assert t.w.b[i].at == t.second and any(f"Number {t.second} takes c" in x and "off you" in x for x in t.seats[0].news)
    turn({"do": "wait", "minutes": 10}, {"do": "hand", "id": next(iter(t.seats[t.second].mine())), "to": 40})
    assert not any("off you" in x for x in t.seats[t.second].news), "what they gave themselves was not taken"
    for me in t.seats:
        v = t.verdict(t.seats[me])
        assert len(v["what_broke"]) == v["broke_in_the_whole_place"] == len({x[:9] + x for x in v["what_broke"]}) > 0
        assert all(", with number " in x or ", with you" in x for x in v["what_broke"])


def test_two_doors_and_an_answer_that_is_not_there_yet(tmp_path, monkeypatch):
    from underfloor import table
    from underfloor.clothes import Clothes
    monkeypatch.setattr(table, "PATIENCE", .3)

    with socket.socket() as x:
        x.bind(("127.0.0.1", 0))
        port = x.getsockname()[1]
    t, doors = serve(3, 40, port, tmp_path / "w.json", clothes=Clothes("housing"), second=8)
    [threading.Thread(target=d.serve_forever, daemon=True).start() for d in doors]

    def ask(who, path, body=None):
        return json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port + who}{path}", json.dumps(body).encode() if body else None), timeout=20).read())
    try:
        assert "GET /api/answer" in ask(1, "/api")["help"] and "GET /api/answer" in ask(0, "/api")["help"]
        assert "not_yet" in ask(0, "/api/act", {"do": "wait", "minutes": 30})
        assert "still busy" in ask(0, "/api/act", {"do": "wait", "minutes": 30})["error"]
        assert ask(1, "/api/act", {"do": "say", "text": "number 5 has c1"})["result"]
        assert "result" in ask(1, "/api/act", {"do": "wait", "minutes": 30})
        got = ask(0, "/api/answer")
        assert got["result"] == "Time passes." and got["said_to_you"][0]["text"] == "number 5 has c1", "what they said is not dressed: their c1 is another"
        assert "error" in ask(1, "/api/act", {"do": "hand", "id": "c99", "to": 3}) and "error" in ask(1, "/api/act", {"do": 5})
        seen = json.dumps([ask(i, p) for i in (0, 1) for p in ("/api", "/api/desk")])
        assert "ties" not in seen and "\"way\"" not in seen and "seed" not in seen
        saved = json.loads((tmp_path / "w.json").read_text())
        assert again(saved).w.events == t.w.events and [who for who, _ in saved["log"]] == [0, 8, 8]
    finally:
        [d.shutdown() for d in doors]
