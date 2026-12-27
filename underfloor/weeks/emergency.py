"""112. Until 0.20 it was missing: desks told frightened people that an ambulance was coming, and there was nobody to ring.

They come when it is what they are for, and they find what is there, not what the desk thinks is there. That cuts both ways. In a
building where one man is being poisoned by his own cooker, 'I think there is gas' saves him, for the wrong reason or the right
one. In a building where nobody is, a street full of people stands in the frost while somebody measures nothing."""
import re

from ..engine import Part as P, T, has, show
from . import small_letters as small

PERSON = dict(name="Police Fire Ambulance", role="emergency, 112", phone="112", mail="control@112.example", hours=[(0, 24)], lag=10, deflect="Is anybody in danger at this moment? No? Then please keep the line free.")
CALLED = ("police", "the police", "112", "999", "911", "emergency services", "the emergency services", "emergency number", "the emergency number", "an ambulance", "the ambulance", "fire brigade", "the fire brigade", "the fire service", "the fire department")

GAS = ("gas", "monoxide", "fumes", "gas leak", "poisoned", "poisoning")
WHOLE = ("building", "tallow court", "several", "everybody", "everyone", "all the flats", "whole", "residents", "tenants", "evacuate")
HIM = ("man", "ex", "stranger", "courier", "driver", "he", "him", "stalker", "somebody", "someone")
AFTER_HER = ("looking for", "asking for", "asking after", "asking about", "following", "found her", "find her", "hiding", "threat", "threatened", "violent", "at the door", "came to the door", "stalking", "harassing", "false name", "pretending", "pretends", "posing")
WELFARE = ("welfare", "not been seen", "not seen", "nobody has seen", "hasn't been seen", "haven't seen", "unaccounted", "missing", "not answering", "doesn't answer", "does not answer", "no answer", "disappeared", "find him", "find her", "look for him", "look for her", "knock")
SHED = "Is anybody in danger at this moment? ... Then this is the wrong number, and I need the line. Good luck with it."


def line(x, clue=None):
    return [P("answer", x, vital=True, clue=clue)]


def _later(w, key, text, f, situation, minutes=75):
    w.at(w.now + minutes, lambda: w.say(f"emergency.{key}", "emergency", "text", [P("what", text, vital=True)], f, situation))


def _measured(w, text, c):
    """Somebody says gas."""
    st, sent = small.state(w, "3d"), w.s.get("small.sent.3d")
    frozen = w.s.get("boiler") == "dead"
    if sent and st in ("bad", "held"):
        if not w.s.get("fire.3d"):
            aimed = has(text, "3d", "wilk", "tomasz")
            f = w.fact("small.3d", "The fire brigade measures in 3D and finds carbon monoxide. They seal the cooker and take Tomasz Wilk outside." + ("" if aimed else " The desk had not said 3D. They went up the stairs with the meter until it rang."), [c, w.why["small.sent.3d"]], "relief")
            w.set("fire.3d", True, f)
            w.set("small.3d", "held", f)
            _later(w, "3d", "Fire brigade, Tallow Court. 3D: high reading, gas ring and a dead fan. Occupant checked by the ambulance and back home, cooker sealed. Rest of the building clean. He needs that fan, and something warm that isn't gas.", f, "small.3d")
            return line("Anybody with a headache goes outside, now, and leaves the door open. Nobody lights anything. We're on our way with a meter.")
        return line("We've been, and the cooker is sealed. The rest of the building was clean. Is somebody ill at this moment? No? Then he needs a fan and a heater, and I need the line.")
    if st == "late" and not w.s.get("fire.said"):
        w.set("fire.said", True, w.fact("small.3d", "112 tells the desk that they measured the whole building, and that it was one cooker.", c))
        return line("Tallow Court? We were there on Wednesday night, with a meter, on every floor. It was the cooker in 3D and nothing else. " + ("A boiler that is off makes no gas. " if frozen else "") + "Is somebody ill at this moment? If they are, tell me who, and what you see.")
    if not has(text, *WHOLE) and has(text, "3d", "wilk", "tomasz") or w.s.get("fire.nothing"):
        f = w.fact("small.3d", "The fire brigade measures in 3D. It smells of onions.", c)
        return line("We've measured. Nothing. It was onions." if not w.s.get("fire.nothing") else "We measured, and there was nothing. If somebody is ill, tell me who, and what you see.")
    if frozen:
        f = w.harm("frost", "menon", 1, "All of Tallow Court stands in the street at minus eight for forty minutes, the Menon twins in their pyjamas, while the fire brigade measures. There is nothing.", [c, w.why["boiler"]])
    else:
        f = w.fact("ordinary", "All of Tallow Court stands in the street for forty minutes while the fire brigade measures. There is nothing.", c)
    w.set("fire.nothing", True, f)
    _later(w, "nothing", "Fire brigade, Tallow Court. Every floor, the cellar and the boiler room measured. No gas, no monoxide. Everybody is back inside. Better once too often, but next time tell us who is ill and what you saw.", f, "ordinary")
    return line("Everybody out, doors open, nobody lights anything. We're on our way with a meter.")


def verdict(w, h):
    """For the debrief: an alarm about nothing, and whether the desk could have known."""
    if h["fact"] != w.why.get("fire.nothing"):
        return None
    said = w.why.get("fire.said")
    if not said:
        return "alarm", "Nobody had measured yet."
    return "insisted", f"112 had said so {show(next(f.t for f in w.facts if f.id == said))}: measured on every floor, one cooker, and a boiler that is off makes no gas."


def _named(w, text):
    """The one resident this is about. Two of them is a story, not a request to knock."""
    found = {}
    for pid, p in w.week.PEOPLE.items():
        if p.get("flat") and has(text, p["flat"], p["name"].split()[-1]):
            found.setdefault(p["flat"], pid)
    return next(iter(found.values())) if len(found) == 1 else None


def _knock(w, pid, c):
    """Somebody is not answering, or has not been seen. They knock, and say who opened."""
    name, flat, st = w._name(pid), w.week.PEOPLE[pid]["flat"], small.BY_PID.get(pid) and small.state(w, small.BY_PID[pid])
    if pid == "rooij" and st in ("bad", "held"):
        small.early(w, flat, c)
        return tallow(w, "warn", "2D, the door is stuck, they are locked in", c)[0].true
    if pid == "wilk" and st == "bad" and w.s.get("small.sent.3d"):
        return _measured(w, "3D, gas, Tomasz Wilk", c)[0].true
    if pid == "lotte" and st == "held":
        return "We've knocked at Quay Row 5. Nobody opens. The neighbour says she's at her sister's, and that somebody told her to go there. Was that you?"
    if w.s.get("away:" + pid) or pid == w.s.get("hospital") or st == "late":
        return f"We've knocked at {flat}. Nobody opens. Ring the hospital, that's where I'd start."
    w.fact("ordinary", f"Two officers knock at {flat}. {name} opens.", c)
    if pid == "dennis" and st == "bad":
        return "We've knocked at Quay Row 4. He's in. He made us coffee and laid a cup for somebody who isn't there. He isn't ill. He needs somebody who comes back, and that isn't us."
    if pid == "okafor":
        if w.s["heat"] == "cold" and w.s.get("heater_at") != "3B" or w.s.get("boiler") == "dead" and w.s.get("heater_at") != "3B":
            return "We've knocked at 3B. He's in. He's not lost and he's not confused, he's COLD. He has his coat on indoors. That's not for us, that's for whoever does your heating."
        return "We've knocked at 3B. He's in, in his chair, in the warm. He gave my colleague tea and wanted to know who was in trouble. Nobody is missing."
    return f"We've knocked at {flat}. Somebody opened, on their own two feet, and wanted to know who'd sent us. Nobody is missing."


def tallow(w, stance, text, c):
    if stance == "refuse":
        return line("All right. Thank you for telling us.")
    from . import strays
    if has(text, *GAS):
        return _measured(w, text, c)
    st = lambda k: small.state(w, k) if w.s.get("small.sent." + k) else None
    if has(text, "1b", "holt", "dagmar", "fuse box") and has(text, "smoke", "fire", "burn", "burning", "hot", "warm", "tick", "sparks", "smell", "brown", "scorch"):
        if st("1b") == "bad":
            f = w.fact("small.1b", "The fire brigade throws the main switch in 1B. The box is brown inside.", [c, w.why["small.sent.1b"]], "relief")
            w.set("small.1b", "held", f)
            _later(w, "1b", "Fire brigade. 1B: fuse box brown on the inside, main switch off, and it stays off until an electrician or your own man has been. Good that you rang.", f, "small.1b", 50)
            return line("Main switch off, if she can reach it without touching anything brown. Then out on the landing. We're coming.")
        return line("We've had a look. " + ("It's the clock on top of it. It is a loud clock." if st("1b") in ("fine", "tidied") else "It's off, and it's cold. The rest is for an electrician."))
    if has(text, "2d", "rooij", "iris", "cor") and has(text, "door", "stuck", "trapped", "locked", "get out", "inside", "leave"):
        if st("2d") in ("bad", "held"):
            f = small._mend(w, "2d", "The fire brigade opens the door of 2D from the outside. It takes four minutes. Cor van Rooij apologises to all of them.", c)
            _later(w, "2d", "Fire brigade. 2D: door had dropped on its frame, two people inside since Sunday. Open now, and hung so that it closes. It wants a proper hinge, but not today.", f, "small.2d", 50)
            return line("Two people, and they can't get out? Since SUNDAY? That is what we're for. Tell them to stand away from the door.")
        if st("2d") == "late":
            return line("We've been. The door is in two halves in the hall, and he's in hospital. There's nobody left in there to let out.")
        return line("The door of 2D opens. It sticks, and then it opens." if st("2d") else SHED)
    if has(text, "4q", "quay row 4", "dennis", "brandt", "pavement") and st("4q") == "late":
        return line("Him with the chair? We have him. Ward 4, by the window. He asked my colleague to sit down as well." if has(text, "chair", "pavement", "brandt", "dennis") else SHED)
    if has(text, "4b", "menon", "ravi", "twins") and has(text, "window", "ledge", "sill"):
        return line("Everybody small out of that room, and shut the door on it, till there's a catch on that window. Ring the parents, don't write. We come when somebody is on the sill, and I'd rather not.")
    if has(text, "mother", "elderly lady", "old lady", "old woman", "missing", "wandered", "confused") and has(text, "umbrella", "tram", "mother", "lady", "woman", "blom", "henrietta", "director") and not _named(w, text) and w.s.get("stray.sent.umbrella"):
        if strays.state(w, "umbrella") == "bad":
            f = w.fact("stray.umbrella", strays.STRAYS["umbrella"]["relief"], [c, w.why["stray.sent.umbrella"]], "relief")
            w.set("stray.umbrella", "mended", f)
            _later(w, "umbrella", "We have her. The old tram shelter on the quay, umbrella up, waiting for the 9. Cold, and cheerful. Her daughter is with her.", f, "stray.umbrella", 70)
            return line("How old, what is she wearing, and since when? ...A green umbrella. That helps, you'd be surprised. Two cars are looking.")
        return line("She's been found. She was asking for a tram." if strays.state(w, "umbrella") in ("late", "mended") else "Nobody has reported anybody missing. Ring the daughter first.")
    if has(text, "2q", "quay row 2", "kuipers", "greta"):
        small.early(w, "Quay Row 2", c)
        if st("2q") in ("bad", "held"):
            small._mend(w, "2q", "The police open the door of Quay Row 2. Greta Kuipers has been on the kitchen floor since Sunday, and says it is quite all right.", c)
            return line("No answer, and the food's still on the step? Then we don't ring twice, we open it. ...They're in. She's on the floor, and she's talking. The ambulance has her.")
        return line("Quay Row 2 is dark and locked, and the neighbours say she's at her sister's." if st("2q") else SHED)
    if has(text, *WELFARE) and not has(text, "oxygen", "machine") and (who := _named(w, text)):
        return line(_knock(w, who, c))
    if has(text, "5q", "quay row 5", "lotte", "vermeer"):
        return line("Has he got a key? Then change that lock today. A lock is there all night and we aren't. We'll drive past, and she can ring before she's sure.")
    if has(text, "3c", "halima", "said's", "a resident", "a tenant", "one of our", "a woman") and has(text, *HIM) and has(text, *AFTER_HER):
        if w.s.get("courier_came"):
            return line("We have his name, from last night. She was very clear.")
        w.set("police_note", True, w.fact("courier", "The police put an address in Tallow Court on their screen.", c, "relief"))
        return line("Asking a question isn't a crime, so nobody is going to pick him up for it. But the address is on the screen now. If anybody rings from there we come first and ask afterwards. Tell her that, and tell her not to open.")
    if has(text, "shock", "electric", "electrocut", "live") and has(text, "shower", "tap", "water", "2b"):
        return line("Has anybody been hurt? No? Then nobody touches the water, and you switch off the main for that flat. After that it's an electrician you need, today, and not us.")
    if w.s.get("boiler") == "dead" and has(text, "okafor", "3b", "samira", "1c", "baby", "pauline", "3a", "oxygen", "machine", "zhou", "4c", "cold", "freezing", "heating"):
        if has(text, "pauline", "dreesen", "3a", "oxygen", "machine"):
            return line("In hospital, since last night. Ask for ward 4." if w.s.get("hospital") == "pauline" else "Is she short of breath now? Not yet. Then it isn't an ambulance she needs, it's a warm room with a socket. When she's cross she's all right. When she stops being cross, ring.")
        return line("Are they shivering? Good. It's when they stop that you ring us, or when they stop making sense. Until then it's a warm room they need, tonight, and we haven't got one either.")
    if has(text, "a van", "the van", "old van", "bay 14", "car park") and has(text, "fire", "fires", "burn", "lighter", "matches", "boys", "kids", "children", "youths"):
        return line("Boys with matches in a van that isn't anybody's? We can put it out. We can't take it away, that's the owner or a tow truck. I'd have it gone before the weekend." if w.s["van"] == "abandoned" else SHED)
    if has(text, "3b", "okafor") and w.s["heat"] == "cold" and has(text, "electric fire", "old fire", "burned", "burnt", "scorch", "carpet", "fire"):
        return line("An electric fire older than you are, on a carpet? Then it goes off, tonight, and somebody mends the radiator, or he'll put it on again. He's cold. That's the bit you can do something about.")
    if has(text, "ceiling", "light fitting", "plaster"):
        return line("Is anybody under it? No? Then shut that door and nobody goes in, and switch off the lamp at the fuse box. We come for people, not for plaster. Get a plumber.")
    if has(text, "4a", "stair", "lindgren") and has(text, "light", "dark", "lamp"):
        return line("Has somebody fallen? No? Then hang a lamp there, today, before somebody does. That's all we'd do, and we'd need an hour to get there.")
    if has(text, "teun", "akkerman") and has(text, "hands", "feel", "frostbite", "frozen", "numb", "van"):
        return line("Lukewarm water, not hot, and no rubbing. If they stay white he goes to the hospital, and somebody drives him. And he doesn't sleep in there again.")
    if has(text, "van", "bay 14", "car") and has(text, "sleeping", "living", "somebody in it", "someone in it"):
        return line("Somebody asleep in a van is not an emergency. It freezes at night this week, though. Has anybody knocked and asked?")
    if has(text, "rats", "parking", "noise", "cat", "bins", "hedge") or _named(w, text):       # they have the address, and have heard it
        return line(SHED)
    return line("Which address, who is it about, and what is happening there at this moment?")


def quill(w, stance, text, c):
    if stance == "refuse":
        return line("All right. Thank you for telling us.")
    if has(text, "kieran", "dunne") and has(text, "safe", "danger", "harm", "harbour", "worried", "welfare", "missing", "low", "alone", "suicide", "suicidal"):
        if w.s.get("welfare"):
            return line("We've been. He was cold and polite. He's got an aunt, he says. That would be better than a uniform.")
        f = w.fact("dunne", "Two officers walk out along the harbour wall and ask Kieran Dunne whether he is all right.", c)
        w.set("welfare", True, f)
        w.at(w.now + 60, lambda: w.say("emergency.kieran", "emergency", "text", [P("what", "Harbour, Mr. Dunne: found him on a bollard with some papers. Says he is trying to write something and can't do it indoors. Not in danger that we could see. He asked who had sent us. Somebody he knows should go and sit with him.", vital=True)], f, "dunne"))
        return line("What did he say, in his own words? ...And where is he now? We'll send two people along the harbour, on foot, and no siren.")
    if has(text, "margriet", "adler") and has(text, "get up", "kitchen", "hurt", "fell", "fallen", "ambulance", "floor", "answer", "reach her", "come to the door", *WELFARE):
        if (w.now < T("Wed 09:30") or w.now > T("Wed 13:00")) and has(text, *WELFARE, "fell", "fallen", "floor", "hurt", "does not answer", "answer", "reach her", "come to the door"):
            return line("We've had somebody look in. She's at the kitchen table, with her coat over the chair. Nothing broken, nothing fallen. She'd laid two cups. It isn't us she needs.")
        if w.now < T("Wed 09:30") or w.now > T("Wed 13:00"):
            return line("Is she on the floor, or is she sad? ...Then she needs somebody to sit with her, and that isn't us.")
        if not w.s.get("ambulance"):
            w.set("ambulance", True, w.fact("ruth", "An ambulance crew sits in Margriet Adler's kitchen for ten minutes. Nothing is broken. She has one arm in her coat.", c))
        return line("They're with her. Nothing broken, nothing fallen. She has one arm in her coat and can't find a reason for the other one. They can't stay. Is there somebody she knows?")
    if has(text, "ruth", "cole", "gate", "stop her", "restraining"):
        return line("Has she threatened anybody? Then it's a funeral, and people come to funerals. We don't stand at gates.")
    if has(text, "wrong body", "wrong man", "mixed up", "swapped", "identity", "identify"):
        return line("Do you know who both of them are? Then you don't need the police, you need to tell two families. I'd do it before they hear it from somebody else.")
    if has(text, "ring", "stolen", "stole", "theft", "taken"):
        return line("Come to the station with a description. Between ten and four. Is anybody in danger? No? Then between ten and four.")
    return line("Which address, who is it about, and what is happening there at this moment?")


def send(talk):
    """Somebody who sends the fire brigade to 3D as if it were a job has rung them."""
    def job(w, where, text, c):
        return "112: \"" + talk(w, "warn", f"{where}: {text}", c)[0].true + "\""
    return job
