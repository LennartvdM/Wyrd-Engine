import json
import tarfile
import threading
import urllib.error
import urllib.request

import pytest

from underfloor.engine import DISTORTIONS, END, Refused, Session, debrief
from underfloor.fairness import check
from underfloor.pack import build
from underfloor.players import PLAYERS, play
from underfloor.server import Game, servers
from underfloor.weeks import tallow_court as week

SEEDS = range(1, 13)


def tale(w):
    return [(f.t, f.text, f.because) for f in w.facts], [(m.t, m.text) for m in w.messages], [(o["t"], o["text"]) for o in w.outcomes]


@pytest.mark.parametrize("name", PLAYERS)
def test_same_seed_and_actions_give_the_same_week(name):
    s = play(name, week, 3)
    assert tale(s.world) == tale(play(name, week, 3).world)
    assert tale(s.world) == tale(s.replay(s.world.actions).world)


@pytest.mark.parametrize("name", PLAYERS)
def test_everything_has_a_cause(name):
    for seed in SEEDS:
        w = play(name, week, seed).world
        ids = [f.id for f in w.facts]
        for i, f in enumerate(w.facts):
            assert f.because or f.kind in ("root", "choice"), f.text
            assert all(b in ids[:i] for b in f.because), f.text
        for m in w.messages:
            assert m.because and all(b in ids for b in m.because), m.key
            assert m.text == m.plain or m.distortions, m.key


def test_careful_beats_absent_beats_obedient():
    for seed in SEEDS:
        for d in (1, 3):
            dials = {k: d for k in DISTORTIONS}
            harm = {n: debrief(play(n, week, seed, dials).world)["harm"] for n in PLAYERS}
            assert harm["careful"] == 0 and harm["absent"] < harm["obedient"], (seed, d, harm)


def test_every_situation_can_be_understood_in_time():
    for seed in SEEDS:
        for d in (0, 1, 3):
            bad = [k for k, v in check(week, seed, {x: d for x in DISTORTIONS}).items() if not v["fair"]]
            assert not bad, (seed, d, bad)


def test_dials_change_the_telling_not_the_events():
    plain, wicked = (play("absent", week, 5, {k: d for k in DISTORTIONS}).world for d in (0, 4))
    assert [f.text for f in plain.facts] == [f.text for f in wicked.facts]
    assert not any(m.distortions for m in plain.messages) and sum(bool(m.distortions) for m in wicked.messages) > 15


def test_clue_ids_are_real():
    ids = {c.id for c in week.CLUES}
    assert len(ids) == len(week.CLUES)
    src = open(week.__file__).read()
    for sets in week.INSIGHT.values():
        for s in sets:
            for c in s:
                assert c in ids or c.startswith("from:") or f'clue="{c}"' in src, c
    for c in week.CLUES:
        for x in c.lead:
            assert x in ids or x.startswith("from:") or f'clue="{x}"' in src, x


def test_two_seats_share_the_clock():
    s = Session(week, 1, seats=("a", "b"))
    start = s.world.now
    s.act("a", "visit", {"where": "3B"})
    assert s.world.now == start                          # b is still free
    with pytest.raises(Refused):
        s.act("a", "visit", {"where": "3C"})
    s.act("b", "lookup", {"text": "3B"})
    assert s.world.now == start + 5


def test_broken_promise_is_noticed():
    s = Session(week, 1)
    s.act("desk", "call", {"to": "Emeka Okafor", "stance": "promise", "what": "visit", "by": "Mon 12:00", "text": "Someone will come"})
    s.world.advance(END)
    assert s.world.promises[0].status == "broken" and any("today" in m.text and m.sender == "okafor" for m in s.world.messages)


@pytest.fixture
def doors():
    game = Game(week, 7)
    desk, control, token = servers(game, ("127.0.0.1", 0), 0)
    for x in (desk, control):
        threading.Thread(target=x.serve_forever, daemon=True).start()

    def ask(server, path, body=None, owner=False):
        r = urllib.request.Request(f"http://127.0.0.1:{server.server_port}{path}", None if body is None else json.dumps(body).encode(), {"X-Owner": token} if owner else {})
        try:
            with urllib.request.urlopen(r) as x:
                return x.status, x.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
    yield desk, control, ask
    for x in (desk, control):
        x.shutdown()
        x.server_close()


def test_the_desk_door_gives_nothing_away(doors):
    desk, control, ask = doors
    seen = ""
    odd = [{"verb": "explode"}, {"verb": "call", "to": "Rosa Lindqvist", "text": "hi"}, {"verb": "call", "to": "Nobody", "text": "hi"}, {"verb": "visit", "where": "nowhere"},
           {"verb": "call", "to": ["x"], "text": {"a": 1}}, {"seat": "owner", "verb": "wait"}, {"verb": "wait", "minutes": "soon"}, {"verb": "wait", "minutes": []}]
    for body in odd + [{"verb": "lookup", "text": "3B"}] + [{"verb": "wait"}] * 60:
        seen += ask(desk, "/api/act", body)[1] + ask(desk, "/api/desk")[1]
    for path in ("/", "/api", "/api/state", "/api/forecast", "/../engine.py", "/static/control.html"):
        seen += ask(desk, path)[1]
    over, crashed = '"over": true' in seen, "Something went wrong" in seen     # plain booleans: pytest is very slow at diffing megabytes
    assert over and not crashed
    # field names, not bare words: residents are allowed to say "because"
    fields = ["distortions", "because", "situation", "plain", "seed", "dials", "harm", "trust", "clues", "fairness", "key", "sender"]
    leaks = [w for w in [f'"{f}"' for f in fields] + ["Traceback"] + [x["truth"] for x in week.SITUATIONS.values()] if w in seen]
    assert leaks == []
    unknown = [json.loads(ask(desk, "/api/act", b)[1])["error"] for b in odd[1:3]]
    assert all(e.startswith(("No contact details", "The week is over")) for e in unknown)


def test_control_door_needs_the_token_and_can_replay(doors):
    desk, control, ask = doors
    assert ask(control, "/api/state")[0] == 403 and ask(control, "/?token=guess")[0] == 403
    ask(desk, "/api/act", {"verb": "send", "to": "Brisk Recovery", "where": "car park", "text": "tow it"})
    state = json.loads(ask(control, "/api/state", owner=True)[1])
    assert state["actions"][0]["verb"] == "send"
    r = json.loads(ask(control, "/api/whatif", {"drop": [0]}, True)[1])
    assert r["then"]["harm"] < r["was"]["harm"] and any("towed" in f["text"] for f in r["gone"])
    r = json.loads(ask(control, "/api/whatif", {"add": {"at": "Mon 09:00", "verb": "visit", "where": "boiler room"}}, True)[1])
    assert "orange" in r["result"]
    assert json.loads(ask(control, "/api/state", owner=True)[1])["actions"] == state["actions"]


def test_tarball_is_repeatable_and_complete(tmp_path):
    a, b = build(tmp_path / "a"), build(tmp_path / "b")
    assert a.read_bytes() == b.read_bytes()
    names = tarfile.open(a).getnames()
    for need in ("/run", "/README.md", "/underfloor/engine.py", "/underfloor/static/desk.html", "/underfloor/weeks/tallow_court.py"):
        assert any(n.endswith(need) for n in names), need
