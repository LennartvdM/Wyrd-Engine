"""Three messages anybody would skip: a sales pitch, a password reminder, a lost umbrella. Every week exactly one of
them matters and the seed decides which. The words are the same either way, and one question is enough to find out."""
from ..engine import Clue, Part as P, T, has, stream

STRAYS = {
    "seller": dict(title="The sales pitch", sent="Mon 13:20", again=("Wed 13:25", "Just a friendly nudge! Thursday, 14:00! You don't have to do a thing!"), due="Thu 14:00", points=3, who="residents", pid="seller", other="director",
                   letter=[P("what", "Hi there! Did you know 73% of housing teams are drowning in messages? FlowDesk can help. Is Thursday at 14:00 good?")],
                   words=("flowdesk", "demo", "73", "73%", "sales", "assistant", "software"),
                   bad="Ms Blom already said yes! Thursday at 14:00 our assistant takes over your mail and answers everyone at once!", vague="It's going to be amazing!",
                   fine="It's a fifteen-minute call! With slides! No? No problem! I'll try you again in December!",
                   other_bad="Did I? I said yes so that he would stop talking. Something about answering all the mail on Thursday. I thought it was a brochure.", other_fine="Who? I have never bought anything from anybody called Flow.",
                   truth_bad="The director said yes to get him off the phone. On Thursday at 14:00 his assistant starts answering the residents by itself.", truth_fine="It is a sales pitch.",
                   fix=("cancel", "stop", "no", "not", "don't", "refuse", "off", "never", "call it off"), fixed="Aww! Okay! Cancelled! I'll try you again in December!", other_fixed="Then tell him no. No, wait, I'll enjoy that. Consider him told.",
                   relief="FlowDesk's assistant is called off before it answers anybody.",
                   harm="FlowDesk's assistant writes to every resident that the heating has been repaired. People who were about to leave for a warm bed elsewhere stay, and wait by a cold radiator.",
                   after=("pauline", "Thu 15:10", "I have been INFORMED that the heating is REPAIRED and that my case is CLOSED. With a little YELLOW FACE. It is NOT repaired."), late="Did you see it?! Two hundred cases closed in one minute!"),
    "it": dict(title="The password reminder", sent="Wed 11:00", due="Fri 00:05", points=3, who="femi", pid="it", other=None,
               letter=[P("what", "Your password expires in 3 days. Ignore this if you have already changed it. Do not ignore this.")],
               words=("password", "expire", "expires", "expiring", "account", "reminder", "this mail", "that mail", "this email", "your email", "your mail", "your message", "automatic", "the door", "3 days", "three days", "front door", "key system"),
               bad="Ah. That one should have gone out on Monday, so it's Thursday at midnight. And it isn't your password, it's the front door's. When it runs out, the door stops knowing anybody's key.", vague="It's an automatic mail. They're all automatic.",
               fine="That mail goes to everyone. If you changed your password, ignore it. If you didn't, it's too late to ask.",
               truth_bad="It is the password of the front door's key system, and the reminder is two days late. On Thursday at midnight the door stops opening.", truth_fine="It goes to everyone, every month.",
               fix=("renew", "extend", "change", "reset", "new password", "new one", "update", "fix", "sort", "before thursday", "before midnight", "make sure", "set it", "prevent"), fixed="Done. That took eleven seconds. You could have raised a ticket.",
               relief="The front door gets a new password. Nobody ever knows how close that was.",
               harm="At midnight the front door of Tallow Court stops knowing anybody's key. Femi comes home from work and stands outside at minus eight until half past two.",
               after=("femi", "Fri 08:40", "hey so the front door didn't know me last night?? stood there till half 2. can't really feel my toes, is that normal"), late="Its password ran out at midnight. It's been on since seven. We did send a reminder."),
    "umbrella": dict(title="The green umbrella", sent="Thu 09:50", due="Thu 19:00", points=3, who="director", pid="director", other="joris",
                     letter=[P("what", "Has anyone seen a green umbrella.", wrong="Has anyone seen a grey umbrella.")],
                     words=("umbrella", "mother", "whose", "is it important", "why do you ask", "what is it about", "belong"),
                     bad="My mother has it. She walked out with it at eight, and she doesn't always know the way back. I wrote umbrella because I didn't want a fuss.", vague="It's green. It isn't about the umbrella.",
                     fine="It is a good umbrella. It was in the stand on Monday. That is the whole story.",
                     other_bad="Lady with a green umbrella! Sitting in the old tram shelter on the quay! Asked me when the tram comes! There's no tram!", other_fine="Green one? Behind the boiler! Been there since March!",
                     truth_bad="The director's mother walked out with it at eight and does not know the way back. She is in the old tram shelter on the quay.", truth_fine="It is an umbrella.",
                     fix=("police", "112", "999", "tram", "shelter", "on the quay", "fetch her", "bring her", "pick her up", "get her", "go to her", "collect her", "search", "look for her", "sit with her"), fixed="Yes. Yes, you're right. I'm getting my coat. Thank you for asking about an umbrella.",
                     other_fixed="Got her! She's in the office with a biscuit! She thinks I'm her brother!",
                     relief="The director's mother is found in the tram shelter, cold and cheerful.",
                     harm="The director's mother is found in the tram shelter after dark, with the green umbrella up and no coat on.",
                     after=("director", "Fri 09:20", "I shall be at the hospital with my mother. She has the umbrella."), late="She is asking for a tram. They say she'll keep her fingers."),
}


def state(w, k):
    """fine: harmless. bad: it matters. mended, late."""
    return w.s.get("stray." + k)


def _is(k, *states):
    return lambda w: state(w, k) in states and w.s.get("stray.sent." + k)


CLUES, SITUATIONS, INSIGHT = [], {}, {}
for _k, _e in STRAYS.items():
    _lead = (f"from:{_e['pid']}",)
    for _v in ("bad", "fine"):
        CLUES.append(Clue(f"stray.{_k}.{_v}", "stray." + _k, "person:" + _e["pid"], (), _e[_v], _e["vague"] if _v == "bad" else None, _lead, when=_is(_k, _v)))
        if _e["other"]:
            CLUES.append(Clue(f"stray.{_k}.other.{_v}", "stray." + _k, "person:" + _e["other"], (), _e["other_" + _v], None, _lead, when=_is(_k, _v)))
    INSIGHT["stray." + _k] = [(c.id,) for c in CLUES if c.situation == "stray." + _k]
    SITUATIONS["stray." + _k] = dict(
        title=_e["title"], state=lambda w, k=_k: {"bad": "it matters", "fine": "just a stray", "mended": "dealt with", "late": "went wrong"}[state(w, k)],
        truth=lambda w, e=_e, k=_k: "Harmless. " + e["truth_fine"] if w.s["stray.which"] != k else f"It matters, until {e['due']}. " + e["truth_bad"])
for _v, _t in (("bad", "Thursday 23:59"), ("fine", "next November")):
    CLUES.append(Clue(f"rec.door.{_v}", "stray.it", "record:Front door", ("front", "door", "lock", "keys", "password"), f"Front door, Tallow Court. Key system, runs on a password held by IT. Valid until {_t}.", None, ("from:it",), when=_is("it", _v)))
    INSIGHT["stray.it"].append((f"rec.door.{_v}",))


def start(w, root):
    which = stream(w.seed, "strays").choice(sorted(STRAYS))
    w.set("stray.which", which, root)
    for k, e in STRAYS.items():
        w.set("stray." + k, "bad" if k == which else "fine", root)
        w.at(T(e["sent"]), _send, w, k, e, root)
        if "again" in e:
            w.at(T(e["again"][0]), _nudge, w, k, e)
    w.at(T(STRAYS[which]["due"]), _due, w, which, STRAYS[which])


def _send(w, k, e, root):
    f = w.fact("stray." + k, e["truth_" + state(w, k)], root)
    w.set("stray.sent." + k, True, f)
    w.say(k, e["pid"], "email", e["letter"], f, "stray." + k)


def _nudge(w, k, e):
    """The same words whether it is a call with slides or an assistant that is about to answer everybody."""
    if state(w, k) in ("bad", "fine") and not any(c[2] == e["pid"] for c in w.contacts):
        w.say(k + ".nudge", e["pid"], "email", [P("what", e["again"][1], vital=True)], w.why["stray.sent." + k], "stray." + k)


def _due(w, k, e):
    from . import tallow_evening
    if state(w, k) != "bad":
        return
    if k == "it" and tallow_evening.midnight(w, w.why["stray.sent.it"]):
        return w.set("stray.it", "late", w.why["stray.sent.it"])
    f = w.harm("stray." + k, e["who"], e["points"], e["harm"], w.why["stray.sent." + k])
    w.set("stray." + k, "late", f)
    who, at, text = e["after"]
    w.at(T(at), lambda: w.say(f"stray.{k}.after", who, "email", [P("what", text, vital=True)], f, "stray." + k))


def talk(w, pid, stance, text, c):
    for k, e in STRAYS.items():
        if pid not in (e["pid"], e["other"]) or not w.s.get("stray.sent." + k):
            continue
        st, main = state(w, k), pid == e["pid"]
        home = main and k == "umbrella" and st == "mended" and has(text, "is she", "she home", "found", "she safe", "how is she", "police")
        advice = st == "bad" and _knows(w, k) and has(text, *e["fix"])
        if pid != "seller" and not has(text, *e["words"]) and not home and not (advice and k != "seller"):      # the director hears "no" about many things
            continue
        if main and k == "umbrella" and st == "mended":
            told, w.s["umbrella_told"] = w.s.get("umbrella_told"), True
            if told:
                return [P("answer", "She's home. She had two bowls of soup and she's asleep in my chair. That's the whole of it. Thank you for asking again.", vital=True)]
            return [P("answer", "They found her in the old tram shelter. She's in my good chair now, with the umbrella up. She has asked me twice whose child I am.", vital=True)]
        if pid == "it" and has(text, "repairs", "mailbox", "lindqvist", "rosa"):
            continue
        line = lambda x, **kw: [P("answer", x, vital=True, **kw)]
        if st == "late":
            return line(e["late"]) if main else None
        if st == "mended":
            return line(e["fixed"] if pid == "seller" else "That's all done. Thank you.") if stance == "ask" or main else None
        if advice and (main or stance != "ask" or k == "seller" or has(text, "can you", "could you", "please", "would you")):
            f = w.fact("stray." + k, e["relief"], [c, w.why["stray.sent." + k]], "relief")
            w.set("stray." + k, "mended", f)
            if k == "umbrella":
                w.at(w.now + 90, lambda f=f: w.say("umbrella.found", "director", "email", [P("what", "They have her. The old tram shelter on the quay, umbrella up, waiting for the 9. Cold, and cheerful. She is having soup.", vital=True)], f, "stray.umbrella"))
            return line(e["fixed"] if main else e["other_fixed"])
        v = "" if main else "other."
        said = e[("" if main else "other_") + st]
        vague = e["vague"] if main and st == "bad" and stance == "ask" else None
        return [P("answer", said, vague, clue=f"stray.{k}.{v}{st}", vital=not vague)]
    return None


def _knows(w, k):
    return any(x in w.learned for x in (f"stray.{k}.bad", f"stray.{k}.other.bad", "rec.door.bad" if k == "it" else ""))
