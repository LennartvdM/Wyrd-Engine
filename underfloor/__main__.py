"""python -m underfloor [serve|play|fair|report|beat|seat|exam|pack]"""
import argparse
import json
import sys
import threading
from pathlib import Path

from .engine import DISTORTIONS, Action, debrief, show, truths_of
from .fairness import check
from .players import PLAYERS, play
from .weeks import WEEKS


def _truths(text):
    out = dict(x.split("=", 1) for x in text.split(",") if "=" in x)
    if not out:
        raise argparse.ArgumentTypeError("use pairs such as cat=rats,van=abandoned")
    return out


def main():
    p = argparse.ArgumentParser(prog="underfloor", description=__doc__)
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("serve", help="open the desk and the control room (default)")
    s.add_argument("--host", default="127.0.0.1", help="address of the desk; use 0.0.0.0 to let subjects on other machines in")
    s.add_argument("--port", type=int, default=8700)
    s.add_argument("--control-port", type=int, default=8701)
    s.add_argument("--seats", default="desk", help="comma separated, e.g. ana,agent")
    s.add_argument("--patience", type=float, default=300, help="at a shared desk: seconds before somebody who does nothing counts as waiting")
    s.add_argument("--live", type=float, default=0, help="simulated minutes per real second; 0 means time moves only when the desk acts")
    s.add_argument("--save", help="write the run to this file after every action")
    s.add_argument("--load", help="continue a saved run")
    pl = sub.add_parser("play", help="run a reference player and print the debrief")
    pl.add_argument("player", choices=PLAYERS)
    f = sub.add_parser("fair", help="when each situation could first be understood, and by what route")
    for x in (s, pl, f):
        x.add_argument("--week", choices=WEEKS, default="tallow", help="which organisation: " + "; ".join(f"{k} is {w.TITLE.removesuffix(', front desk')}" for k, w in WEEKS.items()))
        x.add_argument("--seed", type=int, default=1)
        x.add_argument("--truths", type=_truths, default={}, metavar="cat=rats,...", help="fix what is really going on instead of leaving it to the seed: "
                       + "; ".join(f"{k}: {' or '.join(v)}" for w in WEEKS.values() for k, v in w.TRUTHS.items()))
        x.add_argument("--wickedness", type=float, default=1, help="every distortion dial at once, 0 to 4")
    r = sub.add_parser("report", help="a printable debrief of one saved run, or several of the same week side by side")
    r.add_argument("runs", nargs="+", type=Path, help="files written by --save")
    r.add_argument("--out", type=Path, default=Path("debrief.html"))
    b = sub.add_parser("beat", help="a week made by one law and nothing else: no names, no situations, no words")
    b.add_argument("--seed", type=int, default=11)
    b.add_argument("--people", type=int, default=100)
    b.add_argument("--out", type=Path, default=Path("beat.html"))
    b.add_argument("--against", type=Path, metavar="log.csv", help="hold the law against a real record of who handed something to whom: columns when,from,to. It is read here and goes nowhere")
    b.add_argument("--ask", action="store_true", help="a trial: what if people who know nobody for a thing asked those they know whom they would go to? Prints a table")
    b.add_argument("--stray", action="store_true", help="a trial: what if now and then something went to just anybody who has room? Prints a table")
    n = sub.add_parser("seat", help="sit at the desk of that week, person or agent")
    n.add_argument("--seed", type=int, default=9046)
    n.add_argument("--people", type=int, default=40, help="in 25 you can get to know everybody in a week, in 100 you cannot")
    n.add_argument("--day", type=int, default=2, choices=range(5), help="where the five working days begin. 0 is Monday: then the weekend comes when the work is done")
    n.add_argument("--clothes", default="housing", help="words over the same week: housing, school, a text file of your own with twelve lines, or none")
    n.add_argument("--host", default="127.0.0.1")
    n.add_argument("--port", type=int, default=8700)
    n.add_argument("--save", default="seat.json", help="the run, written after every action")
    n.add_argument("--two", action="store_true", help="a second one decides for themselves too, as one of the people, on the next port: two persons, two agents, or one of each")
    n.add_argument("--away", type=float, default=0, metavar="MIN", help="with --two: if one keeps the other waiting for so many minutes, the week goes on without them until they are back. Else it waits, for ever if need be")
    n.add_argument("--second", type=int, metavar="N", help="with --two: which number that is. Else the one who is handed most")
    n.add_argument("--after", type=Path, metavar="seat.json", help="the next week at the desk of a saved run, as it was left, with the note of whoever sat there")
    n.add_argument("--report", type=Path, metavar="seat.json", help="do not play: tell the owner what a saved run came to")
    n.add_argument("--what-if", action="store_true", help="with --report: also look for the single decision that made the difference (some ten seconds)")
    n.add_argument("--page", type=Path, metavar="owner.html", help="with --report: also as a page on which every hand-over and every break can be looked at")
    x = sub.add_parser("exam", help="five desks that together tell whether somebody understands anything or was lucky")
    x.add_argument("--desk", type=int, choices=range(1, 6), help="sit at this one of the five")
    x.add_argument("--people", type=int, choices=(40, 100), default=40, help="100: too many to get to know in a week. There a second week shows whether somebody uses what they know")
    x.add_argument("--who", default="somebody", help="a name for the subject, for the file")
    x.add_argument("--after", metavar="ANA", help="a second week at the desk as Ana left it in the exam: Ana again, or somebody else with Ana's note. script: a script sits the week before and leaves a plain list of whom it met")
    x.add_argument("--host", default="127.0.0.1")
    x.add_argument("--port", type=int, default=8700)
    x.add_argument("--judge", type=Path, nargs="+", metavar="exam-ana-1.json", help="do not play: what the saved desks of one subject come to")
    k = sub.add_parser("pack", help="build the tarball")
    k.add_argument("--out", default="dist")
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--") and argv[0] != "--help":
        argv = ["serve"] + argv
    a = p.parse_args(argv)
    saved = None
    if a.cmd == "serve" and a.load:
        saved = json.loads(Path(a.load).read_text())
    elif a.cmd == "report":
        try:
            saved = json.loads(a.runs[0].read_text())
        except (OSError, ValueError) as e:
            sys.exit(f"Could not make the debrief: {e}")
    week = WEEKS[(saved or {}).get("week", getattr(a, "week", "tallow") if not saved else "tallow")]
    if a.cmd in ("serve", "play", "fair") and any(v not in week.TRUTHS.get(k, ()) for k, v in a.truths.items()):
        p.error("--truths for this week: " + "; ".join(f"{k}: {' or '.join(v)}" for k, v in week.TRUTHS.items()))
    if a.cmd == "play" and a.player not in getattr(week, "PLAYERS", PLAYERS):
        p.error(f"this week has: {', '.join(week.PLAYERS)}")
    dials = {d: a.wickedness for d in DISTORTIONS} if a.cmd in ("serve", "play", "fair") else None

    if a.cmd == "beat" and a.against:
        from .life import against, read
        try:
            log = read(a.against)
        except (OSError, ValueError) as e:
            sys.exit(f"Could not read the record: {e}")
        print("Running places of the same size. This takes about a minute.", file=sys.stderr)
        print(against(log))
    elif a.cmd == "beat" and (a.ask or a.stray):
        from .ask import text, trial
        print("Running six places four times each. This takes a minute or two, longer with more people.", file=sys.stderr)
        for what in [x for x in ("ask", "stray") if getattr(a, x)]:
            print(text(trial(a.people, what=what), a.people, what))
    elif a.cmd == "beat":
        from .beat import page
        a.out.write_text(page(a.seed, a.people), encoding="utf-8")
        print(a.out)
    elif a.cmd == "exam" and a.judge:
        from .exam import judge
        print("Reading the weeks. For second weeks, and where somebody was told whom to go to, sixty blind weeks are sat for each: a few minutes.", file=sys.stderr)
        try:
            print(judge([json.loads(f.read_text()) for f in a.judge]))
        except (OSError, ValueError, KeyError) as e:
            sys.exit(str(e))
    elif a.cmd == "exam" and not a.desk:
        big = " --people 100" * (a.people == 100)
        print("Five desks, five working days each. The subject sits at all five, each once:\n"
              + "\n".join(f"  ./run exam{big} --desk {n} --who ana" for n in range(1, 6)) + f"\nThen:\n  ./run exam --judge exam{'100' * bool(big)}-ana-*.json"
              + ("\nWith 100 people nobody can know them all in a week. A second week shows whether they use what they know." if big else "\nThat is with 40 people. With 100 it is harder, and in a second week it shows whether they use what they know of people:\n  ./run exam --people 100")
              + f"\nA second week, at the desks as Ana left them. For Ana again, or for somebody else, who gets Ana's note:\n  ./run exam{big} --desk 1 --who ben --after ana\n  ./run exam --judge second{'100' * bool(big)}-ben-after-ana-*.json"
              + f"\nWithout anybody sitting a first week: a script does, and leaves a plain list of who is good with what. One week each, at the same mornings for everybody:\n  ./run exam{big} --desk 1 --who ben --after script")
    elif a.cmd in ("seat", "exam"):
        from . import seat
        if a.cmd == "exam":
            from .exam import DAY_ONE, DESKS
            a.seed, a.people, a.day, a.report, a.save = DESKS[a.people][a.desk - 1], a.people, DAY_ONE, None, f"exam{'100' * (a.people == 100)}-{a.who}-{a.desk}.json"
            a.clothes = ("housing", "school")[a.desk % 2]
            if a.after == "script" and not (first := Path(f"exam{'100' * (a.people == 100)}-script-{a.desk}.json")).exists():
                from .clothes import Clothes
                from .exam import prepared
                print("The script sits the week before, and leaves a list of whom it met.", file=sys.stderr)
                first.write_text(json.dumps(prepared(a.seed, a.people, Clothes(a.clothes, 23 * a.desk)), ensure_ascii=False))
            if a.after:
                a.after, a.save = Path(f"exam{'100' * (a.people == 100)}-{a.after}-{a.desk}.json"), f"second{'100' * (a.people == 100)}-{a.who}-after-{a.after}-{a.desk}.json"
            if Path(a.save).exists():
                sys.exit(f"{a.save} is there already. Each desk is sat once.")
        if a.report:
            from . import owner
            from .clothes import Clothes
            try:
                saved = json.loads(a.report.read_text())
                if "log" in saved:
                    from .table import again, text
                    print(text(again(saved)))
                    return
                wear = saved.get("clothes")
                found = None
                if a.what_if:
                    from .again import what_if
                    print("Running the week again and again, with one thing done differently. This takes a while.", file=sys.stderr)
                    found = what_if(saved)
                d = owner.debrief(saved, Clothes(*wear) if wear else None, found)
            except (OSError, ValueError, KeyError) as e:
                sys.exit(f"Could not read the week: {e}")
            print(owner.text(d))
            if a.page:
                a.page.write_text(owner.page(d), encoding="utf-8")
                print(f"\n{a.page}  (everything that truly happened: not for the subject)")
        else:
            from .clothes import Clothes
            try:
                after = json.loads(a.after.read_text()) if a.after else None
                wear = after.get("clothes", ["none", 0]) if after else [a.clothes, 23 * a.desk if a.cmd == "exam" else 0]      # the same people as before
                clothes = None if wear[0] == "none" else Clothes(*wear)
            except (OSError, ValueError) as e:
                p.error(str(e))
            if after:
                a.seed, a.people, a.day = after["seed"], after["people"], after.get("day", 0)
                if Path(a.save).resolve() == a.after.resolve():
                    p.error("--save would write over the week before. Give it another name.")
            if a.cmd == "seat" and a.two:
                from .table import serve
                if a.after:
                    p.error("--two begins a week of its own. It cannot go on from a saved one yet.")
                if a.second is not None and not 1 <= a.second < a.people:
                    p.error(f"--second: 1 to {a.people - 1}.")
                import threading
                t, doors = serve(a.seed, a.people, a.port, a.save, a.host, a.day, clothes, a.second, a.away)
                threading.Thread(target=doors[1].serve_forever, daemon=True).start()
                print(f"The desk:   http://{a.host}:{a.port}/   (agents: /api)\nNumber {t.second}: http://{a.host}:{a.port + 1}/   (agents: /api)\nTime goes on when both have said what they do{f', or after {a.away:g} minutes without one of them' if a.away else ''}. Saved in {a.save}. Ctrl-C to stop.", flush=True)
                try:
                    doors[0].serve_forever()
                except KeyboardInterrupt:
                    pass
                return
            try:
                http = seat.serve(a.seed, a.people, a.port, a.save, a.host, a.day, clothes, after)
            except ValueError as e:
                p.error(str(e))
            print(f"The desk: http://{a.host}:{a.port}/   (agents: /api)\nSaved in {a.save}. Ctrl-C to stop.", flush=True)
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass
    elif a.cmd == "pack":
        from .pack import build
        print(build(Path(a.out)))
    elif a.cmd == "report":
        from .report import from_files
        try:
            a.out.write_text(from_files(week, [(x.stem, json.loads(x.read_text())) for x in a.runs]), encoding="utf-8")
        except (OSError, ValueError, KeyError) as e:
            sys.exit(f"Could not make the debrief: {e}")
        print(f"{a.out}  (it contains the answers: not for the subject)")
    elif a.cmd == "play":
        w = play(a.player, week, a.seed, dials, a.truths).world
        d = debrief(w)
        print(f"{a.player}, seed {a.seed}: harm {d['harm']}, spent {d['spent']}  ({', '.join(f'{k}={v}' for k, v in w.truths.items())})")
        for r in d["situations"]:
            print(f"  {r['harm']:>2}  {r['title']:<28} {r['state']}")
    elif a.cmd == "fair":
        for sid, r in check(week, a.seed, dials, a.truths).items():
            print(f"{'ok  ' if r['fair'] else 'FAIL'} {sid:<8} knowable {r['from']}, worst moment {r['worst']}, {r['office_hours_left']} office hours between")
            for step in r["route"]:
                print(f"        {step}")
    else:
        from .server import Game, servers
        seats = saved["seats"] if saved else [x.strip() for x in a.seats.split(",") if x.strip()]
        game = Game(week, a.seed, dials, seats, a.live, a.save or a.load, a.truths, a.patience)
        if saved:
            game.new(saved["seed"], saved["dials"], [Action(**x) for x in saved["actions"]], truths_of(week, saved))
        desk, control, token = servers(game, (a.host, a.port), a.control_port)
        threading.Thread(target=desk.serve_forever, daemon=True).start()
        print(f"Desk          http://{a.host}:{a.port}/        give this to the subject (agents: /api)")
        print(f"Control room  http://127.0.0.1:{a.control_port}/?token={token}")
        print(f"{show(game.session.world.now)}, seed {game.session.world.seed}. Ctrl-C to stop.", flush=True)
        try:
            control.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
