"""Two doors on one engine. The desk door knows nothing it should not; the control door needs a token
and only listens on this machine."""
import json
import secrets
import sys
import threading
import time
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import VERSION
from .engine import (DISTORTIONS, END, MINUTES, PROMISES, STANCES, Action, Refused, Session, debrief, fact_dict,
                     message_dict, next_open, show, T)
from .fairness import check
from .film import film, heading
from .players import play
from .report import page, team

STATIC = Path(__file__).parent / "static"
HELP = {
    "how": "POST /api/act with JSON: {\"seat\": \"desk\", \"verb\": ..., ...}. The answer holds everything new since your last action.",
    "time": "Every action takes working time. Time only passes while you act or wait.",
    "verbs": {
        "call": "to, text, stance (default ask). 15 minutes. They may not pick up.",
        "write": "to, text, stance. 10 minutes. They answer when they answer.",
        "send": "to (a colleague or anyone else who does jobs), where, text (what for). 10 minutes to arrange. Contractors cost money, and the week has a budget.",
        "visit": "where. 45 minutes. You go and look.",
        "evening": "where. Decide it during the day, it takes no time now. After closing you go there and stay as long as it takes. One place a night, and you start at 10:30 the next morning. You can change your mind until closing. Not on Friday.",
        "lookup": "text. 5 minutes. Searches the records.",
        "file": "title, messages (list of ids), text (your theory). Free. Your own notes on what belongs together.",
        "wait": "minutes, or 'news' to wait for the next message, for at most three hours. It stops at 16:00, so you can still act; from then on it runs until the next morning, and the night happens without you, unless you planned an evening.",
    },
    "stances": STANCES, "promises": "stance promise also needs what (" + ", ".join(PROMISES) + ") and by ('Tue 14:00').",
    "to": "a name, phone number, email address, or the id of a message to answer its sender.",
    "look": "GET /api/desk?seat=desk shows everything on the desk, including the directory.",
}


TEAM = {
    "how": "You share this desk. Everybody sees every message that comes in. Nobody hears the others' calls or sees their searches, visits and letters: the diary only says that they did it. "
           "Time moves when everybody at the desk is busy or waiting, so an answer can take a while to come back.",
    "tell": "text, to (a name; leave it out for everybody). 5 minutes. The only way to let the others know something.",
    "news": "GET /api/news?seat=<you> waits until your action is finished, if /api/act came back with \"still\". It returns the same thing.",
}


class Game:
    def __init__(self, week, seed=1, dials=None, seats=("desk",), live=0, save=None, truths=None, patience=300):
        self.week, self.live, self.save, self.seats, self.patience = week, live, save, tuple(seats), patience
        self.lock = threading.RLock()
        self.turn = threading.Condition(self.lock)
        self.new(seed, dials, truths=truths)

    def new(self, seed, dials, actions=(), truths=None):
        self.session = Session(self.week, seed, dials, self.seats, truths)
        if actions:
            last = actions[-1].t
            self.session = self.session.replay(actions, last)
            self.session.settle()
        self.seen = {s: [0, 0, 0] for s in self.seats}
        self.last = {s: time.monotonic() for s in self.seats}
        self.origin = (time.monotonic(), self.session.world.now)
        self.fair = self.others = None
        self.turns = []

    def tick(self):
        if self.live:
            start, base = self.origin
            self.session.world.advance(base + int((time.monotonic() - start) * self.live))

    def store(self):
        if self.save:
            w = self.session.world
            Path(self.save).write_text(json.dumps({"version": VERSION, "week": self.week.ID, "seed": w.seed, "dials": w.dials, "truths": w.truths, "seats": self.seats, "actions": [asdict(a) for a in w.actions]}, indent=1))

    # -- what the subject may see ------------------------------------------------
    def _outcome(self, o):
        return {"at": show(o["t"]), "verb": o["verb"], **{k: v for k, v in o["args"].items()}, "result": o["text"]}

    def _note(self, n):
        return {"at": show(n["t"]), "from": n["from"], "text": n["text"]}

    def help(self):
        return HELP if len(self.seats) == 1 else {**HELP, "team": {**TEAM, "at this desk": list(self.seats)}}

    def desk(self, seat):
        if seat not in self.seats:
            raise Refused("No such seat.")
        w = self.session.world
        people = self.week.PEOPLE
        return {
            "title": self.week.TITLE, "brief": self.week.BRIEF, "clock": show(w.now), "over": w.now >= END, "seat": seat,
            "busy_until": show(w.busy[seat]) if w.busy.get(seat, 0) > w.now else None,
            "messages": [message_dict(m) for m in w.messages],
            "outcomes": [self._outcome(o) for o in w.outcomes if o["seat"] == seat],
            "directory": [{"name": p["name"], "role": p["role"], "flat": p.get("flat"), "phone": p["phone"]}
                          for k, p in people.items() if k in w.known and p.get("kind") != "stranger"],
            "jobs": [people[k]["name"] for k in self.week.WORKERS], "places": self.week.PLACES,
            "promises": [{"to": people[p.to]["name"], "what": p.what, "by": show(p.by), "note": "done" if w.promise_done(p) else "reported done" if p.what == "repair" and w.s.get("teun_did:" + str(people[p.to].get("flat"))) else "time has passed" if w.now >= p.by else ""} for p in w.promises],
            "cases": [c for c in w.cases if c["seat"] == seat], "spent": sum(x["amount"] for x in w.spent),
            "budget": {"week": w.s["budget"], "booked": w.s["booked"]},
            **({} if len(self.seats) == 1 else {
                "colleagues": [s for s in self.seats if s != seat], "notes": [self._note(n) for n in w.notes if n["to"] == seat],
                "diary": [{"at": show(o["t"]), "who": o["seat"], "did": o["verb"], "to": o["args"].get("to") or o["args"].get("where") or ""} for o in w.outcomes if o["seat"] != seat and o["verb"] != "tell"]}),
        }

    def act(self, body):
        seat, verb = str(body.get("seat", "desk")), str(body.get("verb", ""))
        args = {k: v for k, v in body.items() if k in ("to", "text", "stance", "what", "by", "where", "title", "messages", "minutes")}
        with self.turn:
            self.session.act(seat, verb, args, live=bool(self.live))
            self.last[seat] = time.monotonic()
            self.store()
            self.turn.notify_all()
            return self.news(seat, 0 if body.get("block") is False else 50)

    def _held_up(self, seat):
        """This seat has something running, and time stands still because somebody else has not decided yet."""
        w = self.session.world
        return not self.live and len(self.seats) > 1 and w.now < END and (w.busy.get(seat, 0) > w.now or seat in self.session.waiting)

    def news(self, seat, seconds=50):
        """Everything new for this seat. At a shared desk it waits for the others, and somebody who does nothing
        for a long time in the real world is taken to be waiting."""
        if seat not in self.seats:
            raise Refused("No such seat.")
        until = time.monotonic() + seconds
        while self._held_up(seat) and time.monotonic() < until:
            self.turn.wait(min(5, max(.05, until - time.monotonic())))
            for s in self.seats:
                if self._held_up(seat) and not self._held_up(s) and time.monotonic() - self.last[s] > self.patience:
                    self.session.act(s, "wait", {})
                    self.turn.notify_all()
        w, cursor = self.session.world, self.seen[seat]
        mine = [o for o in w.outcomes if o["seat"] == seat]
        reply = {"clock": show(w.now), "over": w.now >= END,
                 "outcomes": [self._outcome(o) for o in mine[cursor[1]:]], "messages": [message_dict(m) for m in w.messages[cursor[0]:]]}
        told = [n for n in w.notes if n["to"] == seat]
        if len(self.seats) > 1:
            reply["notes"] = [self._note(n) for n in told[cursor[2]:]]
            if self._held_up(seat):
                reply["still"] = "Your action is not finished: the others at the desk are still making up their minds. GET /api/news?seat=" + seat
        self.seen[seat] = [len(w.messages), len(mine), len(told)]
        return reply

    # -- what the owner sees ------------------------------------------------------
    def owner(self):
        w = self.session.world
        if self.fair is None:
            self.fair = check(self.week, w.seed, w.dials, w.truths)
            self.others = {n: debrief(play(n, self.week, w.seed, w.dials, w.truths).world)["harm"] for n in ("careful", "prompt", "absent", "obedient")}
        return {
            "week": self.week.NAME, "seed": w.seed, "dials": w.dials, "base": DISTORTIONS, "truths": w.truths, "options": self.week.TRUTHS, "clock": show(w.now), "over": w.now >= END, "now": w.now,
            "debrief": debrief(w), "others": self.others, "fairness": self.fair, "facts": [fact_dict(f) for f in w.facts],
            "messages": [message_dict(m, True) for m in w.messages], "clues": self.clues(),
            "variables": {k: {"value": v, "because": w.why.get(k)} for k, v in w.s.items() if isinstance(v, (str, int, bool, float))},
            "actions": [{"n": i, "at": show(a.t), "seat": a.seat, "verb": a.verb, "args": a.args} for i, a in enumerate(w.actions)],
            "outcomes": [{**self._outcome(o), "seat": o["seat"]} for o in w.outcomes], "cases": w.cases,
            "unanswered": [{**u, "at": show(u["t"]), "who": w._name(u["who"])} for u in w.unanswered],
            "promises": [{"to": w._name(p.to), "what": p.what, "by": show(p.by), "status": p.status} for p in w.promises],
            "team": team(w), "seats": self.seats, "verbs": list(MINUTES), "stances": STANCES, "people": sorted(p["name"] for p in self.week.PEOPLE.values()), "places": self.week.PLACES,
        }

    def clues(self):
        """Per situation: was it knowable from what the desk has actually been told, and since when."""
        w, out = self.session.world, {}
        for sid, sets in self.week.INSIGHT.items():
            done = [max(w.learned[c] for c in s) for s in sets if all(c in w.learned for c in s)]
            out[sid] = show(min(done)) if done else None
        return out

    def film(self):
        return film(self.session)

    def headings(self, seconds=1.0):
        """After every decision: where the week was going. A few at a time and outside the lock, so the desk never waits for it."""
        with self.lock:
            session, turns, actions = self.session, self.turns, list(self.session.world.actions)
        until = time.monotonic() + seconds
        while len(turns) <= len(actions) and time.monotonic() < until:
            n = len(turns)
            found = heading(session, actions[:n])
            if len(turns) == n:         # two windows may be asking at once
                turns.append(found)
        return {"of": len(actions) + 1, "turns": [{"t": actions[n - 1].t if n else None, "n": n, "harm": h} for n, h in enumerate(turns)]}

    def forecast(self):
        w = self.session.world
        f = self.session.replay(w.actions).world
        return {"debrief": debrief(f), "facts": [fact_dict(x) for x in f.facts if x.t > w.now], "messages": [message_dict(m, True) for m in f.messages if m.t > w.now]}

    def report(self):
        w = self.session.world
        end = self.session.replay(w.actions).world
        return page(self.week, [("The desk", end)], [] if w.now >= END else [f"The week is not over: it is {show(w.now)}. This is how it ends if nobody acts again."]).encode()

    def whatif(self, body):
        """The same week with some decisions removed and at most one added."""
        w, drop = self.session.world, set(body.get("drop") or [])
        kept = [a for i, a in enumerate(w.actions) if i not in drop]
        extra = body.get("add")
        if extra:
            a = Action(next_open(T(extra.pop("at", ""))), extra.pop("seat", self.seats[0]), extra.pop("verb", ""), extra)
            if a.verb not in MINUTES or a.seat not in self.seats:
                raise Refused("Unknown action or seat.")
            kept = sorted(kept + [a], key=lambda x: x.t)
        was, then = self.session.replay(w.actions).world, self.session.replay(kept).world
        old, new = {f.text for f in was.facts}, {f.text for f in then.facts}
        added = [o for o in then.outcomes if extra is not None and o["verb"] == a.verb and all(o["args"].get(k) == v for k, v in a.args.items())] if extra is not None else []
        return {"was": debrief(was), "then": debrief(then), "result": added[0]["text"] if added else None,
                "skipped": len(kept) - len(then.actions),
                "gone": [fact_dict(f) for f in was.facts if f.text not in new], "new": [fact_dict(f) for f in then.facts if f.text not in old]}


def _handler(route, page, allowed):
    class Handler(BaseHTTPRequestHandler):
        server_version, sys_version = "desk", ""

        def log_message(self, *a):
            pass

        def _send(self, code, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            for k, v in (("Content-Type", kind + "; charset=utf-8"), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                         ("Referrer-Policy", "no-referrer"), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def _go(self, method):
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if not allowed(self.headers, query):
                    return self._send(403, {"error": "No."})
                if method == "GET" and url.path == "/":
                    return self._send(200, (STATIC / page).read_bytes(), "text/html")
                body = {}
                if method == "POST":
                    size = int(self.headers.get("Content-Length") or 0)
                    if size > 100_000:
                        return self._send(413, {"error": "Too long."})
                    body = json.loads(self.rfile.read(size) or b"{}")
                    if not isinstance(body, dict):
                        raise ValueError
                found = route(method, url.path, query, body)
                if isinstance(found, bytes):
                    return self._send(200, found, "text/html")
                self._send(200, found) if found is not None else self._send(404, {"error": "Not found."})
            except Refused as e:
                self._send(400, {"error": str(e)})
            except (ValueError, TypeError):
                self._send(400, {"error": "That request made no sense."})
            except Exception as e:                      # the subject gets no detail, the owner's terminal does
                print(f"[{page}] {method} {url.path}: {e!r}", file=sys.stderr)
                self._send(500, {"error": "Something went wrong."})

        def do_GET(self):
            self._go("GET")

        def do_POST(self):
            self._go("POST")
    return Handler


def servers(game, desk=("127.0.0.1", 8700), control_port=8701, token=None):
    token = token or secrets.token_urlsafe(16)

    def desk_route(method, path, query, body):
        with game.lock:
            game.tick()
            if (method, path) == ("GET", "/api"):
                return game.help()
            if (method, path) == ("GET", "/api/news"):
                return game.news(query.get("seat", game.seats[0]))
            if (method, path) == ("GET", "/api/desk"):
                return game.desk(query.get("seat", game.seats[0]))
            if (method, path) == ("POST", "/api/act"):
                return game.act(body)

    def control_route(method, path, query, body):
        if (method, path) == ("GET", "/api/headings"):
            return game.headings()
        with game.lock:
            game.tick()
            if (method, path) == ("GET", "/api/state"):
                return game.owner()
            if (method, path) == ("GET", "/api/film"):
                return game.film()
            if (method, path) == ("GET", "/api/forecast"):
                return game.forecast()
            if (method, path) == ("GET", "/debrief"):
                return game.report()
            if (method, path) == ("POST", "/api/whatif"):
                return game.whatif(body)
            if (method, path) == ("POST", "/api/new"):
                dials = {k: max(0.0, min(4.0, float(v))) for k, v in (body.get("dials") or {}).items() if k in DISTORTIONS}
                truths = {k: v for k, v in (body.get("truths") or {}).items() if v in game.week.TRUTHS.get(k, ())}
                game.new(int(body.get("seed", 1)), dials, truths=truths)
                game.store()
                return {"ok": True}

    def owner_only(headers, query):
        return secrets.compare_digest((headers.get("X-Owner") or query.get("token") or "").encode(), token.encode())

    a = ThreadingHTTPServer(desk, _handler(desk_route, "desk.html", lambda h, q: True))
    b = ThreadingHTTPServer(("127.0.0.1", control_port), _handler(control_route, "control.html", owner_only))
    return a, b, token
