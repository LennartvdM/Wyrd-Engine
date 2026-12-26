"""Is the week fair? For every situation: which clues give it away, how soon someone at the desk
could have had them, by what route, and whether that is before the damage is done.
Worked out on the week nobody touches, after its messages have been distorted."""
from .engine import CLOSE, DAY, END, MINUTES, OPEN, Part, World, next_open, show, stream

STEP = 10


def check(week, seed=1, dials=None, truths=None):
    w = World(week, seed, dials, truths)
    could = {c.id: [] for c in week.CLUES}
    for t in range(OPEN, END, STEP):
        if t != next_open(t):
            continue
        w.advance(t)
        for c in week.CLUES:
            kind, _, who = c.source.partition(":")
            if (not c.when or c.when(w)) and (kind != "person" or w.reachable(who, t)):
                could[c.id].append(t)
    w.advance(END)

    best = {}                                    # clue -> (time, how, the clue that led here)
    for m in w.messages:
        for c in [f"from:{m.sender}"] + m.clues:
            t = next_open(m.t)
            if t < END and (c not in best or t < best[c][0]):
                best[c] = (t, f"read {m.id} from {w._name(m.sender)}", None)
    changed = True
    while changed:
        changed = False
        for c in week.CLUES:
            leads = [(best[x][0], x) for x in c.lead if x in best]
            if not leads:
                continue
            start, lead = min(leads)
            t = next((t for t in could[c.id] if t >= start), None)
            if t is None:
                continue
            kind, _, who = c.source.partition(":")
            asks = _asks(w, who, c) if kind == "person" else 1
            if not asks:
                continue
            took, how = {"person": (MINUTES["call"] * asks, f"ask {week.PEOPLE.get(who, {}).get('name', who)}" + (f" ({asks} times)" if asks > 1 else "")),
                         "place": (MINUTES["visit"], f"go and look at {who}"),
                         "record": (MINUTES["lookup"], f"look up {who}")}[kind]
            if c.id not in best or t + took < best[c.id][0]:
                best[c.id] = (t + took, how, lead)
                changed = True

    out = {}
    for sid, sets in week.INSIGHT.items():
        ways = [(max(best[c][0] for c in s), s) for s in sets if all(c in best for c in s)]
        harms = [h for h in w.harms if h["situation"] == sid]
        worst = max(harms, key=lambda h: h["points"])["t"] if harms else END
        if not ways:
            out[sid] = {"fair": False, "from": None, "route": [], "worst": show(worst), "office_hours_left": 0}
            continue
        t, chosen = min(ways)
        left = office_minutes(t, worst)
        out[sid] = {"fair": left >= 120, "from": show(t), "route": _route(best, chosen), "worst": show(worst),
                    "office_hours_left": round(left / 60, 1), "ways": len(ways)}
    return out


def _asks(w, who, c, limit=6):
    """How often you must ask before the answer is a clear one: people can be vague."""
    part = Part("answer", c.text, c.vague, clue=c.id, vital=not c.vague)
    for n in range(1, limit + 1):
        text, _, _ = w._bend(stream(w.seed, "call", who, n), [part])
        if text == c.text:
            return n
    return None


def office_minutes(a, b):
    return sum(max(0, min(b, d * DAY + CLOSE) - max(a, d * DAY + OPEN)) for d in range(5))


def _route(best, clues):
    steps = {}
    todo = list(clues)
    while todo:
        c = todo.pop()
        t, how, lead = best[c]
        steps[how] = min(t, steps.get(how, t))
        if lead:
            todo.append(lead)
    return [f"{show(t)} {how}" for how, t in sorted(steps.items(), key=lambda x: x[1])]
