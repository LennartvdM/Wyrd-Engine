"""What the owner sees of a week at the desk: everything. What each thing truly was, whom it truly fitted, where it went, and why it
broke. Nothing here is a guess or an opinion: the week is run again from the saved actions, and the law is asked.

Aim is the share of the other people whom a thing fits less than the one who got it. Whoever gives things to just anybody gets a
half, whatever happens next, so there is hardly any luck in it. How full everybody was says what it all came to."""
import json
import math
import re
from collections import Counter
from pathlib import Path

from .beat import DAY, STEP
from .seat import OPEN, SHUT, Seat, beside, blindly, breaks, finish, fit, heavy, place, root, tale, when

SPREAD = .353                       # of one blind hand-over. A blind week lies within twice this, by the root of how many there were, from a half
WELL = .8


def debrief(saved, clothes=None, again=None):
    """again: what `again.what_if` found, to be put into words."""
    base, note = place(saved)
    day, n = saved.get("day", 0), saved["people"]
    s = Seat(saved["seed"], n, saved["actions"], base, day, note)
    at = lambda t: when(t + STEP)           # an event is noticed when its step is over
    over = s.w.now >= s.end
    w, start = finish(s), s.start
    ways = w.ways
    who = (lambda c: "the desk" if c == 0 else clothes.who(c).split(" (")[0] if n <= clothes.unique else clothes.who(c)) if clothes else lambda c: "the desk" if c == 0 else f"number {c}"

    def thing(i, way=0, point=None):
        point = round(way % math.tau / math.tau * 24) % 24 / 2 if point is None else point
        return clothes.thing(i, point) if clothes else f"something that points to {point:g}"

    past = {}
    for k, e in enumerate(w.events):
        past.setdefault(e[2], []).append(k)
    hands = []
    for h in s.aims:
        end = next((w.events[k] for k in past[h["thing"]] if w.events[k][0] >= h["t"] and w.events[k][1] in ("done", "break")), None)
        hands.append({"t": h["t"] - start, "when": when(h["t"]), "what": thing(h["thing"], h["way"]), "told": thing(h["thing"], point=h["told"]), "weight": round(100 * h["weight"] / w.c[0].holds, 1), "to": who(h["to"]), "aim": h["aim"],
                      "met": h["to"] in h["known"], "best": (lambda b: {"who": who(b[1]), "aim": b[0]} if b else None)(max(((fit(w, h["way"], c), c) for c in h["known"]), default=None)),
                      "end": end and end[1], "ended": end and at(end[0]), "with": end and who(end[4] if end[1] == "break" else end[3])})
    def off(i):
        """What a piece broke off, and with whom."""
        c = w.all[i].cause
        if c is None:
            return None
        j = [j for j in past[c] if w.events[j][1] == "break" and w.events[j][0] <= w.events[past[i][0]][0]][-1]
        return {"what": thing(c, ways[j]), "with": who(w.events[j][4]), "when": at(w.events[j][0])}

    broke = []
    for k, e in enumerate(w.events):
        if e[1] != "break" or not start + OPEN <= e[0] < start + 7 * DAY:
            continue
        chain = []
        for j in past[e[2]]:
            f = w.events[j]
            if j >= k:
                break
            chain = chain + [(f, fit(w, ways[j], f[4]) if f[4] else None)] if f[1] == "pass" else []
        gave = [(f, a) for f, a in chain if f[3] == 0 and f[0] >= start + OPEN]
        had = [f for f, _ in chain if f[4] == 0] or w.all[e[2]].home == 0
        why = "kept" if e[4] == 0 else "piece" if not gave and not had and w.all[e[2]].cause is not None else "never" if not gave and not had else "before" if not gave else "well" if gave[-1][1] is not None and gave[-1][1] >= WELL else "ill"
        broke.append({"t": e[0] - start, "when": at(e[0]), "what": thing(e[2], ways[k]), "with": who(e[4]), "home": who(w.all[e[2]].home), "why": why, "off": off(e[2]),
                      "away": not OPEN <= e[0] % DAY < SHUT or e[0] // DAY % 7 > 4, "days": round(math.log(50) / w.all[e[2]].pace, 1) if w.all[e[2]].pace > 0 else None,
                      "way": [{"when": at(f[0]), "from": who(f[3]), "to": who(f[4]), "aim": a} for f, a in chain]})
    side, luck = beside(saved["seed"], n, day, base), blindly(saved["seed"], n, day, base)
    story = tale(w, start, s.taken)
    title = [x.replace("x1.", "").replace("X1.", "").strip() for x in story[1]]
    if clothes:
        title = [clothes.text(x, s) for x in title]
    title = [re.sub(r"\byou\b", "the desk", re.sub(r"\bYou\b", "The desk", x)).replace("the one who sat here before the desk", "the one before").replace("before the desk came", "before this week") for x in title]
    if title:
        title[0] = (lambda x: x[0].upper() + x[1:])(thing(story[0], w.all[story[0]].first)) + ". " + title[0]
    aims = [h["aim"] for h in hands]
    turns = again and [{"when": m["when"], "what": thing(m["thing"], m["way"]), "gave": m["gave"] and who(m["gave"]), "aim": m["fits"], "best": [who(c) for c in m["best"]],
                        "others": sorted(m["others"]), "nothing": sorted(m["nothing"])} for m in again["moments"]]
    return {"turns": turns, "looked_at": again and again["looked_at"], "title": clothes.title if clothes else "", "day": day, "hands": hands, "broke": broke, "aim": sum(aims) / len(aims) if aims else None, "blind": 2 * SPREAD / math.sqrt(len(aims)) if aims else None,
            "full": heavy(w, start), "nobody": side["nobody"], "habit": side["ordinary habit"], "random": (luck[0], luck[2]), "luck": luck[1], "did": dict(Counter(a["do"] for a in saved["actions"])), "met": len(s.known), "people": n - 1,
            "story": title, "note": s.note, "over": over, "roots": len({root(w, e[2]).id for e in breaks(w, start)})}


WHY = {"kept": "on the desk itself", "ill": "given by the desk to somebody it did not fit well", "well": "given by the desk to somebody it did fit, and it broke all the same",
       "piece": "a piece of something else that broke, and never came to the desk", "never": "it never came to the desk", "before": "it had been at the desk before this week"}


def verdict(d):
    if d["aim"] is None:
        return "Nothing was handed to anybody."
    if len(d["hands"]) < 10:
        return f"Only {len(d['hands'])} hand-overs: too few to say how well they were aimed."
    a, b = 100 * d["aim"], 100 * d["blind"]
    return (f"Each hand-over fitted better than {a:.0f} of 100 other people would have, on average over {len(d['hands'])}. Giving things to just anybody comes to between {50 - b:.0f} and {50 + b:.0f}. "
            + ("So this was not luck." if a > 50 + b else "So this cannot be told from giving things to just anybody."))


def span(x):
    return f"{min(x)}" if min(x) == max(x) else f"{min(x)} to {max(x)}"


def turned(d):
    """In sentences: the single decisions that made a difference."""
    if d["turns"] is None:
        return []
    if not d["turns"]:
        return [f"None that can be told from chance, of the {d['looked_at']} moments looked at. That does not mean there was none."]
    said = []
    for m in d["turns"]:
        did = f"the desk gave {m['what']} to {m['gave']}, who fits it better than {100 * m['aim']:.0f} of 100" if m["gave"] else f"the desk still had {m['what']}, and left it there"
        said.append(f"{m['when']}: {did}. Had it gone to {', '.join(m['best'][:-1])} or {m['best'][-1]}, {span(m['others'])} things would have broken instead of {len(d['broke'])}. Small changes that mean nothing come to {span(m['nothing'])}.")
    return said


def text(d):
    why = Counter(b["why"] for b in d["broke"])
    lines = [f"How full everybody was: {d['full']}%.  The same week with nobody: {d['nobody'][0]}%, with ordinary habit: {d['habit'][0]}%, giving everything to just anybody: {d['random'][0]}%.",
             f"Luck alone makes one such week differ from the next by about {d['luck']}.", "How well it was aimed: " + verdict(d), "",
             f"What broke: {len(d['broke'])}, and in those other weeks {d['nobody'][1]}, {d['habit'][1]} and {d['random'][1]}. That is mostly luck."] + [f"  {why[k]:3} {v}" for k, v in WHY.items() if why[k]]
    lines += [f"  {sum(b['away'] for b in d['broke'])} of them at night or in the weekend", "",
              "What they did:  " + ", ".join(f"{a} {n}x" for a, n in sorted(d["did"].items(), key=lambda x: -x[1])) + f". Met {d['met']} of {d['people']}.", "", "What did most harm:"]
    lines += ["  " + x for x in d["story"]]
    return "\n".join(lines + (["", "The decision that made the difference:"] + ["  " + x for x in turned(d)] if d["turns"] is not None else []))


def page(d):
    data = json.dumps({**d, "verdict": verdict(d), "turned": turned(d), "whys": WHY}).replace("<", "\\u003c")
    return (Path(__file__).parent / "static" / "owner.html").read_text(encoding="utf-8").replace("/*DATA*/null", data)
