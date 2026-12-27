"""Why it is cold in 3B, the second truth. The first messages are the same as with the worn valve: third time, no hurry, I did write.
But nothing is broken. Somebody in Accounts typed 0914 for 0214, the system put 3B on a list, and on Saturday the caretaker shuts
what is on the list. Everybody does their job. Sending somebody to repair the radiator finds a radiator with nothing wrong with it.

heat:  cold = the tap is shut.  bled = open, but still on the list: the next round shuts it again.  fixed = open, and it stays open."""
import re
from ..engine import DAY, REQUEST, Clue as C, Part as P, has

BILL = ("list", "arrears", "914", "account", "accounts", "bill", "owe", "owes", "owed", "owing", "debt", "outstanding", "behind", "paid", "payment", "reading", "meter", "money")
SHUT_OFF = ("tap", "cellar", "shut", "shut off", "turned off", "cut off", "supply", "arrears list", "arrears", "the list", "a list", "914")


def off(w):
    return w.truths["heat"] == "list"


def third(w):
    """'It's the third time' says what is wrong with a valve. It does not say what is wrong with a list."""
    return "heat.thrice" if off(w) else "heat.third"


def flat(w):
    return "see.3b.letter" if off(w) else "see.3b"


def shut(w):
    return off(w) and w.s["heat"] == "cold"


def _frozen(w):
    return w.s.get("boiler") == "dead"


CLUES = [
    C("heat.thrice", "heat", "person:okafor", ("radiator", "heat", "cold", "warm", "again", "before", "valve", "how long", "since"),
      "Well, it's the third time. Rosa saw to it in September, and I wrote to the repairs address in October. There was a letter from Accounts too, but that will be something else.",
      "It's been before, yes. I did mention it. I don't like to go on about it.", ("from:okafor",), opening=True, when=shut),
    C("okafor.letter", "heat", "person:okafor", ("letter", "account", "accounts", "bill", "money", "owe", "pay", "paid", "arrears", "914", "meter", "reading"),
      "Nine hundred and fourteen, it says. For heating. I have one radiator. I sent them forty, and I've put the letter under the clock. I have always paid, you know.", None, ("heat.thrice", "see.3b.letter", "rec.3b.owes"),
      when=lambda w: off(w) and not w.s.get("struck")),
    C("see.3b.letter", "heat", "place:3B", (), "It is colder in here than on the landing. Mr. Okafor has his coat on, and offers you tea. There is an old electric fire with a brown mark on the carpet in front of it. A letter from Accounts is folded very small under the clock.",
      None, ("from:okafor", "noise.3b"), when=lambda w: shut(w) and w.s.get("heater_at") != "3B" and not w.s.get("okafor_away")),
    C("rec.3b.owes", "heat", "record:3B", ("3b", "okafor"),
      "E. Okafor, tenant since 1987. Next of kin: daughter Ngozi, 555-0190. Repairs this year: none recorded. Account: 914.00 outstanding, heating.", None, ("from:okafor", "noise.3b"), when=lambda w: off(w) and not w.s.get("struck")),
    C("rec.3b.square", "heat", "record:3B", ("3b", "okafor"),
      "E. Okafor, tenant since 1987. Next of kin: daughter Ngozi, 555-0190. Repairs this year: none recorded. Account: square, reading corrected this week.", None, ("from:okafor",), when=lambda w: off(w) and w.s.get("struck")),
    C("rec.arrears", "heat", "record:Arrears list", ("arrears", "list", "outstanding", "914", "supply"),
      "List of last Friday, to the caretaker: 3B, 914.00, heating. Step 3: close supply. Reading: estimated.", None, ("rec.3b.owes", "okafor.letter", "heat.nowater"), when=lambda w: off(w) and not w.s.get("struck")),
    C("rec.arrears.none", "heat", "record:Arrears list", ("arrears", "supply"), "List of last Friday, to the caretaker: nobody.", None, ("rec.3b.owes",), when=lambda w: not off(w) or w.s.get("struck")),
    C("heat.rosa.tap", "heat", "person:rosa", ("3b", "okafor", "valve", "radiator", "heat"),
      "3B? That's never the valve, love. That's his tap in the boiler room. I opened it in September. Accounts has a list, and whoever is on it gets shut off. I never shut anybody. I expect the new one does as he's told.", None, ("rec.rosa",), opening=True, when=off),
    C("joris.tap", "heat", "person:joris", ("3b", "okafor", "radiator", "arrears", "tap", "taps"),
      "3B? That's OFF! It's on the list! Accounts does the list, I do the taps! Every Saturday! It's the tidiest bit of my week!", "3B? That's off! All correct!", ("from:okafor", "heat.nowater"), when=shut),
    C("see.tap", "heat", "place:boiler room", (), "A row of sixteen little taps, one for each flat, all in line except one. That one is turned across, with a tag on a string: 3B. LIST. J.B. You turn it back, and something begins to tick.", None, ("cat.lock", "cat.rats", "heat.nowater", "heat.rosa.tap", "joris.tap"), when=lambda w: shut(w) and not _frozen(w)),
    C("see.tap.frost", "heat", "place:boiler room", (), "A row of sixteen little taps, one for each flat. One is turned across, with a tag on a string: 3B. LIST. J.B. You turn it back. Nothing happens, but then nothing is happening in any of them.", None, ("frost.dead", "heat.nowater"), when=lambda w: shut(w) and _frozen(w)),
]
BY_VALVE = {"heat.third", "heat.rosa", "see.3b", "rec.3b", "rec.3b.done"}          # what is only so when it really is the valve
INSIGHT = [("rec.arrears",), ("heat.rosa.tap",), ("joris.tap",), ("see.tap",), ("see.tap.frost",), ("heat.list",)]


def start(past, rosa):
    """The same three dates as with the valve. Returns (first, second, third)."""
    typed = past("heat", "Somebody in Accounts types 0914 for 0214. The system puts 3B on the list of people who do not pay for their heating.", "1 Sept", -77 * DAY)
    first = past("heat", "The supply of 3B is shut off, because of the list. Rosa opens the tap again, tells Accounts, and is told that it will be looked at.", "14 Sept", -64 * DAY, [typed])
    second = past("heat", "The new caretaker does his first round with the list, and shuts 3B. Mr. Okafor writes to repairs@, which nobody reads, and sends Accounts forty of the nine hundred. That opens the tap for a month.", "20 Oct", -28 * DAY, [first, rosa])
    return first, second, past("heat", "It is Saturday, and 3B is on the list. Joris shuts the tap. By ten it is cold upstairs.", "last Sat 18:10", -2 * DAY + 1090, [second])


# ---------------------------------------------------------------- opening, and shutting again
def opened(w, who, c, stays=False):
    if w.s["heat"] == "fixed":
        return
    if stays or w.s.get("struck"):
        w.set("heat", "fixed", w.fact("heat", f"{who} opens the tap of 3B, and this time it stays open.", [c, w.why["heat"]], "relief"))
        return
    if w.s["heat"] == "cold":
        w.set("heat", "bled", w.fact("heat", f"{who} opens the tap of 3B. The radiator gets warm. The name is still on the list.", [c, w.why["heat"]]))
        day = next((d for d in range(w.now // DAY + 1, 5)), None)
        if day is not None:
            w.at(day * DAY + 540, _round, w)


def _round(w):
    """He finds a tap open that ought to be shut, and puts it right."""
    if w.s["heat"] != "bled" or _frozen(w):
        return
    f = w.fact("heat", "Joris sees that the tap of 3B is open, looks at his list, and shuts it.", w.why["heat"])
    w.set("heat", "cold", f)
    w.say(f"tap.shut.{w.now}", "joris", "text", [P("what", "Somebody left a tap open in the boiler room! 3B! Shut it again! You're welcome!", vital=True, clue="joris.tap")], f, "heat")


def strike(w, c):
    """Off the list, and the caretaker is told."""
    if w.s.get("struck"):
        return
    f = w.fact("heat", "Accounts looks at the reading of 3B, and sees a nine that ought to be a two. Mr. Okafor comes off the list. He owes nothing.", [c, w.why["heat"]], "relief")
    w.set("struck", True, f)
    if w.s["heat"] == "bled":
        return opened(w, "Joris", f)
    t = w.now + 60 if 510 <= w.now % DAY < 990 else (w.now // DAY + (w.now % DAY >= 510)) * DAY + 540
    w.at(t, lambda: _joris_opens(w, f))


def _joris_opens(w, c, stays=False):
    if _frozen(w):
        return                                       # there is nothing behind the tap: see thaw
    if w.s["heat"] != "fixed":
        opened(w, "Joris", c, stays)
        w.say(f"tap.open.{w.now}", "joris", "text", [P("what", "3B is open! I crossed it off! I've kept the tag, it's a good tag!", vital=True)], w.why["heat"], "heat")


def thaw(w):
    """The boiler runs again, and the tap of 3B still has to be opened by somebody."""
    if off(w) and w.s["heat"] != "fixed" and (w.s.get("struck") or w.s.get("tap_told")):
        opened(w, "Joris", w.why["struck"] if w.s.get("struck") else w.why["tap_told"], stays=True)


def friday(w):
    """The bill is a thing of its own. A warm man can still be paying it."""
    if not off(w) or w.s.get("okafor_away") or w.s.get("bill_told"):
        return
    why = [w.why["struck"]] if w.s.get("struck") else [w.why["heat"]]
    w.harm("heat", "okafor", 1, "Mr. Okafor walks to the post office and sends another forty towards a bill that is wrong." + (" Nobody has told him." if w.s.get("struck") else ""), why)


# ---------------------------------------------------------------- what people hear
FIX = ("wrong", "mistake", "error", "typ", "check", "correct", "take him off", "take 3b off", "take it off", "taken off", "off the list", "remove", "reopen", "open", "estimate", "estimated", "cancel", "withdraw", "strike", "hold", "review", "look at the reading",
       "real reading", "cannot be", "can't be", "one radiator", "eighty-one", "81", "restore", "turn it back on", "back on", "put it on", "stop")
CHALLENGE = ("wrong", "mistake", "error", "typ", "correct", "take him off", "take 3b off", "take it off", "off the list", "estimate", "estimated", "cannot be", "can't be", "one radiator", "eighty-one", "real reading", "meter reading", "check the reading", "check the meter")
ASKING = re.compile(r"(?i)\b(please|can you|could you|would you|will you)\b")


def _doubts(text):
    """Somebody says that it cannot be right, or tells Accounts to do something about it. 'Has anything been stopped?' is only a question."""
    return any(has(x, *CHALLENGE) or has(x, *FIX) and ("?" not in x or ASKING.search(x)) for x in _sentences(text))


OPEN = re.compile(r"(?i)\b(open|re-?open|turn (it|that|the tap|3b|his \w+)?( back)? ?on|switch (it )?(back )?on|un-?shut|restore|put (it|3b|the heat\w*) back)\b")
STAY = re.compile(r"(?i)\b((leave|keep)\b[^.?!]*\bopen|stays? open|(do not|don't|never|stop|no longer)\b[^.?!]*\b(shut|shutting|close|closing|turn|list)\w*|cross\w* (it|him|3b)? ?off|take (it|him|3b) off)\b")
ABOUT = ("3b", "okafor", "emeka")


def _sentences(text):
    return re.split(r"(?<=[.?!;])\s+|\n+", text)


def talk(w, pid, stance, text, c):
    if pid == "accounts" and has(text, *ABOUT) and not has(text, "2a", "petrie", "vos"):
        return _accounts(w, stance, text, c)
    if not off(w):
        return None
    if pid == "accounts" and has(text, "arrears list", "the list", "arrears", "shut off", "supply") and not has(text, "2a", "petrie", "vos"):
        return _accounts(w, "ask" if stance == "ask" else stance, "3B " + text, c) if w.s.get("struck") else [P("answer", "The arrears list? It makes itself, on Fridays, and it goes to the caretaker. There's only one on it. 3B, 914.", vital=True, clue="heat.list")]
    line = lambda x, clue=None: [P("answer", x, vital=True, clue=clue)]
    about = has(text, *ABOUT, "tap", "the list", "arrears")
    if pid == "okafor" and w.s.get("struck") and stance != "ask" and has(text, *BILL, "letter", "mistake", "error", "nothing to pay"):
        if not w.s.get("bill_told"):
            w.set("bill_told", True, w.fact("heat", "Somebody tells Mr. Okafor that he owes nothing, and never did.", [c, w.why["struck"]], "relief"))
        return line("Two hundred and fourteen? And that's been paid? ...I had started to think it was me. One does, you know. Thank you. I'll take it out from under the clock.")
    if pid == "okafor" and not w.s.get("struck") and stance != "ask" and has(text, "owe", "bill", "letter", "accounts") and not has(text, "you must pay", "please pay"):
        return line("That's kind of you to say. But it has the number on it, you see, and a red line under the number. I'll wait until they say so.")
    if pid == "ngozi" and not w.s.get("okafor_away") and has(text, "bill", "list", "arrears", "shut off", "914", "accounts", "tap") and stance != "ask":
        return line("You turned off his heating. For money he didn't owe. And he told you it was no hurry. ...I'm glad you're the one who found it. Is he warm NOW?")
    if pid == "director" and not w.s.get("struck") and has(text, "arrears", "tenants", "residents", "people", "anyone") and has(text, "shut off", "cut off", "close supply", "close the supply", "heating off", "turned off"):
        return line("We do WHAT? Whose? Give me a name, not a principle.")
    if pid == "joris" and about and w.s["heat"] == "fixed" and has(text, *ABOUT):
        return line("3B? OPEN! It's off the list! I've kept the tag!")
    order = next((x for x in _sentences(text) if (has(x, *ABOUT, "tap") or about and re.search(r"(?i)\bit\b", x)) and (OPEN.search(x) or STAY.search(x)) and not has(x, "door", "window", "did you", "have you", "has anyone", "who") and ("?" not in x or REQUEST.search(x))), None)
    if pid == "joris" and stance != "refuse" and order:
        stays = any(STAY.search(x) for x in _sentences(text) if about)
        if stays:
            w.set("tap_told", True, c)
        if _frozen(w):
            return line("Open it? There's nothing IN it! It's ice! All right, it's open! Nobody will notice till Friday!") if stays else None
        w.at(w.now + 60 if 510 <= w.now % DAY < 930 else (w.now // DAY + 1) * DAY + 540, lambda: _joris_opens(w, c, stays))
        return line("Open it? But it's on the LIST! All right, you're the desk! And I leave it open?! All right!" if stays else "Open it? But it's on the LIST! All right, I'll open it! It's still on the list, mind! I do check!", "joris.tap")
    if pid == "teun" and w.s.get("tap_offer") and w.s["heat"] == "cold" and not _frozen(w) and (has(text, "yes", "please", "go ahead", "boiler room", "do that", "open it", "have a look") and not has(text, "don't", "do not", "not now")):
        w.s["tap_offer"] = False
        return line({True: "ok. going down now", False: "ok. it's on the list. my list, not that one"}[_teun(w, c)])
    if pid == "teun" and stance == "ask" and w.s["heat"] == "fixed" and not _frozen(w) and has(text, *ABOUT):
        return line("3B? never was the valve. somebody had shut his tap")
    if pid == "director" and any(has(x, *ABOUT) and has(x, *SHUT_OFF) for x in _sentences(text)) and stance != "refuse" and not w.s.get("struck"):
        strike(w, c)
        return line("We shut off a man of EIGHTY-ONE? In November? Over a LIST? Who made this list? ...Don't answer that. He is off it. I have told Yusuf. I have told Yusuf twice.")


def _teun(w, c):
    """Down to the boiler room, as the next thing he does."""
    todo = w.s.setdefault("teun_list", [])
    todo.insert(0, ("boiler room", "open the tap for 3B", c))
    if w.s.get("teun_busy"):
        return False
    w.s["teun_busy"] = True
    w.at(w.now + 30, w.week._teun_next, w)
    return True


def _accounts(w, stance, text, c):
    if not off(w):
        return [P("answer", "3B? Square to the cent. Has been since 1987. I wish they were all like that.", vital=True)] if has(text, *BILL) else None
    if w.s.get("struck"):
        return [P("answer", "3B is square. It was a two. I have looked at it four times now and it goes on being a two.", vital=True)]
    if stance != "refuse" and _doubts(text) and has(text, *BILL, "heating", "tap", "shut", "supply"):
        strike(w, c)
        return [P("answer", "3B, 0914. ...That's an estimate on top of a typing error. It's 0214, and he paid that in August. Somebody typed that, and it was me. He's off the list. I've told Joris to open it. Will you tell him he owes nothing? I'd rather not ring.", vital=True, clue="heat.list")]
    return [P("answer", "3B? 914 behind, on the heating. It's been on the list since September. The list goes to the caretaker by itself, on Fridays. I only see the total.", vital=True, clue="heat.list")]


# ---------------------------------------------------------------- what somebody finds who is sent
def at_flat(w, who, job, c):
    """The radiator is fine. Returns what they report, and what it costs them to have looked: always the smaller amount."""
    if has(job, "tap", "cellar", "boiler room"):
        opened(w, {"teun": "Teun", "dekker": "Dekker", "marsh": "Marsh & Daughter"}[who], c)
        return {"teun": "3Bs radiator is fine, the tap downstairs was shut. had a tag on it, LIST. opened it, its getting warm", "dekker": "Attended 3B. Radiator sound. Supply had been closed at the tap, tagged LIST. Opened.", "marsh": "3B, nothing wrong with it, his tap was shut. Tag on it said LIST. We opened it, love. What list?"}[who]
    w.s["tap_offer"] = True
    w.fact("heat", "Somebody comes to repair the radiator of 3B. There is nothing wrong with the radiator.", [c, w.why["heat"]])
    return {"teun": "nothing wrong with 3Bs radiator, valves good. pipe is stone cold tho, nothing coming up. somebodys shut it lower down. want me to look in the boiler room?", "dekker": "Attended 3B. Valve sound, not replaced. No water reaching the flat. Supply is closed somewhere below. Call-out charge only.",
            "marsh": "3B, that valve is good for ten years. There's just no water coming up, love. Somebody's shut it off downstairs."}[who]


def in_cellar(job):
    return has(job, *ABOUT, "tap", "taps", "supply", "shut off", "closed off", "turned off", "heating", "radiator", "pipe")
