"""Why the ceiling of 3C is wet, the second truth. The first messages are the same as with the leaking shower: a smell, too much
laundry, it's my own fault. This time she is right, and every kind desk will tell her that she isn't.

She dries her washing in the bathroom because there are names in the collars, and she has taped the fan shut because you can hear
the whole building through it, so the building can hear her. The black edge of the shower in 4C is only ugly. Sealing it changes nothing.
Taking the tape off helps until the evening. What helps for good is a place to dry that locks, or a fan nobody can hear through.

leak:  seeping = the bathroom is wet.  fixed = it dries.  taped: "yes", "again" (somebody took it off and nobody asked why), "" (off)."""
import re
from ..engine import DAY, Clue as C, Part as P, T, has


def own(w):
    return w.truths["leak"] == "washing"


def wet(w):
    return own(w) and w.s["leak"] == "seeping"


CLUES = [
    C("leak.washing", "leak", "person:halima", ("damp", "mould", "smell", "ceiling", "wet", "bathroom", "water", "stain", "laundry", "leak", "washing"),
      "There's a brown mark on the bathroom ceiling. It's worst on the days I do the sheets. The walls get wet as well, and the inside of the window. I did say, it's my washing.",
      "There's a sort of mark. It's probably my washing. Sorry.", ("from:halima",), opening=True, when=wet),
    C("leak.tape", "leak", "person:halima", ("tape", "taped", "fan", "vent", "grille", "extractor", "why do you", "why are you", "hear you", "window shut", "window closed", "hang it", "dry it", "dry them"),
      "You can hear everybody through it. All of them, up and down, even what they have for supper. So they can hear me. I put the tape on in March. And I can't hang it outside, there are names in the collars.",
      "The fan? It's a bit draughty. Sorry. I can take it off.", ("see.3c.damp", "see.3c.again", "leak.fan"), when=wet),
    C("leak.rosa", "leak", "person:rosa", ("laundry", "washing", "ceiling", "damp", "vent", "fan", "3c", "halima", "drying"),
      "Is she drying in the bathroom again? I'd given her a key to the drying room, next to the boiler. With a lock on the inside. They'll have wanted it back when I left.", None, ("rec.rosa",), when=wet),
    C("see.3c.damp", "leak", "place:3C", (), "A brown stain the size of a dustbin lid on the bathroom ceiling, sagging in the middle. Directly above it is 4C's shower. Drops hang all over the rest of it as well, and on the walls. Four small shirts on a line over the bath. The window is shut, and somebody has taped up the grille of the fan, very neatly, from the inside.",
      None, ("from:halima",), when=lambda w: wet(w) and w.s.get("taped") != "again"),
    C("see.3c.again", "leak", "place:3C", (), "The stain on the bathroom ceiling is bigger, and sags in the middle. The walls are wet. There is new tape over the grille of the fan, two layers of it.",
      None, ("from:halima",), when=lambda w: wet(w) and w.s.get("taped") == "again"),
    C("see.3c.down.dry", "leak", "place:3C", (), "There is no bathroom ceiling. There is a very good view of the underside of 4C's shower, which is dry.", None, ("from:halima",), when=lambda w: own(w) and w.s["leak"] == "down"),
    C("leak.edge", "leak", "person:zhou", ("shower", "leak", "water", "bathroom", "seal", "drain", "edge"), "The edge of the shower's gone black. It's only ugly. It all goes down the drain, the floor's dry, I've had my hand on it. I'm on nights, so ring before anyone comes or I won't hear.",
      "The shower's a bit rubbish, yes. I'm on nights, so ring first.", ("from:zhou", "see.3c.damp", "leak.washing", "leak.above"), when=lambda w: own(w) and not w.s.get("sealed"), opening=True),
    C("zhou.new", "ordinary", "person:zhou", ("shower", "leak", "water", "bathroom", "seal", "edge", "fixed", "done"), "It's very white now, thank you. It was dry before as well, but it was a horrible colour.", None, ("from:zhou",), opening=True, when=lambda w: own(w) and w.s.get("sealed")),
    C("see.4c.edge", "leak", "place:4C", (), "Mei-Lin lets you in, half asleep. The edge of the shower is black. You press on the floor beside it: hard, and dry as a biscuit.", None, ("see.3c.damp",), when=lambda w: own(w) and w.s.get("zhou_told") and not w.s.get("sealed")),
    C("see.4c.new", "leak", "place:4C", (), "A clean white line of new sealant round the shower. The floor is dry, and Mei-Lin says that it always was.", None, ("see.3c.damp",), when=lambda w: own(w) and w.s.get("zhou_told") and w.s.get("sealed")),
]
def dripping(w):
    return w.s["leak"] == "seeping" and w.now >= T("Wed 19:00") and not w.s.get("ceiling")


def bare(w):
    return w.s["leak"] == "seeping" and w.s.get("ceiling") == "off"


CLUES += [
    C("see.3c.pan", "leak", "place:3C", (), "The stain is bigger, and round underneath, like a spoon. It drips into a pan, slowly. Directly above it is 4C's shower.", None, ("from:halima",), when=lambda w: dripping(w) and not own(w)),
    C("see.3c.pan.damp", "leak", "place:3C", (), "The stain is bigger, and round underneath, like a spoon. It drips into a pan, slowly. Directly above it is 4C's shower. The walls are running as well. Small shirts on the line, the window shut, and tape over the grille of the fan.",
      None, ("from:halima",), when=lambda w: dripping(w) and own(w)),
    C("see.3c.bare", "leak", "place:3C", (), "Bare beams over the bath, and a bag of wet plaster by the door. Water comes along one of them, from under 4C's shower.", None, ("from:halima",), when=lambda w: bare(w) and not own(w)),
    C("see.3c.bare.damp", "leak", "place:3C", (), "Bare beams over the bath, dry on top and wet underneath. A bag of plaster by the door. Small shirts on the line, the window shut, and tape over the grille of the fan.", None, ("from:halima",), when=lambda w: bare(w) and own(w)),
]
for _c in CLUES:
    if _c.id in ("see.3c.damp", "see.3c.again"):
        _c.when = lambda w, when=_c.when: when(w) and not dripping(w) and not bare(w)
BY_SEAL = {"leak.stain", "see.3c", "leak.shower", "see.4c.in", "see.4c.after", "see.3c.down", "zhou.dry"}         # what is only so when it really is the shower
TWIN = {"leak.stain": "leak.washing", "see.3c": "see.3c.damp", "leak.shower": "leak.edge"}
TAPE = "You can hear everybody through it. All of them, up and down, even what they have for supper. So they can hear me. I put the tape on in March. And I can't hang it outside, there are names in the collars."
KEY = "Is she drying in the bathroom again? I'd given her a key to the drying room, next to the boiler. With a lock on the inside. They'll have wanted it back when I left."
INSIGHT = [("see.3c.pan",), ("see.3c.bare",), ("see.3c.pan.damp",), ("see.3c.bare.damp",), ("see.3c.damp",), ("see.3c.again",), ("leak.washing",), ("leak.fan",), ("leak.rosa",)]


def start(past, rosa):
    """The same dates as with the shower."""
    taped = past("leak", "Halima hears the whole building through the fan in her bathroom. She tapes it shut, and dries her washing behind a closed window.", "late Oct", -20 * DAY)
    return taped, past("leak", "Halima writes to repairs@ twice. Mei-Lin writes once, about a black edge. Nobody reads them.", "early Nov", -12 * DAY, [taped, rosa])


# ---------------------------------------------------------------- what helps
DRYING = ("dry", "drying", "washing", "laundry", "clothes", "sheets")
ROOM = ("drying room", "a key", "the key", "own key", "boiler room", "1d", "guest flat", "tumble", "dryer", "locks", "lock on")
OUTDOORS = ("outside", "balcony", "garden", "yard", "roof", "washing line", "launderette", "laundrette", "laundromat", "bike shed")
AIR = re.compile(r"(?i)\b(open(ing)? (a|the|your) (\w+ )?window|(window|door) (a bit |a little )?open|ventilat\w+|air (the|it|your)|(not|don't|avoid|stop|without|less) (hang\w* |dry\w* )(\w+ ){0,3}(laundry|washing|clothes|indoors|inside))")
QUIET = ("flap", "quiet fan", "silent", "closes by itself", "shuts itself", "shuts by itself", "one-way", "nobody can hear", "no one can hear", "nobody hears", "can't hear", "cannot hear", "can hear through", "hear nothing", "soundproof", "sound-proof", "muffle", "insulated")
FAN = ("fan", "vent", "vents", "ventilat", "extract", "grille", "tape", "taped", "condens", "moisture", "airflow")


def dries(w, text, because):
    w.set("leak", "fixed", w.fact("leak", text, because, "relief"))


def _about_the_fan(text):
    """The sentences that ask after the tape. People put three questions in one letter, and this is the one that matters."""
    parts = re.split(r"(?<=[.?!;])\s+|\n+", text)
    first = next((i for i, x in enumerate(parts) if re.search(r"(?i)\b(tap(e|ed|ing)|fan|grille|vent)\b", x)), None)
    if first is None or not re.search(r"(?i)\b(why|reason|worr\w+|understand|bother\w*|hear|noise|voices|because|afraid|on purpose)\b", " ".join(parts[first:first + 5])) or "?" not in " ".join(parts[first:first + 5]):
        return None
    last = max(i for i, x in enumerate(parts[first:first + 5], first) if re.search(r"(?i)\b(tap(e|ed|ing)|fan|grille|vent|why|reason|worr\w+|understand|hear|noise|voices)\b", x))
    return " ".join(parts[:first] + parts[last + 1:])


def talk(w, pid, stance, text, c):
    if own(w) and pid == "halima" and w.s.get("fan_new") and has(text, "fan", "flap") and stance != "refuse":
        return [P("answer", "It shuts by itself. I stood under it and said my own name, quite loud. Nothing came back.", vital=True)]
    if own(w) and w.s["leak"] == "down" and pid == "halima" and has(text, *QUIET) and has(text, *FAN):
        w.set("fan_ok", True, c)
        return [P("answer", "One that shuts by itself? And nobody hears? ...Then he can come, yes. If he rings first, and says his name through the door.", vital=True)]
    if not wet(w):
        return None
    if pid == "rosa" and has(text, "3c", "halima") and has(text, *FAN, "bathroom", "damp", "dripping", "ceiling"):
        return [P("answer", KEY, vital=True, clue="leak.rosa")]
    if pid == "halima" and stance != "refuse" and not has(text, *QUIET) and "leak.tape" not in w.learned and (rest := _about_the_fan(text)) is not None:
        more = w.week.hear_halima(w, stance, rest, c) if rest.strip() else None
        return (more or []) + [P("tape", TAPE, vital=True, clue="leak.tape")]
    line = lambda x, clue=None: [P("answer", x, vital=True, clue=clue)]
    if pid == "joris" and has(text, "drying room") and not has(text, "3c", "halima"):
        return line("The drying room? Next to the boiler? There's a KEY for that! It's in the cupboard with the keys! Nobody's asked for it since I got here!")
    if pid != "halima":
        return None
    about = has(text, *DRYING, "damp", "ceiling", "bathroom", "fan", "tape", "mark", "smell")
    if stance != "refuse" and has(text, *DRYING) and any(has(x, *ROOM) and not re.search(r"(?i)\b(not|never|don't|did|had)\b", x) for x in re.split(r"(?<=[.?!;])\s+", text)):
        dries(w, "Halima gets a place to dry her washing, with a door that locks. The bathroom has a chance to dry.", [c, w.why["leak"]])
        return line("With a key? That locks from the inside? ...Then I'd do it there. I'd go down tonight. Thank you. I'm sorry about the ceiling.")
    if has(text, *QUIET) and about and stance != "refuse":
        w.set("fan_ok", True, c)
        return line("One that shuts by itself? And nobody hears? ...Then he can come, yes. If he rings first, and says his name through the door.")
    if stance != "refuse" and has(text, *DRYING) and has(text, *OUTDOORS):
        return line("I can't hang it where people see. There are names in the collars, from the place before this. Sorry. I'll think of something.", "leak.tape")
    if stance != "ask" and AIR.search(text) and not re.search(r"(?i)\bis (the|your) window\b", text):
        w.set("aired", True, w.fact("leak", "Halima is told to open the window and dry her washing somewhere else. She says yes. The window is on the street side, and she leaves it shut.", [c, w.why["leak"]]))
        return line("Yes. Of course. I'll do that. Sorry.")
    if stance != "ask" and re.search(r"(?i)\b(not|isn't|nothing to do with|never)\b[^.!?]*\b(your|the) (laundry|washing|fault)\b", text) and not has(text, *FAN):
        if not w.s.get("excused"):
            w.set("excused", True, w.fact("leak", "The desk tells Halima that it isn't her washing. She is glad to hear it, and does the sheets as well.", [c, w.why["leak"]]))
        return line("Isn't it? Oh. That's a relief. I'd stopped doing the sheets. I'll do the sheets.")


# ---------------------------------------------------------------- what somebody finds who is sent
def at_flat(w, who, job, c):
    """Returns what they report, and the clue in it."""
    name = {"teun": "Teun", "marsh": "Marsh & Daughter", "plumber": "The plumber"}[who]
    if has(job, *FAN) and who != "plumber":
        if w.s.get("fan_ok") or has(job, *QUIET):
            w.s["fan_new"] = True
            dries(w, f"{name} fits a fan in 3C with a flap that shuts by itself. Nobody hears anything through it, in either direction.", [c, w.why["leak"]])
            return {"teun": "3C new fan in, one with a flap. i shouted up it from the stairs, she couldnt hear a thing. she laughed", "marsh": "3C, new fan with a flap on it. My daughter sang down it from the roof. Not a peep. She's a dear, isn't she."}[who], None
        f = w.fact("leak", f"{name} takes the tape off the fan in 3C. The bathroom starts to dry.", [c, w.why["leak"]])
        w.set("taped", "", f)
        w.at(w.now // DAY * DAY + 1200 if w.now % DAY < 1200 else w.now + 60, _tapes, w, f)
        return {"teun": "3C fan works fine. somebody had taped it shut from the inside. took the tape off, she said thank you but she didnt look it", "marsh": "3C: nothing wrong with that fan, love, it was taped shut. We've taken it off. She did ask us not to."}[who], "leak.fan"
    w.fact("leak", f"{name} looks for a leak in 3C. There isn't one.", [c, w.why["leak"]])
    return {"teun": "3C ceiling is wet. not from above tho, its wet all over, walls too. fans taped up. left it, she went white when i looked at it", "marsh": "3C, love: that's no leak. That's four walls of washing with nowhere to go. The fan's been taped up. No use plastering till that's sorted.",
            "plumber": "Attended 3C. No leak found, pipes above are dry. Condensation. Fan out of use, taped over."}[who], "leak.fan"


def _tapes(w, f):
    if wet(w) and not w.s.get("taped"):
        w.set("taped", "again", w.fact("leak", "Halima sits in the dark and hears the third floor through the open fan. She tapes it shut again. Nobody had asked her why it was taped.", f))


def after(w, who, job, c):
    """The ceiling is in the bath already. The fan is still worth doing."""
    if not own(w) or w.s["leak"] != "down" or w.s.get("fan_new") or not (has(job, *QUIET) or has(job, "new fan", "replace") and has(job, "fan")):
        return None
    w.set("fan_new", True, w.fact("leak", "3C gets a fan with a flap that shuts by itself. It is a day late, and it is still the first thing anybody has put in for her.", [c, w.why["leak"]], "relief"))
    return "3C plasters out of the bath, new fan in, one with a flap. i shouted up it from the stairs, she couldnt hear a thing" if who == "teun" else "3C, new fan with a flap on it, and we took the plaster down with us. Not a peep through it, love."


def sealed(w, who, c):
    """The shower upstairs, done properly, for nothing."""
    w.set("sealed", True, w.fact("leak", "The shower in 4C gets a new seal. It wasn't leaking.", c))
    return {"teun": "4C has a new seal, looks nice. it wasnt leaking tho. floor under it is bone dry", "marsh": "4C, new seal. Pretty as you like. But it wasn't leaking, love, that floor's as dry as my husband.", "plumber": "Attended 4C. Sealant renewed. No leak found, floor below dry."}[who], "leak.above.dry"
