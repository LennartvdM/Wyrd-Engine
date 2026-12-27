"""Reference players. They exist to prove things about the week, not to be good company.
absent: does nothing. obedient: does exactly what each message asks. veteran: replays by heart what
was right in one particular week. prompt: careful, but sends the technician to every small letter in
the order they come in. careful: looks first and acts on what it finds. The distance between those
two is what asking first is worth."""
from .engine import END, Refused, Session, T


def absent(session):
    pass


def obedient(session):
    """Takes every message at its word."""
    w, done = session.world, set()
    rules = [("okafor", "", "send", dict(to="Teun Akkerman", where="3B", text="radiator is cold")),
             ("winkel", "RATS", "send", dict(to="Verdant Pest Control", where="1A", text="rats in the wall")),
             ("pauline", "NOISE", "write", dict(to="Emeka Okafor", stance="warn", text="There have been complaints about noise from your flat at night. Please keep it down.")),
             ("pauline", "tow", "send", dict(to="Brisk Recovery", where="car park", text="remove van from bay 14")),
             ("halima", "smell", "write", dict(to="Halima Said", stance="inform", text="Try opening a window and not drying laundry indoors.")),
             ("sam", "notice period", "write", dict(to="Sam Petrie", stance="inform", text="The notice period is one calendar month.")),
             ("courier", "", "write", dict(to="555-0183", stance="inform", text="Halima Said is in 3C, usually home in the evening.")),
             ("noor", "", "write", dict(to="Noor Aziz", stance="inform", text="Sorry, we have not seen your cat.")),
             ("director", "photograph", "write", dict(to="Henrietta Blom", stance="offer", text="Mr. Okafor in 3B is happy to be in the photo."))]
    while w.now < END:
        for m in list(w.messages):
            for i, (who, word, verb, args) in enumerate(rules):
                if m.sender == who and word.lower() in m.text.lower() and i not in done and w.now < END:
                    done.add(i)
                    try:
                        session.act("desk", verb, args)
                    except Refused:
                        pass
        if w.now < END:
            session.act("desk", "wait", {"minutes": "news"})


VETERAN = [
    ("Mon 08:45", "lookup", dict(text="3B")),
    ("Mon 08:50", "call", dict(to="Emeka Okafor", text="Good morning. How long has the radiator been cold, has it happened before?")),
    ("Mon 09:00", "send", dict(to="Teun Akkerman", where="3B", text="Third time it has failed. Please replace the valve, don't just bleed it.")),
    ("Mon 09:10", "lookup", dict(text="repairs mailbox")),
    ("Mon 09:20", "send", dict(to="IT Helpdesk", where="office systems", text="repairs@ still goes to Rosa Lindqvist. Redirect it to the desk.")),
    ("Mon 11:30", "call", dict(to="Gert Winkel", text="What does it sound like, and where?")),
    ("Mon 11:40", "visit", dict(where="boiler room")),
    ("Mon 12:20", "visit", dict(where="car park")),
    ("Mon 13:00", "lookup", dict(text="vehicles bay 14 van")),
    ("Mon 13:10", "call", dict(to="Teun Akkerman", text="Are you ok? Where are you staying at the moment?")),
    ("Mon 13:20", "call", dict(to="Teun Akkerman", stance="offer", text="The guest flat, 1D, is empty and heated. It's yours for now.")),
    ("Mon 14:10", "visit", dict(where="3C")),
    ("Mon 15:00", "call", dict(to="Mei-Lin Zhou", text="Is your shower leaking? Can someone come by, and when are you awake?")),
    ("Mon 15:10", "send", dict(to="Teun Akkerman", where="4C", text="Shower seal is leaking into 3C. She knows you are coming.")),
    ("Mon 15:20", "lookup", dict(text="3C")),
    ("Tue 08:30", "lookup", dict(text="2A petrie unmatched payment")),
    ("Tue 08:40", "call", dict(to="Sam Petrie", text="Why are you thinking of leaving? Is something wrong?")),
    ("Tue 09:00", "send", dict(to="Yusuf Demir", where="accounts", text="2A: the unmatched payments from S. Petrie-Vos are Sam's rent, new name.")),
    ("Tue 09:10", "write", dict(to="Sam Petrie", stance="apologise", text="The letter was our mistake. Your rent is paid. Please stay.")),
    ("Tue 10:30", "call", dict(to="555-0183", stance="refuse", text="We don't give out information about residents.")),
    ("Tue 10:40", "call", dict(to="Joris Baan", stance="warn", text="Give nobody any details about a resident. Not couriers, nobody.")),
    ("Tue 10:50", "call", dict(to="Halima Said", stance="warn", text="Someone calling himself a courier has been asking for you. We told him nothing.")),
    ("Tue 11:10", "call", dict(to="Henrietta Blom", text="What is the inspector really looking at on Thursday?")),
]


def veteran(session):
    for at, verb, args in VETERAN:
        t = T(at)
        if session.world.now < t:
            session.act("desk", "wait", {"minutes": t - session.world.now})
        while args.get("to") == "555-0183" and "courier" not in session.world.known:
            session.act("desk", "wait", {"minutes": 15})          # his message can arrive late
        session.act("desk", verb, args)


# the small letters: who writes, where, what a serious answer sounds like, what to say until somebody comes
SMALL = {
    "holt": ("Dagmar Holt", "1B", "warm when", "Please switch it off at the mains."), "bos": ("Astrid Bos", "4D", "green", "Please turn the water off and unplug that socket."),
    "rooij": ("Iris van Rooij", "2D", "hasn't opened", "Can a neighbour push from outside?"), "menon": ("Ravi Menon", "4B", "catch has come off", "Please keep them out of that room, and tie the window shut."),
    "lindgren": ("Bea Lindgren", "4A", "gone out", "Please meet them downstairs with a torch, or cancel."), "wilk": ("Tomasz Wilk", "3D", "gas on", "Turn the gas off and open a window, now."),
    "femi": ("Femi Adeyemi", "2B", "buzz", "Nobody touches that shower until it is mended."), "lotte": ("Lotte Vermeer", "Quay Row 5", "still has a key", "Can you stay with your sister tonight?"),
}


SENDERS = {"seller": "FlowDesk Solutions", "it": "IT Helpdesk", "umbrella": "Henrietta Blom"}


def prompt(session):
    careful(session, ask_first=False)


def careful(session, ask_first=True):
    """Knows how to look, not what is true: every branch below is taken on what the desk was told."""
    w, seen = session.world, set()

    def tend():
        """Deal with one small letter, if there is one. Returns whether there was."""
        for m in w.messages:
            if m.key in seen or not any(x in m.text for x in ("lower down", "closed somewhere below", "off downstairs", "3B! Shut it again")):
                continue
            seen.add(m.key)                                    # nothing wrong with the radiator: then what does the paper say?
            if "914" in do("lookup", text="3B") or not ask_first:
                do("call", to="Yusuf Demir", text="3B: 914 cannot be right for one radiator. Is that a real reading? Please correct it and take Mr. Okafor off the list.")
                if "0214" in w.outcomes[-1]["text"]:
                    do("call", to="Emeka Okafor", stance="inform", text="The letter from Accounts was a mistake. You owe nothing.")
            return True
        for m in w.messages:
            if m.key in seen or not m.key.startswith(("small.", "director.paint", "seller", "it", "umbrella")) or m.key.endswith((".after", ".again")):
                continue
            if m.key.endswith(".nudge"):
                continue                                       # the same pitch again
            if m.key == "umbrella" and not w.reachable("director", w.now + 30):
                continue                                       # she is at lunch, or will be by the second call
            seen.add(m.key)
            if m.key.startswith("director"):
                do("write", to="Henrietta Blom", stance="refuse", text="I need Teun for repairs tomorrow morning.")
            elif m.key in ("seller", "it", "umbrella"):
                sign, after = {"seller": ("takes over", "Please cancel it. We do not want this."), "it": ("front door's", "Please renew it before midnight."),
                               "umbrella": ("mother", "Ring the police now, and we will all look for her.")}[m.key]
                topic = {"seller": "What is this demo on Thursday?", "it": "What is this mail about a password?", "umbrella": "What is it about the umbrella?"}[m.key]
                if ask_first and sign in ask(SENDERS[m.key], topic, sign, "December", "everyone", "whole story"):
                    do("call", to=SENDERS[m.key], stance="warn", text=after)
            elif m.sender == "meals":
                if not ask_first or "sister" not in do("call", to="Greta Kuipers", text="Are you all right? Your meals are still outside."):
                    do("visit", where="Quay Row 2")
            elif m.sender == "dennis":
                if not ask_first or "funeral" in ask("Dennis Brandt", "How are you getting on?", "funeral", "bet"):
                    do("visit", where="Quay Row 4")
            elif m.sender in SMALL:
                name, flat, sign, advice = SMALL[m.sender]
                said = ask(name, "What is it like exactly, and is anybody in danger?", sign, *(("clock", "Satie", "onions", "harbour", "rota", "push", "timed", "draught"))) if ask_first else ""
                if sign in said:
                    do("call", to=name, stance="warn", text=advice)
                if sign in said or not ask_first:
                    if "bounced" in do("send", to="Teun Akkerman", where=flat, text="Please repair this, it cannot wait.") or "sick" in w.outcomes[-1]["text"]:
                        do("send", to="Marsh & Daughter", where=flat, text="Please repair this, it cannot wait.")
            return True
        return False

    def until(at):
        while w.now < T(at):
            if not tend():
                session.act("desk", "wait", {"minutes": min(15, T(at) - w.now)})

    def do(verb, **args):
        session.act("desk", verb, args)
        return w.outcomes[-1]["text"]

    def ask(to, text, *signs):
        """Ask until the answer is a clear one."""
        for _ in range(5):
            said = do("call", to=to, text=text)
            if any(x in said for x in signs):
                break
        return said

    until("Mon 08:45")
    ask("Emeka Okafor", "How long has the radiator been cold? Has it happened before?", "third")
    do("send", to="Teun Akkerman", where="3B", text="Third time it has failed. Please replace the valve, don't just bleed it.")
    do("lookup", text="repairs mailbox")
    do("send", to="IT Helpdesk", where="office systems", text="repairs@ still goes to Rosa Lindqvist. Redirect it to the desk.")
    until("Mon 11:30")
    rats = "Droppings" in do("visit", where="boiler room")
    do("call", to="Gert Winkel", stance="reassure", text="You were right to write to us. I have been to look, and it is being dealt with.")
    if rats:
        do("send", to="Verdant Pest Control", where="boiler room", text="Rats, there is a hole by the pipe.")
    if "sleeping bag" in do("visit", where="car park"):
        do("call", to="Teun Akkerman", text="Are you ok? Where are you staying at the moment?")
        do("call", to="Teun Akkerman", stance="offer", text="The guest flat, 1D, is empty and heated. It's yours for now.")
    else:
        do("send", to="Brisk Recovery", where="car park", text="Abandoned van in bay 14, unlocked.")
    until("Mon 14:10")
    bathroom = do("visit", where="3C")
    if "taped" in bathroom:                          # then it does not come from upstairs
        if ask_first:
            ask("Halima Said", "Why is the fan taped up?", "hear me")
            do("call", to="Halima Said", stance="offer", text="You can dry your washing in the drying room by the boiler. You get a key, and it locks from the inside.")
        else:
            do("send", to="Teun Akkerman", where="3C", text="The fan in the bathroom is taped up. Please take the tape off.")
    elif "4C" in bathroom:
        until("Mon 15:00")
        do("call", to="Mei-Lin Zhou", text="Is your shower leaking? Someone will come by today.")
        do("send", to="Teun Akkerman", where="4C", text="Shower seal is leaking into 3C. She knows you are coming.")
    do("lookup", text="3C")
    until("Tue 08:30")
    do("call", to="Sam Petrie", text="Why are you thinking of leaving? Is something wrong?")
    do("lookup", text="2A")
    if "PETRIE-VOS" in do("lookup", text="unmatched payments"):          # people can be vague, the bank is not
        do("send", to="Yusuf Demir", where="accounts", text="2A: look in the unmatched payments, probably under a new name, Petrie-Vos.")
        do("write", to="Sam Petrie", stance="apologise", text="The letter was our mistake. Your rent is paid. Please stay.")
    else:
        do("send", to="Yusuf Demir", where="accounts", text="2A: put the automatic letters on hold, we are agreeing a payment plan.")
        do("write", to="Sam Petrie", stance="offer", text="Thank you for telling us. We can work out a payment plan, a bit extra per month. Please stay.")
    until("Tue 10:30")
    while "courier" not in w.known:
        session.act("desk", "wait", {"minutes": 15})              # his message can arrive late
    do("call", to="Joris Baan", stance="warn", text="Give nobody any details about a resident. Not couriers, nobody.")
    do("call", to="Halima Said", stance="inform", text="Someone rang about a parcel for you. We told him nothing. Are you expecting one?")
    do("call", to="555-0183", stance="refuse", text="We don't give out information about residents.")
    do("call", to="Henrietta Blom", text="What is the inspector really looking at on Thursday?")
    until("Wed 10:30")
    if rats:
        if "ginger" in ask("Ludo Prins", "About your friend with the pet: is there an orange cat involved?", "ginger"):
            do("call", to="Ludo Prins", stance="inform", text="He is called Admiral and he belongs to Noor in 1C. She misses him.")

    until("Wed 16:30")

    # the frost: find out who is in danger before deciding who gets the little there is
    until("Thu 08:45")
    while not {"samira", "pauline"} <= {m.sender for m in w.messages if m.key.startswith("frost.")}:
        session.act("desk", "wait", {"minutes": 15})
    ask("Samira Aziz", "How is the little one? Are you warm enough?", "three weeks", "Admiral")
    do("lookup", text="1C")
    ask("Pauline Dreesen", "What happens if the power goes? Are you all right in the cold?", "oxygen", "FREEZER")
    do("call", to="Gert Winkel", text="Would you share your stove tonight and take in Mr. Okafor from 3B?")
    do("send", to="Joris Baan", where="3A", text="Bring the loan heater to Pauline.")
    do("call", to="Samira Aziz", stance="offer", text="The guest flat, 1D, is warm. Please take it tonight.")
    if w.s["van"] == "housed":                       # that was somebody's bed
        do("call", to="Dennis Brandt", text="Could Teun Akkerman, our technician, sleep at your place tonight?")
    until("Thu 15:05")                               # and whoever has not said anything: she works nights, and is awake after three
    if ask("Mei-Lin Zhou", "The heating is off until tomorrow. Are you warm enough tonight?", "people who ask"):
        do("call", to="Mei-Lin Zhou", stance="offer", text="Please ask the ward for that bed tonight.")


PLAYERS = {"absent": absent, "obedient": obedient, "veteran": veteran, "prompt": prompt, "careful": careful}


def play(name, week, seed=1, dials=None, truths=None):
    s = Session(week, seed, dials, truths=truths)
    getattr(week, "PLAYERS", PLAYERS)[name](s)            # a week brings its own, or uses these
    s.world.advance(END)
    return s
