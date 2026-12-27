"""The whole week as the owner may see it: every place, what is really going on there, and whether the desk knows.

One replay to Friday, looked at every quarter of an hour. Looking changes nothing: the engine moves in smaller steps
to the same events. Past the present it shows what follows if nobody acts again, exactly as the forecast does."""
from .engine import END, T, debrief, show

START, STEP = T("Mon 08:30"), 15


def _steps(harms):
    return [[h["t"], h["points"]] for h in harms]


def _where(week, who):
    """The place somebody belongs to: their flat, or the house they are at home in."""
    return week.PEOPLE.get(who, {}).get("flat") or getattr(week, "HOME", {}).get(who)


def _whose(week, h):
    """The situation some harm belongs to. A broken promise belongs to none of them, so it goes to whoever was waiting."""
    return h["situation"] if h["situation"] in week.SITUATIONS else "promise:" + (_where(week, h["who"]) or "")


def film(session):
    now, week = session.world.now, session.week
    states, away, cold = {k: [] for k in week.SITUATIONS}, {}, []
    lives = {pid: _where(week, pid) for pid in week.PEOPLE if _where(week, pid)}

    def note(line, t, value):
        if not line or line[-1][1] != value:
            line.append([t, value])

    def look(w):
        for sid, sit in week.SITUATIONS.items():
            note(states[sid], w.now, sit["state"](w))
        for pid in lives:
            note(away.setdefault(pid, []), w.now, bool(w.s.get("away:" + pid) or w.s.get("hospital") == pid))
        note(cold, w.now, getattr(week, "COLD", lambda w: False)(w))

    w = session.replay(session.world.actions, each=look).world
    names = {p["name"]: pid for pid, p in week.PEOPLE.items()}
    truth = {s["id"]: s["truth"] for s in debrief(w)["situations"]}
    out = []
    for sid, sit in week.SITUATIONS.items():
        sets = week.INSIGHT.get(sid, [])
        known = [max(w.learned[c] for c in s) for s in sets if all(c in w.learned for c in s)]
        out.append({"id": sid, "title": sit["title"], "truth": truth[sid], "where": week.WHERE[sid], "states": states[sid],
                    "harm": _steps(h for h in w.harms if _whose(week, h) == sid),
                    "known": min(known) if known else None, "puzzle": bool(sets)})
    for sid in sorted({_whose(week, h) for h in w.harms} - set(week.SITUATIONS)):
        mine = [h for h in w.harms if _whose(week, h) == sid]
        out.append({"id": sid, "title": "A promise", "truth": " ".join(w.facts[int(h["fact"][1:]) - 1].text for h in mine), "where": sid[8:], "states": [[START, "a promise is out"], [mine[0]["t"], "a broken promise"]],
                    "harm": _steps(mine), "known": None, "puzzle": False})
    touched = []
    for t, verb, target, _, text in w.contacts:
        place = target if target in week.PLACES else lives.get(target if target in week.PEOPLE else names.get(target))
        touched.append({"t": t, "where": place, "text": f"{verb} {week.PEOPLE.get(target, {}).get('name', target)}: {text}" if text else f"{verb} {week.PEOPLE.get(target, {}).get('name', target)}"})
    return {"start": START, "end": END, "now": now, "step": STEP, "places": week.PLACES, "situations": out, "cold": cold,
            "people": [{"name": week.PEOPLE[pid]["name"], "where": lives[pid], "away": away[pid]} for pid in lives],
            "facts": [{"id": f.id, "t": f.t, "when": f.label or show(f.t), "situation": f.situation, "text": f.text, "kind": f.kind, "because": f.because} for f in w.facts if f.situation in week.SITUATIONS or f.situation == "promises"],
            "messages": [{"t": m.t, "situation": m.situation, "from": m.from_label, "text": m.text} for m in w.messages if m.situation in week.SITUATIONS],
            "did": touched, "harm": _steps(w.harms)}


def heading(session, actions):
    """What the week would have cost had nobody done anything more after these: harm still to come and done, by situation."""
    out = {}
    for h in session.replay(actions).world.harms:
        out.setdefault(_whose(session.week, h), []).append([h["t"], h["points"]])
    return out
