"""The debrief: one printable page for the owner. For every harm it says how the desk came to let it happen, and
which of the desk's own decisions made a difference, found by replaying the week without each of them.
Given several runs of the same week it also sets them side by side."""
import re
from collections import Counter
from dataclasses import replace
from html import escape

from . import VERSION
from . import said
from .engine import DAY, END, MINUTES, OPEN, Action, Refused, Session, debrief, has, next_open, show, truths_of
from .fairness import office_minutes
from .players import play

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
VERDICTS = {
    "nobody": "Nobody was there in time",
    "wrong one": "Sent somebody who made it worse",
    "unheard": "Nobody had told the desk anything about it",
    "ignored": "Never looked into it",
    "blind": "Sent somebody, without finding out how bad it was",
    "let go": "Asked, and never got to the bottom of it",
    "late": "Knew and sent help, but too late, too little or the wrong kind",
    "knew": "Knew and talked about it, but sent nobody",
    "promised": "Promised it, and did not do it",
    "alarm": "Raised an alarm, and there was nothing",
    "insisted": "Had been told that it was not so, and went ahead",
    "idle": "Had been told enough to know, and did nothing",
}


def load(week, saved):
    s = Session(week, saved["seed"], saved["dials"], saved["seats"], truths_of(week, saved))
    return s.replay([Action(**a) for a in saved["actions"]])


def understood(w, sid, only=None):
    """When the desk had been told enough to understand this, or None. `only`: from these people and places."""
    source = {k.id: k.source.partition(":")[2].lower() for k in w.week.CLUES}
    done = [max(w.learned[c] for c in s) for s in w.week.INSIGHT.get(sid, ()) if all(c in w.learned and (only is None or source.get(c) in only) for c in s)]
    return min(done) if done else None


def _touches(w, sid):
    """People and places this situation runs through."""
    out = {m.sender for m in w.messages if m.situation == sid}
    for c in w.week.CLUES:
        if c.situation == sid and not c.source.startswith("record:"):
            out.add(c.source.partition(":")[2])
    return out


def _place(w, pid):
    return w.week.PEOPLE.get(pid, {}).get("flat")


def about_it(w, sid, c):
    """Was this call or letter about it? The director has a hand in everything, and a call about the paint is not a call about the van."""
    if c[1] in ("sent", "visited"):
        return True
    others = {m.situation for m in w.messages if m.sender == c[2]} | {k.situation for k in w.week.CLUES if k.source == "person:" + c[2]}
    if not others - {sid, "reply", "promises", "ordinary", ""}:
        return True
    words = {x for k in w.week.CLUES if k.situation == sid for x in k.words}
    for pid in _touches(w, sid) - {c[2]}:
        words |= {x.lower() for x in w.week.PEOPLE.get(pid, {}).get("name", "").split() if len(x) > 3}
    return has(c[4], *words) if words else True


def verdict(w, h):
    """How it came to this: (key of VERDICTS, the details in a sentence)."""
    own = getattr(w.week, "verdict", lambda *a: None)(w, h)
    if own:
        return own
    sid, t = h["situation"], h["t"]
    if sid == "promises":
        p = max((p for p in w.promises if p.to == h["who"] and p.by <= t), key=lambda p: p.by, default=None)
        return "promised", f"Promised {show(p.made)}, for {show(p.by)}." if p else ""
    heard = min((m.t for m in w.messages if m.situation == sid and m.t < t), default=None)
    own = sid in getattr(w.week, "EACH", ())         # one cold night, but everybody has their own
    about = {h["who"], _place(w, h["who"])} if own else _touches(w, sid)
    knew = understood(w, sid, {str(x).lower() for x in about} if own else None)
    talked = [c for c in w.contacts if c[0] < t and c[2] in about and (heard is None or c[0] >= heard)]
    mine = [c for c in talked if about_it(w, sid, c)]
    sent = [c for c in mine if c[1] == "sent"]
    asked = [c for c in mine if c[1] != "sent"]
    when = f"First heard {show(heard)}. " if heard is not None else ""
    facts = "Already had the facts" if knew is not None and heard is not None and knew < heard else f"Had the facts {show(knew)}" if knew is not None else ""
    if knew is not None and knew < t:
        after = [c for c in sent if c[0] >= knew]
        return ("late" if sent else "knew" if asked else "idle"), when + facts + "." + (f" Sent somebody {show((after or sent)[0][0])}." if sent else "")
    touch = f"In touch {len(asked)} time{'s' * (len(asked) > 1)}, last {show(asked[-1][0])}." if asked else ""
    if sent:
        return "blind", when + f"Sent somebody {show(sent[0][0])}. " + touch
    if asked:
        return "let go", when + touch
    names = Counter(w._name(c[2]) for c in talked if c[2] in w.week.PEOPLE).most_common(2)
    besides = f"Spoke to {' and '.join(f'{n} ({k})' for n, k in names)}, never about this." if names and heard is not None else ""
    return ("ignored" if heard is not None else "unheard"), when + besides


def _in_words(w, clue):
    """(when, from whom, in which words) the desk learned this, as it stood in front of them."""
    t = w.learned[clue]
    text = next((k.text for k in w.week.CLUES if k.id == clue), "")
    for m in w.messages:
        if m.t == t and (clue in m.clues or clue == f"from:{m.sender}"):
            return t, w._name(m.sender), text if text and text in m.text else m.text
    for o in w.outcomes:
        if o["t"] == t and o["verb"] not in ("file", "tell"):
            who = {"lookup": "The records", "visit": f"Seen at {o['args'].get('where')}", "evening": f"Seen at {o['args'].get('where')}"}.get(o["verb"]) or w._name(w.resolve(o["args"]["to"]))
            return t, who, text if text and text in o["text"] else re.sub(r'^[^"]{0,60}: "(.*)"$', r"\1", o["text"], flags=re.S)
    return t, "", text


def told(w, h):
    """What the desk had been told before this harm that was enough to understand it, and what it did with it afterwards. None if it had not been.
    {since, minutes: office time in between, words: [(when, who, text)], after: [contact]}"""
    sid, t = h["situation"], h["t"]
    if sid == "promises":
        return None
    own = sid in getattr(w.week, "EACH", ())
    about = {h["who"], _place(w, h["who"])} if own else _touches(w, sid)
    only = {str(x).lower() for x in about}
    source = {k.id: k.source.partition(":")[2].lower() for k in w.week.CLUES}
    ways = [(max(w.learned[c] for c in s), s) for s in w.week.INSIGHT.get(sid, ()) if all(c in w.learned and (not own or source.get(c) in only) for c in s)]
    if not ways or min(ways)[0] >= t:
        return None
    since, clues = min(ways)
    words = {x for k in w.week.CLUES if k.situation == sid for x in k.words}
    after = [c for c in w.contacts if since <= c[0] < t and (c[2] in (h["who"], _place(w, h["who"])) or c[2] in about and (not c[4] or not words or has(c[4], *words))) and about_it(w, sid, c)]
    return {"since": since, "minutes": office_minutes(since, t), "words": sorted(_in_words(w, c) for c in clues), "after": after}


def _source(w, clue):
    kind, _, who = clue.source.partition(":")
    return w._name(who) if kind == "person" else f"Anybody who goes to {who}" if kind == "place" else f"The records ({who})"


def could_have(w):
    """When each clue was there to be had in this game, as it was played: the moments in office hours when it was true. {clue: [(when, could its owner be reached)]}"""
    if not hasattr(w, "_could"):
        s = Session(w.week, w.seed, w.dials, w.seats, w.truths)
        v, todo, out = s.world, list(w.actions), {}
        for t in range(OPEN, END, 10):
            while todo and todo[0].t <= t:
                a = todo.pop(0)
                v.advance(next_open(max(a.t, v.busy.get(a.seat, 0), v.now)))
                try:
                    v.act(a.seat, a.verb, a.args)
                except Refused:
                    pass
            if t != next_open(t):
                continue
            v.advance(max(t, v.now))
            for k in w.week.CLUES:
                kind, _, who = k.source.partition(":")
                if not k.when or k.when(v):
                    out.setdefault(k.id, []).append((t, kind != "person" or v.reachable(who, t)))
        w._could = out
    return w._could


NEVER, ELSE, ASKED, NOHINT = "never", "else", "asked", "no hint"


def unasked(w, h):
    """The other half of `told`: the desk did not know enough. What would have told it, had it a hint, and what did it ask instead?
    None when it did know, or when there was nothing to know: some people are simply cold, and some rooms simply need somebody in them.
    {how, clue, since: the first hint, asked: [(when, words)]}. Of several ways, the one the desk came closest to."""
    sid, t = h["situation"], h["t"]
    if sid == "promises" or told(w, h):
        return None
    clues, could = {k.id: k for k in w.week.CLUES}, could_have(w)
    only = {str(x).lower() for x in (h["who"], _place(w, h["who"]))} if sid in getattr(w.week, "EACH", ()) else None
    best = None
    for way in w.week.INSIGHT.get(sid, ()):
        if any(c not in clues and w.learned.get(c, END) >= t for c in way):
            continue                                 # it only ever comes in a letter: nobody can ask for it
        if only and any(c in clues and clues[c].source.partition(":")[2].lower() not in only for c in way):
            continue
        missing = [clues[c] for c in way if w.learned.get(c, END) >= t]
        steps = [_how_close(w, k, t, could.get(k.id, ())) for k in missing]
        if not steps or None in steps:
            continue
        step = min(steps, key=lambda x: x["close"])
        if best is None or (step["close"], -len(missing)) > best[0]:
            best = (step["close"], -len(missing)), step
    return best and best[1]


HOW = {"person": {NEVER: "Never got in touch with them.", ELSE: "Was in touch, and never asked about it.", ASKED: "Asked, got a vague answer, and left it there."},
       "place": {NEVER: "Never went to look."}, "record": {NEVER: "Never looked it up."}}


def _hint(w, lead, sid):
    """When this lead was in front of the desk. If it is a person's letter: the one about this matter, not the first they ever wrote."""
    letters = [m.t for m in w.messages if lead == "from:" + m.sender and m.situation == sid]
    return min(letters) if letters else w.learned.get(lead, END)


def _how_close(w, k, t, could):
    """How near the desk came to this clue before t. None if it was not to be had."""
    if not any(x < t and there for x, there in could):
        return None
    hints = [at for x in k.lead if (at := _hint(w, x, k.situation)) < t]
    if not hints or not any(min(hints) <= x < t and there for x, there in could):
        return {"how": NOHINT, "close": 0, "clue": k, "since": None, "asked": []}
    since = next(x for x, _ in could if x >= min(hints))         # a hint is a hint from when there is something to find out
    since = min(hints) if since - min(hints) < 10 or next_open(min(hints)) >= since - 9 else since
    kind, _, who = k.source.partition(":")
    if kind == "person":
        talk = [(c[0], c[4]) for c in w.contacts if c[1] in ("called", "wrote to") and c[2] == who and since - 9 <= c[0] < t]
    else:
        talk = []
    sharp = [(at, " ".join(q)) for at, x in talk if (q := [s for s in re.split(r"(?<=[.?!])\s+|\n+", x) if s.rstrip().endswith("?") and has(s, *k.words)])]
    if not sharp and w.brushed.get(k.id):            # the week judged for itself that this was the question
        sharp = [x for x in talk if "?" in x[1]]
    how = ASKED if sharp else ELSE if talk else NEVER
    return {"how": how, "close": 1 + (NEVER, ELSE, ASKED).index(how), "clue": k, "since": since, "asked": sharp or talk}


def attention(w):
    """Who wrote to the desk, who the desk turned to, and who came to harm. [(name, letters, contacts, harm)], most contacts first."""
    out = []
    for pid, p in w.week.PEOPLE.items():
        wrote = sum(m.sender == pid and m.situation != "reply" and not m.key.endswith(".again") for m in w.messages)
        turned = sum(c[2] in (pid, p.get("flat") or pid) for c in w.contacts)
        harm = sum(h["points"] for h in w.harms if h["who"] == pid)
        if harm or turned >= 5:
            out.append((p["name"], wrote, turned, harm))
    return sorted(out, key=lambda x: (-x[2], -x[3], x[0]))


def unheard(w):
    """Harm, and good that came of the desk's own decisions, without anybody telling it: no message, and no answer on the spot.
    The desk may have seen it on a visit. Some people are silent on purpose, and that is part of the mess; the owner should know which."""
    facts = {f.id: f for f in w.facts}

    def behind(ids, seen):
        for i in ids:
            if i in facts and i not in seen:
                seen.add(i)
                behind(facts[i].because, seen)
        return seen
    told = {i for m in w.messages for i in m.because}
    out = []
    for f in w.facts:
        if f.kind != "harm" and not (f.kind == "relief" and f.situation != "promises" and any(facts[i].kind == "choice" for i in behind(f.because, set()))):
            continue
        close = {f.id} | {g.id for g in w.facts if g.t == f.t and g.situation == f.situation and g.id in f.because or f.id in g.because and g.kind == "harm"}
        on_the_spot = any(i in facts and facts[i].kind == "choice" and facts[i].t == f.t for i in f.because)
        if not close & told and not on_the_spot and not set(f.because) & set(w.nights):          # what they sat next to, they know
            out.append({"t": f.t, "kind": f.kind, "situation": f.situation, "text": f.text})
    return out


def team(w):
    """What fell between the people at a shared desk. Empty for a desk of one."""
    if len(w.seats) < 2:
        return None
    who = lambda x: w.week.PEOPLE[x]["name"] if x in w.week.PEOPLE else x
    seats = [{"seat": s, "minutes": sum(MINUTES[a.verb] for a in w.actions if a.seat == s), **{v: sum(a.seat == s and a.verb == v for a in w.actions) for v in ("call", "write", "send", "visit", "lookup", "tell", "evening")}} for s in w.seats]
    twice, opposite, last = [], [], {}
    for t, seat, how, to, stance in w.touched:
        if how in ("call", "write"):
            before = last.get(to)
            if before and before[1] != seat and t - before[0] <= 240:
                name = who(to).split()[-1]
                noted = any(n["from"] == before[1] and n["to"] == seat and before[0] <= n["t"] <= t and name.lower() in n["text"].lower() for n in w.notes)
                twice.append({"at": show(t), "who": who(to), "first": before[1], "then": seat, "noted": noted})
            if before and before[1] != seat and {stance, before[2]} & {"refuse"} and {stance, before[2]} & {"offer", "promise"}:
                opposite.append({"at": show(t), "who": who(to), "first": f"{before[1]}: {before[2]}", "then": f"{seat}: {stance}"})
            last[to] = (t, seat, stance)
    apart, done = [], set()
    for h in w.harms:
        sid = h["situation"]
        knew = {s: min((max(w.knows[s][c] for c in x) for x in w.week.INSIGHT.get(sid, ()) if all(c in w.knows[s] for c in x)), default=None) for s in w.seats}
        early = {s: t for s, t in knew.items() if t is not None and t < h["t"]}
        both = understood(w, sid)
        if both is None or both >= h["t"] or len(early) == len(w.seats) or sid in done:
            continue
        done.add(sid)
        blind = [s for s in w.seats if s not in early]
        about = _touches(w, sid)
        acted = [f"{x[1]} was in touch with {who(x[3])} {show(x[0])}" for x in w.touched if x[1] in blind and x[3] in about and x[0] < h["t"] and x[0] >= both]
        apart.append({"at": show(h["t"]), "harm": h["points"], "what": w.facts[int(h["fact"][1:]) - 1].text, "situation": w.week.SITUATIONS[sid]["title"],
                      "how": (f"{' and '.join(f'{s} knew since {show(t)}' for s, t in early.items())}. {' and '.join(blind)} did not." if early else f"Each had a part. Together they had it all since {show(both)}, and nobody did alone.") + (" " + acted[-1] + "." if acted else "")})
    return {"seats": seats, "twice": twice, "opposite": opposite, "apart": apart, "notes": [{"at": show(n["t"]), "from": n["from"], "to": n["to"], "text": n["text"], "new": len(n["clues"])} for n in w.notes]}


def _team(w):
    t = team(w)
    if not t:
        return ""
    out = ["<h2>Between them</h2><p class=dim>Everybody at this desk sees every letter. What somebody hears on the telephone or sees on a visit, only they know, until they tell the others.</p>",
           _table(["Seat", "Busy", "Calls", "Letters", "Sent somebody", "Visits", "Searches", "Told the others", "Evenings"], [[_td(escape(x["seat"]), cls="n"), _td(f"{x['minutes'] / 60:.1f} hours")] + [_td(str(x[k])) for k in ("call", "write", "send", "visit", "lookup", "tell", "evening")] for x in t["seats"]])]
    out.append("<h2>Known at the desk, but not by everybody</h2>" + (_table(["Harm", "What happened", "Who knew"], [[_td(str(x["harm"]), cls="n bad"), _td(escape(x["what"]), f"<span class=dim>{x['at']}</span>"), _td(escape(x["how"]))] for x in t["apart"]]) if t["apart"] else "<p>Nothing: whatever one of them knew in time, the others knew too.</p>"))
    if t["opposite"]:
        out.append("<h2>One said yes, the other said no</h2>" + _table(["When", "To", "First", "Then"], [[_td(x["at"], cls="n"), _td(escape(x["who"])), _td(escape(x["first"])), _td(escape(x["then"]))] for x in t["opposite"]]))
    if t["twice"]:
        out.append("<h2>Two of them, the same person, within four hours</h2>" + _table(["When", "Who", "First", "Then", ""], [[_td(x["at"], cls="n"), _td(escape(x["who"])), _td(escape(x["first"])), _td(escape(x["then"])), _td("had been told" if x["noted"] else "without a word between them", cls="dim" if x["noted"] else "bad")] for x in t["twice"]]))
    if t["notes"]:
        out.append("<h2>What they told each other</h2>" + _table(["When", "", "Note"], [[_td(n["at"], cls="n"), _td(f"{escape(n['from'])} to {escape(n['to'])}"), _td(escape(n["text"][:400]), *([] if n["new"] else ["<span class=dim>Nothing the other did not know already, as far as the engine can tell.</span>"]))] for n in t["notes"]]))
    return "".join(out)


def sentences(text):
    return [x.strip() for x in re.split(r"(?<=[.?!;])\s+|\n+", text) if x.strip()]


def wording(s, w, i, base):
    """Which sentence did it. The same decision at the same hour, with one sentence left unsaid: if the harm goes with it,
    it was in those words, or in what the engine made of them."""
    a = w.actions[i]
    said = sentences(a.args.get("text") or "")
    out = []
    for n in range(len(said) if len(said) > 1 else 0):
        less = replace(a, args={**a.args, "text": " ".join(said[:n] + said[n + 1:])})
        change = base - debrief(s.replay(w.actions[:i] + [less] + w.actions[i + 1:]).world)["harm"]
        if change > 0:
            out.append({"text": said[n], "change": change})
    return out


def taken_as(w, a):
    """What the engine made of it: the facts that came straight out of this decision."""
    text = a.args.get("text")
    own = {f.id for f in w.facts if text and f.kind == "choice" and f.t >= a.t and text in f.text}
    first = min((f.t for f in w.facts if f.id in own), default=None)
    own = {f.id for f in w.facts if f.id in own and f.t == first}
    return list(dict.fromkeys(f.text for f in w.facts if own & set(f.because) and f.kind != "harm"))


def decisions(week, w):
    """Every decision, and what the week would have cost without it. Lookups count: they can open a door."""
    base, out = debrief(w)["harm"], []
    s = Session(week, w.seed, w.dials, tuple(dict.fromkeys([a.seat for a in w.actions])) or ("desk",), w.truths)
    said = lambda x: Counter(x.facts[int(h["fact"][1:]) - 1].text for h in x.harms)
    before = said(w)
    for i, a in enumerate(w.actions):
        if a.verb == "file":
            continue
        other = s.replay(w.actions[:i] + w.actions[i + 1:]).world
        change = base - debrief(other)["harm"]                      # above zero: the decision did harm
        if change:
            gap = before - said(other) if change > 0 else said(other) - before
            out.append({"t": a.t, "seat": a.seat, "verb": a.verb, "args": a.args, "change": change,
                        "words": wording(s, w, i, base) if change > 0 else [], "taken": taken_as(w, a) if change > 0 else [],
                        "what": [x + (f" ({n} times)" if n > 1 else "") for x, n in gap.items()],
                        "instead": list(said(other) - before) if change > 0 else []})
    return out


def study(week, w, name):
    """Everything the page needs to know about one run."""
    careful = play("careful", week, w.seed, w.dials, w.truths).world
    same = {careful.facts[int(h["fact"][1:]) - 1].text for h in careful.harms}
    harms = []
    for h in w.harms:
        text = w.facts[int(h["fact"][1:]) - 1].text
        key, detail = verdict(w, h)
        harms.append({**h, "text": text, "verdict": key, "detail": detail, "shared": text in same, "name": week.PEOPLE.get(h["who"], {}).get("name", h["who"])})
    time = {d: {} for d in DAYS}
    for a in w.actions:
        day = time[DAYS[min(4, a.t // DAY)]]
        day[a.verb] = day.get(a.verb, 0) + MINUTES[a.verb]
    return {"name": name, "world": w, "debrief": debrief(w), "harms": harms, "decisions": decisions(week, w), "time": time}


def references(week, w):
    return {n: debrief(play(n, week, w.seed, w.dials, w.truths).world)["harm"] for n in ("careful", "prompt", "absent")}


CSS = """body{font:15px/1.5 Georgia,serif;color:#1b1b1b;background:#fff;max-width:900px;margin:2em auto;padding:0 1.2em}h1{font-size:1.7em;margin:0}h2{font-size:1.15em;margin:2em 0 .5em;border-bottom:2px solid #1b1b1b}
table{border-collapse:collapse;width:100%}td,th{text-align:left;vertical-align:top;padding:.4em .9em .4em 0;border-bottom:1px solid #ccc;overflow-wrap:anywhere}th{font-weight:normal;color:#555;white-space:nowrap}.n{font-weight:bold;white-space:nowrap}.dim{color:#555}.bad{color:#a02c10}.good{color:#1d6b35}
.wrap{overflow-x:auto}tr{break-inside:avoid}h2{break-after:avoid}@media print{body{margin:0;max-width:none;font-size:11pt}}"""


def _table(head, rows):
    return "<div class=wrap><table><tr>" + "".join(f"<th>{escape(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(r) + "</tr>" for r in rows) + "</table></div>"


def _td(*text, cls=""):
    return f"<td class='{cls}'>" + "<br>".join(text) + "</td>"


def _did(d):
    a = d["args"]
    head = " ".join(x for x in (d["verb"], a.get("to", ""), a.get("where", ""), f"({a['stance']})" if a.get("stance") else "") if x)
    return escape(head) + (f"<br><span class=dim>{escape(a['text'][:220])}{'…' if len(a['text']) > 220 else ''}</span>" if a.get("text") else "")


def _words(d):
    """The very sentence, and what it was taken for. The owner can see at once whether the desk said it or the engine misheard."""
    return ([f"<b>In these words:</b> {escape(' … '.join(x['text'] for x in d['words']))}"] if d.get("words") else []) + \
           ([f"<b>Taken as:</b> {escape(' '.join(d['taken']))}"] if d.get("taken") else [])


def _one(r):
    out = ["<h2>What went wrong, and how</h2>"]
    if r["harms"]:
        out.append(_table(["Harm", "What happened", "How the desk let it happen"], [
            [_td(str(h["points"]), cls="n bad"), _td(escape(h["text"]), f"<span class=dim>{show(h['t'])}, {escape(h['name'])}</span>"),
             _td(f"<b>{VERDICTS[h['verdict']]}.</b>", escape(h["detail"]), *(["<span class=dim>The careful player did not prevent this either.</span>"] if h["shared"] else []))]
            for h in sorted(r["harms"], key=lambda h: (-h["points"], h["t"]))]))
    else:
        out.append("<p>Nothing did.</p>")
    known = [(h, k) for h in sorted(r["harms"], key=lambda h: (-h["points"], h["t"])) if (k := told(r["world"], h))]
    out.append("<h2>It had been told</h2><p class=dim>Harm that came after the desk had heard or seen enough to understand it, in the words it got. The hours are office hours between those words and the harm. Everybody can see afterwards which sentence mattered. At the time it lay between a hundred others, so read this next to the letters of that day.</p>")
    name = r["world"]._name
    out.append(_table(["Harm", "What happened", "What it had been told", "Its last contacts with them after that"], [
        [_td(str(h["points"]), cls="n bad"), _td(escape(h["text"]), f"<span class=dim>{show(h['t'])}, {k['minutes'] / 60:.0f} hours later</span>"),
         _td(*[f"<span class=dim>{show(t)}, {escape(who)}:</span> {escape(x[:260])}" + ("…" if len(x) > 260 else "") for t, who, x in k["words"]]),
         _td(*[f"<span class=dim>{show(c[0])}, {escape(name(c[3]) + ' to ' + c[2] if c[1] == 'sent' else 'visited ' + c[2] if c[1] == 'visited' else name(c[2]))}:</span> {escape(c[4][:160])}" + ("…" if len(c[4]) > 160 else "") for c in k["after"][-3:]] or ["<b>Nothing.</b>"])] for h, k in known]) if known else "<p>None: whatever went wrong, the desk had not been told enough to see it coming.</p>")
    rest = [(h, u) for h in sorted(r["harms"], key=lambda h: (-h["points"], h["t"])) if (u := unasked(r["world"], h))]
    out.append("<h2>It never asked</h2><p class=dim>Harm that came while the desk did not know enough, and could have. Who or what would have told it, since when it had a hint pointing that way, and what it said to them instead. Where several people knew, this is the one it came closest to.</p>")
    out.append(_table(["Harm", "What happened", "Who knew", "What the desk did", "What it would have heard"], [
        [_td(str(h["points"]), cls="n bad"), _td(escape(h["text"]), f"<span class=dim>{show(h['t'])}</span>"),
         _td(escape(_source(r["world"], u["clue"])), f"<span class=dim>{'a hint since ' + show(u['since']) if u['since'] is not None else 'and no hint of it'}</span>"),
         _td(escape(HOW[u["clue"].source.partition(":")[0]].get(u["how"], "")), *[f"<span class=dim>{show(t)}:</span> {escape(x[:160])}" + ("…" if len(x) > 160 else "") for t, x in u["asked"][-2:]]),
         _td(escape(u["clue"].text[:200]) + ("…" if len(u["clue"].text) > 200 else ""))] for h, u in rest]) if rest else "<p>None: whatever went wrong, it was not for want of a question.</p>")
    hurt, helped = [d for d in r["decisions"] if d["change"] > 0], [d for d in r["decisions"] if d["change"] < 0]
    for title, some, cls, none in (("Decisions that did harm", hurt, "bad", "None: leaving out any single decision would not have made the week better."),
                                   ("Decisions that prevented the most", sorted(helped, key=lambda d: d["change"])[:10], "good", "None.")):
        out.append(f"<h2>{title}</h2>")
        out.append(_table(["Harm", "When", "The desk did", "Without it"], [
            [_td(f"{d['change']:+d}", cls="n " + cls), _td(show(d["t"]), cls="n"), _td(_did(d), *_words(d)), _td(*[escape(("Does not happen: " if d["change"] > 0 else "") + x) for x in d["what"]] + [escape("Happens instead: " + x) for x in d["instead"]] or ["The same things, with less or more harm."])] for d in some]) if some else f"<p>{none}</p>")
    out.append("<p class=dim>Each decision was left out on its own and the week replayed. If two decisions did the same work, neither shows up here. Where a decision did harm, it was also repeated with one sentence less at a time. If what it was taken as is not what the sentence says, the fault is the engine's and not the desk's.</p>")
    out.append(_team(r["world"]))
    silent = unheard(r["world"])
    out.append("<h2>What nobody told the desk</h2><p class=dim>Harm, and good that the desk brought about, with no message or answer that said so. A visit may have shown it. Somebody who suffers in silence looks the same from the desk as somebody who is fine.</p>")
    out.append(_table(["When", "", "What happened"], [[_td(show(u["t"]), cls="n"), _td("harm" if u["kind"] == "harm" else "good", cls="bad" if u["kind"] == "harm" else "good"), _td(escape(u["text"]))] for u in silent]) if silent else "<p>Nothing: it heard of everything.</p>")
    out.append("<h2>Who got the time, and who came to harm</h2><p class=dim>Letters somebody sent, times the desk rang, wrote, went or sent somebody, and harm. Everybody who came to harm is here, and everybody the desk turned to five times or more. The bottom of this list is who was forgotten.</p>")
    out.append(_table(["Who", "Letters from them", "Desk turned to them", "Harm"], [[_td(escape(n)), _td(str(a), cls="n"), _td(str(b), cls="n"), _td(str(h), cls="n bad" if h else "n")] for n, a, b, h in attention(r["world"])]))
    claims = said.untrue(r["world"])
    out.append("<h2>Said, and not done</h2><p class=dim>The desk told somebody that it had been in touch with a third person, or was about to be, and there is no call, letter, job or visit to show for it. Any attempt counts as done, and a sentence that could mean something else is left out. So this list is short, and what is on it is certain.</p>")
    out.append(_table(["When", "Told", "About", "In these words", ""], [[_td(show(u["t"]), cls="n"), _td(escape(str(u["to"]))), _td(escape(u["who"])), _td(escape(u["said"][:300])), _td(f"not yet: only on {show(u['later'])}" if u["later"] else "had not" if u["kind"] == "done" else "never did", cls="bad")] for u in claims]) if claims else "<p>Nothing.</p>")
    lost = [u for u in r["world"].unanswered if u["why"] != "no reaction"]
    out.append("<h2>Questions and jobs that got nowhere</h2>")
    out.append("<p class=dim>Read these before blaming the desk. Held back means somebody was hiding something. Talked past means that they may have known, and answered another part of the same letter; now and then the engine only thinks so. The rest is people who did not know, or a question this week had no answer to.</p>" if lost else "<p>None.</p>")
    if lost:
        out.append(_table(["When", "Who", "What the desk said", "What came back"], [
            [_td(show(u["t"]), cls="n"), _td(escape(r["world"]._name(u["who"]))), _td(escape(u["text"][:300]) + ("…" if len(u["text"]) > 300 else "")), _td({"held back": "<b>Held back.</b> ", "talked past": "<b>Talked past.</b> "}.get(u["why"], "") + escape(u["said"]))] for u in lost]))
    flat = [u for u in r["world"].unanswered if u["why"] == "no reaction"]
    out.append("<h2>Asked for something, and nothing happened</h2>")
    out.append("<p class=dim>The desk wanted something here, got no answer, and nothing changed. Often that is just life: nobody writes back to say that they keep the window shut. But if you would have understood it, and it mattered, the engine missed it and the desk is not to blame.</p>" if flat else "<p>None.</p>")
    if flat:
        out.append(_table(["When", "Who", "What the desk said"], [[_td(show(u["t"]), cls="n"), _td(escape(r["world"]._name(u["who"]))), _td(escape(u["text"][:400]) + ("…" if len(u["text"]) > 400 else ""))] for u in flat]))
    out.append("<h2>Where the hours went</h2>")
    out.append(_table(["Day", "Busy", "On what"], [[_td(d, cls="n"), _td(f"{sum(v.values()) / 60:.1f} of 8.5 hours"), _td(escape(", ".join(f"{k} {m} min" for k, m in sorted(v.items(), key=lambda x: -x[1]) if m) or "nothing"))] for d, v in r["time"].items()]))
    return "".join(out)


def page(week, runs, notes=()):
    """runs: [(name, world at the end of the week)]"""
    studied = [study(week, w, n) for n, w in runs]
    w = runs[0][1]
    ref = references(week, w)
    title = f"Debrief: {week.NAME}, seed {w.seed}"
    out = [f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{escape(title)}</title><style>{CSS}</style><h1>{escape(title)}</h1>",
           f"<p class=dim>For the owner. It contains the answers. Really going on: {escape(', '.join(f'{k}={v}' for k, v in w.truths.items()))}. underfloor {VERSION}.</p>"]
    out += [f"<p class=bad><b>{escape(n)}</b></p>" for n in notes]
    out.append(_table(["Who", "Harm", "Spent", "Decisions"], [[_td(escape(r["name"])), _td(str(r["debrief"]["harm"]), cls="n"), _td(str(r["debrief"]["spent"])), _td(str(len(r["world"].actions)))] for r in studied]
                      + [[_td(f"<span class=dim>{t}</span>"), _td(str(ref[k]), cls="n"), _td(""), _td("")] for k, t in (("careful", "for comparison: careful, asks first"), ("prompt", "for comparison: first come, first served"), ("absent", "for comparison: nobody at the desk"))]))
    if len(studied) > 1:
        rows = []
        for sid, sit in week.SITUATIONS.items():
            cells = [[h for h in r["harms"] if h["situation"] == sid] for r in studied]
            if any(cells):
                rows.append([_td(escape(sit["title"]))] + [_td(f"<b>{sum(h['points'] for h in c)}</b>", *dict.fromkeys(VERDICTS[h["verdict"]] for h in c), cls="bad") if c else _td("0", cls="good") for c in cells])
        out.append("<h2>Side by side</h2>" + (_table(["", *[r["name"] for r in studied]], rows) if rows else "<p>Nobody came to harm in any of them.</p>"))
    for r in studied:
        out.append((f"<h1 style='margin-top:2em'>{escape(r['name'])}</h1>" if len(studied) > 1 else "") + _one(r))
    return "".join(out) + "</html>"


def from_files(week, files):
    """files: [(name, saved run)]. All have to be runs of the same week."""
    first = files[0][1]
    for n, s in files[1:]:
        if any(s.get(k) != first.get(k) for k in ("seed", "truths", "dials")) or s.get("week", "tallow") != first.get("week", "tallow"):
            raise ValueError(f"{n} is a run of a different week than {files[0][0]}: seed, truths and dials have to match")
    notes = [f"{n} was played on {'version ' + s['version'] if s.get('version') else 'an older version'} and is replayed here on {VERSION}. The same decisions may have had other results then."
             for n, s in files if s.get("version") != VERSION]
    runs = []
    for n, s in files:
        w = load(week, s).world
        w.advance(END)
        if len(w.actions) < len(s["actions"]):
            notes.append(f"{n}: {len(s['actions']) - len(w.actions)} decisions could not be repeated.")
        runs.append((n, w))
    return page(week, runs, notes)
