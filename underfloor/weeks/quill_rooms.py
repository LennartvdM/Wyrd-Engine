"""Moments in the funeral week when somebody has to be in the room.

They come in at short notice, they overlap, and there are only five people who can go: the desk itself, Nell, Bram,
Tobias and Ines. Going yourself is always good enough. Whether somebody else is depends on who they are and on what is
really going on, and the letter is the same either way.

A room: who asks, where, the letter, when it comes, when it is too late, what happens then, and per person what they
make of it. A person's entry is a text (good), or (harm, text), or a function of the world that gives one of those.
"""
import re

from ..engine import Part as P, T, has, show

LASTS = 90                                                # how long somebody you send is gone


def by(key, value, yes, no):
    """One thing in one version of the week, another in the other."""
    return lambda w: yes if w.truths[key] == value else no


ROOMS = {
    # Tuesday after lunch: three at once
    "road": dict(still="She's still there. She has crossed to the near side. Is somebody coming?",
        after=(by("ruth", "companion", "She takes sugar. I never knew that. She's gone home now.", "She's gone. I should like to stop looking out of the window now."), by("ruth", "companion", "Clara has asked me who that was. I said a neighbour. Clara knows all the neighbours.", "She rang the BELL. I haven't been downstairs since.")),
        who="margriet", place="Adler house", at="Tue 13:30", until="Tue 14:30", channel="voicemail",
        letter="There is a woman across the road. She has been standing there since noon. Clara comes home at half past two. I should like somebody here before that.",
        nobody=by("ruth", "companion", (2, "Clara comes home and asks the woman across the road what she wants. The woman says: to look at his house. Margriet hears it through the window."),
                  (2, "Ruth Cole rings the bell at half past two. Clara opens. The neighbours come out to look.")),
        desk=by("ruth", "companion", "Margriet has not waited for you. The woman is in the kitchen, on the other chair, with her coat on. Nobody is speaking, and nobody wants to stop. You walk her to the bus before Clara is back.",
                "Across the road stands a woman in blue with a key in her hand, which does not fit any more. You stand next to her until the bus comes. She tells you when they are getting married."),
        quill=by("ruth", "companion", "Tobias offers her his arm and calls her Mrs. Cole. They go twice round the park. He does not ask, and is proud of it all week.",
                 "Tobias says good afternoon to her in a voice nobody has ever contradicted. She goes home."),
        bram=by("ruth", "companion", (2, "Bram parks the hearse in front of the widow's door and calls across the road whether she's on the LIST."),
                "Bram parks the hearse across her view, gets out, and eats a bun. After ten minutes she leaves."),
        ines=by("ruth", "companion", (1, "Ines asks the woman for a lovely memory, for the file. She gives one. Ines puts it in the text for Wednesday, and Clara reads it."),
                (1, "Ines listens to her for an hour and believes every word. Margriet has to ring twice more.")),
        nell="Nell stands next to her and says nothing for half an hour. Then they both go."),
    "viewing": dict(still="They're in the hall. I can hear them not talking. Is somebody coming?",
        after=("They've been. They were quiet. That's good.", "I heard them through the wall. It was not good."),
        who="nell", about="the Boons", place="chapel", also=("front door",), at="Tue 13:40", until="Tue 14:40", channel="text",
        letter="The Boons are in the chapel at two. Five of them. Somebody has to stand there with them. I do the dead, not the living.",
        nobody=(2, "The Boons wait in the hall for forty minutes, next to a trolley, and in the end they find the door themselves."), harmed="daan",
        desk="Five people and one tissue. You show them where to stand. The youngest asks if he may touch his hand, and you say yes.",
        quill="Tobias opens the door for them, closes it without a sound, and hums. It is what they had imagined.",
        bram=(1, "Bram tells the Boons which drawer it was, how heavy he is, and that there are two of them who look EXACTLY the same."),
        ines="Ines asks them who he was. They are there for an hour, and one of them laughs.",
        nell="Nell does the living, for once. She tells them that he had good hands."),
    "harbour": dict(still="I'm on the bollard by the crane. I'm all right. I'm not, but it isn't that kind. If anybody's walking this way.",
        after=("It was all right. It was better than all right. I went home and slept.", "It doesn't matter. Forget I wrote."),
        who="kieran", place="harbour", at="Tue 13:50", until="Tue 14:50", channel="text",
        letter="I'm at the harbour. I know Friday is being arranged. I just don't want to be on my own with it for the next hour. Not my aunt, please.",
        nobody=(2, "Kieran sits on a bollard until four and then goes home. He does not write again until he has to."),
        desk=by("dunne", "harmed", "You sit on the next bollard. After a while Kieran says: 'He never hit us. People always want to know that. He'd just stop talking, for weeks.'",
                "You sit on the next bollard. It takes him four minutes to say 'timetable'. You don't help, and that seems to be right."),
        bram="Bram talks about gearboxes for an hour. Kieran says it was the best conversation he has had all week.",
        quill=by("dunne", "harmed", (2, "Tobias tells Kieran what a fine man his father was, and that half the town will be there. Kieran says thank you, and walks away along the quay."),
                 "Tobias waits for the end of every sentence as if he had all year. He is good at that."),
        ines=by("dunne", "harmed", (2, "Ines asks Kieran for something warm about his father, for the text. He looks at the water until she leaves."),
                "Kieran gives Ines four pages, folded very small. She reads them there, on the quay, aloud."),
        nell="Nell gives him half of her sandwich. They look at a boat."),
    # Wednesday morning, with the first funeral at eleven and Bram on the road
    "coat": dict(still="I'm not ill, dear, don't send a doctor. I just can't get up on my own. Is somebody coming?",
        after=("I got up. It turns out that's all it is.", "I was late for him. He'd have been late too. It isn't the same."),
        who="margriet", place="Adler house", at="Wed 09:40", until="Wed 10:30", channel="voicemail",
        letter="Clara has gone ahead with the cars. I'm in the kitchen with my coat on. I don't seem to be getting up.",
        nobody=(2, "At eleven they wait for Margriet Adler. She comes at twenty past, on foot, on her own."),
        desk="You sit down as well, with your coat on. After ten minutes she says: 'Well.' You are there at five to eleven.",
        quill="Tobias knocks, offers his arm, and says that Johan was never on time either. They walk.",
        ines=by("ruth", "companion", (2, "Ines asks Margriet about the happiest years. Margriet tells her, all of it, and is too late for the rest."), "Ines asks what Johan was like at breakfast. Margriet is still telling her when they get to the gate."),
        nell="Nell buttons the coat, one button up from where it was. Then they go.", bram="driving"),
    "blue": dict(still="They're taking it out of the BAG. Is somebody coming or NOT?",
        after=("The RED one. She's wearing the RED.", lambda w: "Nell's got the RED one. She's cut the blue off her, she just CUT it. Don't tell my aunts." if w.s.get("red_after_all") else "They WON. Eleven to one. She's in the BLUE, it's sewn up the back, it's done. Don't talk to me about the blue."),
        who="pilar", place="Castellan house", at="Wed 09:50", until="Wed 10:45", channel="voicemail",
        letter="They want her in the BLUE. She was SEASICK in the blue. There's eleven of them and they've got it out of the wardrobe. Can somebody COME?",
        nobody=(2, "Dolores Castellan will wear the blue. Pilar shuts herself in the bathroom with the red one."),
        desk="Eleven people talk at you. You ask which dress she would have saved from a fire, and it goes quiet. The red one.",
        quill=by("castellan", "broke", (2, "Tobias promises the Castellans both dresses, a second coach, and that money is no matter. Pilar goes white."), "Tobias says that Dolores told him in 1998: the red one. Nobody can prove that he is lying."),
        ines="Ines writes down what all eleven say, and reads it back to them. By the seventh they are laughing. The red one.",
        nell="Nell looks at both and says: 'Red. The blue won't close.' That is that.", bram="driving"),
    "bus": dict(still="I'm still here, dear. I've found the bell. It rings, I can hear it, and then nothing.",
        after=("I had a good sit with him. Thank you, dear. He looked cross. He always looked cross.", "I did ring, dear. It doesn't matter. Another day."),
        who="geertje", about="Mrs. de Boom", place="chapel", also=("front door",), at="Wed 10:00", until="Wed 10:50", channel="voicemail",
        letter="It's Geertje, dear, I'm at your door. I took the early bus to sit with Wouter for a bit. There's nobody here. Is it the bell with the tape on it?",
        nobody=(2, "Geertje de Boom rings the bell with the tape on it until ten to eleven, and takes the bus home."),
        desk="You make her tea, and she tells him about the weather.",
        quill="Tobias sings something for her in the chapel, because she asks him to. Nobody has asked him for eleven years.",
        ines="Ines holds her bag. Geertje tells Wouter who has died since Saturday, apart from him.",
        nell="Nell has already put out the good chair.", bram="driving"),
    # Thursday, before nine
    "station": dict(still="I'm on the bench by the clock. I'll give it till nine. Is somebody coming?",
        after=(by("pereira", "daughter", "I got there. I couldn't have done that last bit.", "A man there said 'Aldo', and then said it again, and mine was called Alvaro. I'd got to the end of my list by then."), "I'm on the train. I saw the town from the window."),
        who="lucia", place="station", at="Thu 08:15", until="Thu 09:00", channel="text", when=lambda w: w.s["lucia"] == "yes",
        letter="I'm at the station. I don't think I can do the last bit.",
        nobody=by("pereira", "daughter", (2, "Lucia Pereira takes the 09:12 back. She waves at nobody, from habit."), (1, "Lucia Pereira takes the 09:12 back, from the funeral of a man she never met.")),
        desk="She has one small bag and a list of things to say. You walk. She reads you the list, and at the gate she throws it away.",
        quill="Tobias carries her bag as if it were the coffin. She laughs, and is shocked, and comes along.",
        ines="Ines asks nothing at all, for once. They are at the gate at nine.",
        nell="Nell says: 'He looks well.' It is the right thing.", bram="driving"),
    # Friday, with two funerals an hour apart
    "gate": dict(still="I'm looking at your gate. It's shut. I can wait. I can wait till half past.",
        after=("I was let in properly. First time in twelve years.", "I stood at that gate like a man selling brushes."),
        who="vanloon", about="Van Loon", place="garage", also=("front door",), at="Fri 08:50", until="Fri 09:30", channel="text", when=lambda w: w.s.get("loan"),
        letter="I'm at your gate with the car. I'm not driving in there with nobody at the door like a tradesman.",
        nobody=(2, "Karel van Loon waits at the gate until half past nine. Two hundred people wait for Patrick Dunne."), harmed="moira",
        desk="You open the gate and say good morning. 'Not him, then,' says Karel van Loon. 'No,' you say. 'But he's behind the curtain.' Karel looks up, and drives in.",
        quill="Tobias goes out in his shirtsleeves. They look at the car for a long time. 'New tyres?' says Tobias. 'New tyres,' says Karel.",
        nell="'Nell,' says Karel. 'Karel,' says Nell. It was the last thing they said to each other in 2014 as well.",
        bram=(1, "Bram tells Karel that OUR hearse is much nicer, when she goes. They leave late."), ines="driving"),
    "hedge": dict(still="He won't come in for me. He might for somebody who isn't family. Is there anybody?",
        after=("He came in. I didn't look round, I promised myself. But he came in.", "He stood out there the whole time. I could see his shoes under the hedge."),
        who="moira", place="crematorium", at="Fri 09:15", until="Fri 09:55", channel="voicemail",
        letter="Moira Dunne. Kieran is outside by the hedge and says he isn't coming in. They start at ten. I can't go to him, he won't have me.",
        nobody=(2, "Kieran Dunne hears his father's funeral through a hedge."), harmed="kieran",
        desk="You stand by the hedge with him. At two minutes to ten he says: 'At the back, then. By the door.' You keep the door open.",
        quill=by("dunne", "harmed", (2, "Tobias says that a son belongs in the front row. Kieran goes home."), "Tobias tells him that he cried at his own father's, all the way through, and sang flat. Kieran comes in."),
        nell="Nell says there is a seat by the door and nobody looks at that one. He takes it.",
        bram="Bram says he never goes in either, he waits in the car, does he want to wait in the car? They listen on the radio. It is a way of being there.", ines="driving"),
    "crew": dict(still="We're standing here with our caps off, all eight, looking at him. Is somebody coming?",
        also=("garage", "cold room", "front door"), after=("Nobody dropped anything. Don't tell Geertje how hard we were crying.", "We did it wrong. He won't mind. I mind."),
        who="sjors", about="the eight from the Trijntje", place="chapel", at="Fri 09:25", until="Fri 10:15", channel="text", when=lambda w: w.s.get("crew") == "yes" and w.s.get("geertje") == "crew",
        letter="We're at yours with the cart. All eight. Nobody here knows how you pick him up. Not one of us dares.",
        nobody=(2, "Eight men stand round a coffin for an hour. In the end they do it wrong, and one of them cannot stop apologising to him."),
        desk="You show them: two at the head, on three, and nobody lets go to wave. They have carried heavier. They have never carried anything so carefully.",
        quill="Tobias says 'on three' and starts to sing without noticing. All eight of them know it.",
        nell="Nell says where to put their hands. Nobody argues with Nell.",
        bram="Bram shouts 'LIFT!', and they lift. It is a language they know.", ines="driving"),
}
GONE = {"quill": "I cannot be dignified in two places at once.", "nell": "I'm still there. Later.", "bram": "Not back yet! Two hands!", "ines": "I'm still sitting there, I can't just get up."}
GOES = {"quill": "Me? In person? ...Where is my other shoe.", "nell": "Fine. Give me my coat.", "bram": "On my way! Do I bring the hearse?", "ines": "Of course. I'll bring a notebook."}
GOES_AGAIN = {"quill": "Again? ...Yes. I know where the shoe is, now.", "nell": "Coat.", "bram": "On it! No hearse! I remembered!", "ines": "On my way. I'll leave the notebook here."}
ON_THE_ROAD = [("bram", "Wed 09:30", "Wed 12:30"), ("bram", "Wed 14:00", "Wed 16:00"), ("bram", "Thu 08:00", "Thu 10:00"), ("bram", "Thu 13:00", "Thu 15:20"), ("ines", "Fri 09:00", "Fri 11:30")]
TOO_LATE = {"quill": "I telephoned first. There is nobody there any more.", "nell": "They've gone. You're late.", "bram": "Just rang them! Nobody there! Too late!", "ines": "I've just rung them to say that I was coming. It's over, they said. They were very polite."}
THERE_ALREADY = {"quill": "{0} is on the way there already. I can hear the stairs.", "nell": "{0}'s gone already. I'm not going as well.", "bram": "{0}'s on it! Just saw the coat go!", "ines": "{0} has just left for there. Two of us would be a delegation."}
BUSY = {"bram": "Driving! Somebody in the back! Not a good moment!", "ines": "I'm on at ten, I can't leave here."}


def start(w):
    for rid, r in ROOMS.items():
        w.at(T(r["at"]), _opens, w, rid)


def _opens(w, rid):
    r = ROOMS[rid]
    if r.get("when") and not r["when"](w):
        return
    f = w.fact("rooms", f"Somebody has to be at {r['place']} before {show(T(r['until']))}, for {w._name(r['who'])}.", w.why.get("rooms", ()))
    w.set("room:" + rid, "open", f)
    if rid == "station" and w.s.get("bench"):
        said = _happens(w, rid, r["desk"], w.why["bench"], "somebody was there")
        return w.outcomes.append({"t": w.now, "seat": w.s["bench"], "verb": "evening", "args": {"where": "station"}, "text": "Five past eight. She sees the flask before she sees you. " + said})
    w.say("room." + rid, r["who"], r["channel"], [P("what", r["letter"], vital=True)], f, "rooms", exact=True)
    w.at(T(r["until"]), _late, w, rid)
    if w.s.get("plan:" + rid):
        w.at(w.now + 5, sent, w, w.s["plan:" + rid], r["place"], w.why["plan:" + rid])


def _late(w, rid):
    r = ROOMS[rid]
    on_the_way = [end for where, end in w.heading.values() if where in (r["place"], *r.get("also", ())) and end >= w.now]
    if w.s["room:" + rid] == "open" and on_the_way:                  # they can see you coming
        return w.at(min(on_the_way) + 1, _late, w, rid)
    if w.s["room:" + rid] == "open":
        _happens(w, rid, r["nobody"], w.why["room:" + rid], "missed")


def _happens(w, rid, what, because, how):
    r = ROOMS[rid]
    what = what(w) if callable(what) else what
    if isinstance(what, str):
        f = w.fact("rooms", what, [because, w.why["room:" + rid]], "relief")
    else:
        what, f = what[1], w.harm("rooms", r.get("harmed", r["who"]), what[0], what[1], [because, w.why["room:" + rid]])
        how = "missed" if how == "missed" else "went wrong"
    w.set("room:" + rid, how, f)
    w.s["at:" + rid] = show(w.now)[4:]
    return what


def _places(r):
    return (r["place"], *r.get("also", ()))


def _sent_and_done(w, where, longer):
    """What a colleague has dealt with here, not so long ago."""
    return [rid for rid, r in ROOMS.items() if w.s.get("went:" + rid) and w.s.get("room:" + rid) in ("somebody was there", "went wrong") and where in _places(r) and w.now < T(r["until"]) + longer]


def trace(w, where):
    """The desk comes to a place where a colleague has been, and can see that they were in time."""
    if where == "station" and (went := _sent_and_done(w, where, 240)):
        return f"The bench by the clock is empty. The man at the counter says that a woman with one bag has gone up the road, towards the cemetery, with {w._name(w.s['went:' + went[0]])}."
    done = [rid for rid in _sent_and_done(w, where, 240) if where in ("chapel", "garage", "cold room", "front door")]
    return " ".join(f"On the pad by the door, in {w._name(w.s['went:' + rid]).split()[0]}'s writing: '{w.s['at:' + rid]}, {ROOMS[rid]['about']}. In time.'" for rid in done) if done else None


def already(w, pid, where, text=None):
    """Sent to do what somebody else has just done. With a text: only if it is about these people."""
    for rid in _sent_and_done(w, where, 90):
        name = w._name(ROOMS[rid]["who"])
        if text is None or has(text, *[x.strip(",") for x in name.split() if len(x) > 3]):
            who = w.s["went:" + rid]
            return ("I've just been. " if who == pid else f"{w._name(who).split()[0]} has been, at {w.s['at:' + rid]}. ") + {"quill": "It is taken care of.", "nell": "It's done.", "bram": "All sorted!", "ines": "They're all right."}[pid]


def waiting(w, place=None, who=None):
    return [rid for rid, r in ROOMS.items() if w.s.get("room:" + rid) == "open" and (place is None or place in (r["place"], *r.get("also", ()))) and (who is None or r["who"] == who)]


def visited(w, where, c):
    return " ".join(_happens(w, rid, ROOMS[rid]["desk"], c, "somebody was there") for rid in waiting(w, where)) or None


DAY_NAMES = {"Tue": "tuesday", "Wed": "wednesday", "Thu": "thursday", "Fri": "friday"}
PLANNED = {"quill": "I shall write it on my cuff.", "nell": "If I'm not needed downstairs.", "bram": "In the diary! I've got a diary now!", "ines": "I'll be there. I've put a paper clip on it."}


def _day_ahead(text):
    """An errand that lists the whole week is not an appointment."""
    return sum(has(text, day) for day in ("monday", "tuesday", "wednesday", "thursday", "friday")) < 2


def _ahead(w, pid, where, text):
    """Somebody is told a day ahead to be somewhere. If they turn out to be needed there, they go of their own accord."""
    for rid, r in ROOMS.items():
        day = r["at"][:3]
        if where in (r["place"], *r.get("also", ())) and w.now < T(r["at"]) and not w.s.get("room:" + rid):
            if has(text, DAY_NAMES[day]) and _day_ahead(text) or has(text, "tomorrow") and show(w.now + 1440)[:3] == day or has(text, "today", "this afternoon", "at two", "14:00") and show(w.now)[:3] == day:
                return rid
    return None


def sent(w, pid, where, c, text=""):
    """Somebody goes in your place. None if nobody is waiting there."""
    rooms = waiting(w, where)
    if pid not in GOES:
        return None
    if not rooms and (ahead := _ahead(w, pid, where, text)):
        w.set("plan:" + ahead, pid, w.fact("rooms", f"{w._name(pid)} will be at {where} on {show(T(ROOMS[ahead]['at']))[:3]}.", c))
        return PLANNED[pid]
    if not rooms and (busy := next((w.s["went:" + rid] for rid, r in ROOMS.items() if w.s.get("room:" + rid) == "somebody is on the way" and where in _places(r)), None)):
        return THERE_ALREADY[pid].format(w._name(busy).split()[0]) if busy != pid else GOES_AGAIN[pid]
    if not rooms:
        late = [rid for rid, r in ROOMS.items() if w.s.get("room:" + rid) == "missed" and r["place"] == where and w.now < T(r["until"]) + 90]
        return TOO_LATE[pid] if late else None
    if w.s.get("out:" + pid, 0) > w.now:
        return GONE[pid]
    if any(p == pid and T(a) <= w.now < T(b) for p, a, b in ON_THE_ROAD):
        return BUSY[pid]
    if pid == "nell" and w.s.get("vos_in") and w.s["nell"] != "sat with" and w.now < T("Thu 02:00"):
        return "I'm not leaving him down here on his own."
    if pid == "nell" and w.s.get("nell_tired") and w.now < T("Fri 08:00"):
        return "I've been up since yesterday. I'd frighten them."
    f = w.fact("rooms", f"{w._name(pid)} goes to {where}.", c)
    been = "out:" + pid in w.s
    w.set("out:" + pid, w.now + LASTS, f)
    for rid in rooms:
        w.set("room:" + rid, "somebody is on the way", f)
        w.set("went:" + rid, pid, f)
        w.s["door:" + rid] = where
        w.at(w.now + 30, _happens, w, rid, ROOMS[rid][pid], f, "somebody was there")
        w.at(w.now + LASTS, _back, w, pid, rid, f)
    return (GOES_AGAIN if been else GOES)[pid]


BACK = {"quill": ("Back. I believe that was dignified.", "Back. I may have said something. People went quiet."), "nell": ("Done.", "Done. Not well."),
        "bram": ("Back! Went great!", "Back! Went great! They were a bit funny about it!"), "ines": ("What a lovely hour. I've written it all down.", "Such a lot of material! They stopped rather suddenly.")}


BACK_AGAIN = {
    "quill": (("I hardly spoke. It seems that is what they want.", "They gave me a biscuit. One doesn't like to refuse.", "I am getting rather good at this. Don't tell Karel."), ("I think I had better not go again.",)),
    "nell": (("They talk a lot, the living.", "Fine. My feet hurt.", "Done."), ("Send somebody else next time.",)),
    "bram": (("They waved!", "Went great AGAIN!", "I didn't even shout!"), ("Bit frosty! The people, not the weather!",)),
    "ines": (("I didn't write it down, this time.", "I've run out of paper clips.", "They did the talking."), ("I asked one question. It was one too many.",))}
IN_TIME = {"quill": "Back from the {place}, and in time. ", "nell": "Was at the {place}. In time. ", "bram": "Back from the {place}! Made it! ", "ines": "I was at the {place} in time. "}


def _back(w, pid, rid, f):
    """One trip, one message, and it says that they were in time: the desk cannot see that from here."""
    if w.s.get("trip:" + pid) == f:
        return
    w.s["trip:" + pid] = f
    n, wrong = w.s.get("back:" + pid, 0), w.s["room:" + rid] == "went wrong"
    w.s["back:" + pid] = n + 1
    lines = BACK_AGAIN[pid][wrong]
    said = lines[(n - 1) % len(lines)] if n else re.sub(r"^(Back[.!]|Done\.) ?", "", BACK[pid][wrong])
    place = w.s.get("door:" + rid) or ROOMS[rid]["place"]
    where = IN_TIME[pid].format(place=place)
    w.say(f"back.{rid}", pid, "text", [P("what", (where if place != "Castellan house" else where.replace("the ", "", 1)) + said, vital=True)], [w.why["room:" + x] for x in ROOMS if w.s.get("went:" + x) and w.why["went:" + x] == f], "rooms")


def pressing(w, pid, text=""):
    """On the telephone they say it again: they do not want a call, they want somebody. Afterwards, they say how it was."""
    if waiting(w, who=pid):
        return ROOMS[waiting(w, who=pid)[0]]["still"]
    if not has(text, "how", "what happened", "did ", "is she", "gone", "dress", "wearing", "blue", "sorry", "yesterday", "this morning", "this afternoon", "are you", "is your mother"):
        return None
    for rid, r in reversed(ROOMS.items()):
        how = w.s.get("room:" + rid)
        if r["who"] == pid and how in ("somebody was there", "went wrong", "missed") and w.now < T(r["until"]) + 1440 and not w.s.get("said:" + rid):
            w.set("said:" + rid, True, w.why["room:" + rid])
            said = r["after"][how != "somebody was there"]
            return said(w) if callable(said) else said
    went = [rid for rid, r in ROOMS.items() if w.s.get("went:" + rid) == pid and w.s["room:" + rid] in ("somebody was there", "went wrong")]
    if "station" in went and not w.s.get("told:station") and has(text, "lucia", "station", "train", "she"):
        w.s["told:station"] = True
        return {"quill": "She took my arm as far as the gate. I left her with four gentlemen and a chessboard.", "nell": "I walked her to the gate. She went in.", "ines": "I didn't ask her a thing. I took her to the gate, and she went in on her own."}[pid]
    went = [rid for rid in went if w.now < T(ROOMS[rid]["until"]) + 600 and not w.s.get("told:" + rid)]
    if went and has(text, "how did", "how was", "what happened", "did you", "did she", "did he", "were they", "was she", "was he", "how is"):
        w.s["told:" + went[-1]] = True
        return TOLD[pid][w.s["room:" + went[-1]] == "went wrong"]


TOLD = {"quill": ("It went as such things should. I hardly had to say a word.", "I said something about the father, or the money. I thought it was the thing to say."), "nell": ("Fine. They didn't need much.", "Not my sort of work."),
        "bram": ("Great! We talked! Well, I talked!", "Great! Bit quiet afterwards!"), "ines": ("They told me everything. I have eleven pages.", "I only asked what I always ask. They stopped talking.")}


def verdict(w, h):
    """For the debrief: somebody was needed, and nobody or the wrong one came."""
    rid = next((k[5:] for k in w.s if k.startswith("room:") and w.why[k] == h["fact"]), None)
    if rid is None:
        return None
    r, asked = ROOMS[rid], T(ROOMS[rid]["at"])
    if w.s["room:" + rid] == "went wrong":
        who = next((c[3] for c in reversed(w.contacts) if c[1] == "sent" and c[2] == r["place"] and asked <= c[0] <= h["t"]), None)
        return "wrong one", f"Asked {show(asked)}. " + (f"Sent {w._name(who)}." if who else "")
    was = [c[2] for c in w.contacts if c[1] == "visited" and asked <= c[0] <= h["t"] + 45]
    return "nobody", f"Asked {show(asked)}, too late from {show(T(r['until']))}. " + (f"The desk was at {' and '.join(dict.fromkeys(was))}." if was else "The desk went nowhere.")


def state(w):
    all_ = [v for k, v in w.s.items() if k.startswith("room:")]
    return f"{sum(v == 'somebody was there' for v in all_)} of {len(all_)} had somebody" if all_ else "nobody has asked yet"
