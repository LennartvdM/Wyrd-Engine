"""What happens when somebody from the desk stays after closing. An evening saves very little by itself: it puts one person in
one place, and the worst hours of this week are after five, all in different places. Whoever stays starts late the next morning."""
from ..engine import DAY, Part as P, T, has
from . import small_letters as small
from . import tallow_tap as tap
from . import tallow_warm as warm

OFFICE = "the office"

# when it goes wrong in a flat where somebody is sitting: what it still costs, and what they say afterwards
CAUGHT = {
    "1b": ("The fuse box in 1B starts to smoke at eight. The desk is there, throws the main switch and opens a window. Dagmar Holt spends the night in the dark, but she spends it.", "At eight the fuse box begins to smoke. You throw the main switch and open every window. She finds the candles in the dark, by heart.",
           "Good job you'd stayed for the tea. It's black as a tunnel in here, but I'm here to say so. Can somebody look at that box?"),
    "3d": ("The desk is with Tomasz Wilk when he starts to talk nonsense. It turns the gas off, opens the windows and walks him down the stairs.", "Halfway through a sentence he forgets who you are. Your own head hurts. You turn off the gas, open the windows and walk him down to the street, twice round the block.",
           "I remember you, then I do not remember, then I remember street. Thank you. Now I have no heat and fan is still broken."),
    "5q": ("A key turns in the lock of Quay Row 5 in the night. He hears two voices behind the door, and goes away again. Lotte Vermeer does not sleep.", "At ten past one there is a key in the lock. You say something, loudly, about nothing. The key goes out again. Neither of you sleeps after that.",
           "Thank you for being here. I heard it too. He'll come back when there's only one voice, I think. Can the lock be done today?"),
}
# Thursday night, by a person: (what it still costs, what happened, what the desk hears of it, sender, what they write)
SAT_WITH = {
    "okafor": (1, "The desk sits with Mr. Okafor until one, both in their coats, and puts him to bed under everything he owns.", "He makes tea until the milk runs out. By eleven he is not making sense. You put him to bed in his coat, under both rugs and the curtains, and sit there until he snores.",
               "okafor", "You stayed. I told you not to trouble. I was rather cold, if I'm honest. I don't believe I'd have got myself to bed."),
    "baby": (2, "Farah stops crying at eleven. The desk is there, and rings 112 before anybody has said that it is probably nothing.", "At eleven the baby stops crying, and Samira says: good, she's asleep. She isn't. You ring 112. They let you ride along.",
             "samira", "She was at 35 and they had her warm in an hour. We're home, in our coats. I'd have let her sleep. I keep thinking that."),
    "tent": (1, "The desk holds the torch and does the voices, and Samira sleeps for four hours in the tent.", "You are the bear, and then the other bear. Samira falls asleep in the middle of it. You keep going, because Noor is checking.",
             "samira", "I slept! Four hours! Noor says you do a good bear."),
    "oxygen": (2, "Pauline's breathing goes wrong at eleven. The desk is sitting in her hall, and rings 112 at once. She complains all the way down the stairs.", "She has you sit in the hall, with the door open, where she can see you. At eleven she stops complaining. That is how you know. The ambulance takes nine minutes.",
               "pauline", "They kept me until SIX. In a corridor. It was WARM, I will say that. I have written down the name of the nurse, who was RUDE and who was RIGHT."),
    "coat": (1, "Pauline sleeps in her coat, after winning at rummy until one.", "She cheats at rummy. You let her. She sees that you let her.",
             "pauline", "I slept in my COAT. You owe me four euros and ten cents."),
}


# behind a door where nothing is the matter, or not yet
AT_HOME = {
    "1B": "Dagmar Holt has the radio on and two plates out, from habit. She tells you about a snowdrift in 1984, and what was under it.",
    "2A": "Sam has a laptop open on the ironing board. They turn it a little, so that you can't see the screen, and then turn it back.",
    "2B": "Four students and one pan. You are given the lid to eat from. Somebody called Jonah wants to know your star sign.",
    "2C": "Ludo is home, and pleased, and has no chairs that match. You talk about the sofa.",
    "2D": "Cor van Rooij shows you his plants, by name. Iris says the ones he has forgotten.",
    "3D": "Tomasz Wilk is asleep in his work clothes with the light on. He opens the door still half asleep, says no, thank you, and closes it.",
    "4A": "Bea Lindgren plays until eight, when the neighbours may complain. At eight nobody does, so she goes on.",
    "4B": "It takes Ravi Menon ninety minutes to put two children to bed. He says it went well.",
    "4C": "Mei-Lin Zhou is on her way out, in her uniform, with wet hair. She has four minutes. She uses one to be polite.",
    "4D": "Astrid Bos keeps you on the mat, and tells you everything that is wrong with the stairs, from the bottom up.",
    "Quay Row 1": "A house with the shutters closed. Nobody has lived here since spring.",
    "Quay Row 2": "Dark. There is post in the letterbox, and somebody has watered the pots.",
    "Quay Row 3": "A television, very loud, and a dog that is all for you coming in. Nobody hears the bell.",
    "Quay Row 4": "Dennis Brandt opens before you have rung. He thought you were somebody else. You can come in anyway.",
    "Quay Row 5": "Lotte Vermeer talks to you through the window. It is nothing, she says. She was only looking who it was.",
}


def go(w, where, c):
    """The desk is there from six. Returns what it sees first (or None, and then it is an ordinary look round), and whether it stays."""
    if where == OFFICE:
        if not warm.all_night(w):
            return "At six a box by the door starts to count back from thirty, out loud, and wants four digits. You don't have four digits. You are home by seven.", False
        if w.s["boiler"] != "dead":
            return "You know the code, so the alarm lets you be. Nobody rings. You read old post until the letters move, and none of it is news.", True
        w.at(T("Thu 19:00"), lambda: w.happened(OFFICE, warm.sitting(w)))
        w.at(T("Thu 21:00"), _head_count, w, c)
        return "You give the alarm its four digits, put the kettle on and turn all the lights up.", True
    if where == "1D" and w.s["boiler"] == "dead":
        names = [w.week.PEOPLE[p]["name"].split()[0] for p in ("okafor", "samira", "zhou") if w.s.get("night." + p) == "1D"]
        for pid in w.s.get("no_room", []):              # with somebody there to move the furniture, two households fit
            if not w.s.get("night." + pid) and w.s.get("heater_at") != w.week.PEOPLE[pid]["flat"]:
                w.set("night." + pid, "1D", w.fact("frost", f"The desk is in 1D itself, moves the table out, and makes room for {w.week.PEOPLE[pid]['name']}.", [c, w.why["boiler"]], "relief"))
                names.append(w.week.PEOPLE[pid]["name"].split()[0])
        return "It is warm in 1D. " + ((f"{' and '.join(names)} can't agree who takes the bed, so you decide. " if len(names) > 1 else f"{names[0]} asks three times whether nobody else needs the bed. ") + "You do the washing up twice. Around midnight there is only the ticking of the heater, and somebody breathing." if names else "You put the kettle on, and lay out six cups. Nobody comes. It is a good heater."), True
    if where == "lobby":
        dark = small.state(w, "4a") in ("bad", "late") and w.s.get("small.sent.4a")
        w._learn(["small.4a.see.bad"] if dark and small.state(w, "4a") == "bad" else [])
        fell = w.now // DAY == 2 and small.state(w, "4a") == "late" and not w.s.get("small.safe.4a")
        sawn = "An ambulance has been standing at the door since five, and somebody is sawing on the second floor. It is for Cor van Rooij. " if w.now // DAY == 2 and small.state(w, "2d") == "late" else ""
        if fell:                                         # whoever sits downstairs that evening hears about it that evening
            w.s["small.safe.4a"] = True
            w.fact("small.4a", "The desk hangs its own lamp on the dark stairs, a few hours after somebody fell there.", [c, w.why["small.4a"]])
            return sawn + "At seven Bea Lindgren comes in from the hospital. One of her pupils missed a step in the dark at five, outside 4A, and broke her wrist. She is six. You hang your bicycle lamp on the landing. It should have been there at four.", True
        return sawn + "People come home. Most of them say good evening, and two of them ask whether something is wrong. " + ("From here you can look all the way up the stairwell. The lights come on floor by floor, and stop at the third. Above that somebody is feeling for the steps with their feet." if dark else "The lights on the stairs come on floor by floor, all the way up, and go out again."), True
    if where == "2C" and w.s["cat"] == "ludo":
        w._learn(["cat.ludo"])
        return "Ludo opens the door with his foot, because his arms are full. What his arms are full of is orange, and has one and a half ears. 'Ah,' says Ludo. 'He does live somewhere, doesn't he.'", True
    if where == "car park" and w.s["van"] == "van":
        w._learn(["see.van", "van.home"])
        return "There is a light on in the van. Somebody is frying an egg. The back door opens a hand wide. 'its only for now,' says Teun. 'dont tell upstairs.' He cuts the egg in half.", True
    if where == "car park" and w.s["van"] == "abandoned":
        w._learn(["see.van.left"])
        return "Nobody comes home to the van in bay 14. Around seven, two boys climb in at the back, as if they do that every night. A lighter goes on and off.", True
    if where in ("3A", "3B") and w.s["heat"] == "cold" and w.s.get("heater_at") != "3B" and w.s["boiler"] != "dead" and not w.s.get("okafor_away"):
        w._learn(["noise.why", tap.flat(w)] if where == "3B" else ["noise.pauline"])
        if w.s.get("okafor_warned"):
            return ("He sits on the edge of a kitchen chair, by the old electric fire, and does not move his feet. He has been asked not to." if where == "3B" else "Pauline holds up a finger. You listen. There is nothing to hear. 'You SEE?' she says, but she doesn't look pleased."), True
        return ("It is colder in here than on the landing. At nine Mr. Okafor gets up and walks: door, window, door, window. 'It keeps the blood going,' he says. 'I do hope they can't hear it.'" if where == "3B"
                else "At nine it starts, next door. Eleven steps, a pause, eleven steps back. Pauline looks at you in triumph. It is somebody walking, slowly, in socks."), True
    return None, True


def _head_count(w, c):
    """Whoever sits up in the warm office sees who is not there, if they knew that somebody should be."""
    if w.s.get("okafor_away") or w.s.get("night.okafor") or w.s.get("heater_at") == "3B":
        return
    if not any(x[0] >= T("Thu 08:00") and x[2] in ("okafor", "3B") for x in w.contacts):
        w.fact("frost", "At nine nobody in the warm office misses Mr. Okafor, because nobody there had thought of him.", c)
        return w.happened(OFFICE, "By nine every chair is taken. It smells of soup and wet wool." if any(w.s.get("office:" + p) for p in warm.COMES) else "At nine you turn half the lights off again.")
    warm._okafor(w, c, "At nine the desk counts heads in the warm office, finds one too few, and goes up. Mr. Okafor cannot say no to somebody standing in his kitchen.")
    w.happened(OFFICE, "At nine you count heads, and there is one too few. You go up to 3B. He says no, thank you, and then he looks at you, and gets his cardigan.")


def sat_with(w, pid, flat):
    """Thursday night, eleven o'clock, somewhere cold. None if nobody from the desk is there."""
    c = w.there(flat)
    if not c or pid not in ("okafor", "samira", "pauline"):
        return None
    points, text, seen, sender, line = SAT_WITH[{"okafor": "okafor", "samira": "baby" if w.truths["frost"] == "baby" else "tent", "pauline": "oxygen" if w.truths["frost"] == "oxygen" else "coat"}[pid]]
    w.happened(flat, seen)
    f = w.harm("frost", pid, points, text, [w.why["boiler"], c])
    w.s["sat_with_" + pid] = f
    w.at(T("Fri 08:34"), lambda: w.say(f"frost.sat.{pid}", sender, "email", [P("what", line, vital=True)], f, "frost"))
    return f


def sofa(w):
    """Samira and Noor are in the office, and somebody from the desk is up all night."""
    c = w.there(OFFICE)
    if c:
        w.happened(OFFICE, "Noor builds the tent under your desk. You put Samira on the director's sofa and say that you'll be awake anyway.")
        f = w.fact("frost", "Samira sleeps on the director's sofa, because somebody else stays awake.", [w.why["office_samira"], c], "relief")
        w.at(T("Fri 08:34"), lambda: w.say("frost.sat.samira", "samira", "email", [P("what", "I slept seven hours on a leather sofa. I haven't slept seven hours since the summer. Noor says you talk to the kettle.", vital=True)], f, "frost"))
    return bool(c)


def caught(w, k, why):
    """A small letter goes wrong while the desk is sitting there."""
    flat = small.SMALL[k]["flat"]
    c = w.there(flat)
    if not c or k not in CAUGHT:
        return False
    text, seen, line = CAUGHT[k]
    f = w.harm("small." + k, small.SMALL[k]["pid"], 1, text, [*why, c])
    w.set("small." + k, "held", f)
    w.happened(flat, seen)
    w.at((w.now // 1440 + (w.now % 1440 >= 480)) * 1440 + 515, lambda: w.say(f"small.{k}.sat", small.SMALL[k]["pid"], "email", [P("what", line, vital=True)], f, "small." + k))
    return True


def at_the_door(w, because):
    """He comes for Halima, and somebody from the desk is in the way."""
    if c := w.there("3C"):
        w.happened("3C", "At twenty past six the bell goes. Halima looks at you, so you go. He looks past you, and then at you. You say: no. You say it again to the closed door, and then you ring 112.")
        f = w.harm("courier", "halima", 1, "He comes to the door of 3C, and somebody from the desk opens it. He goes away. The police have his name.", because + [c])
        line = "I heard you say no. You only said it once and he went. I've been saying it for four years. I'm at my sister's now."
    elif c := w.there("lobby"):
        w.happened("lobby", "A man you don't know holds the front door for himself. You ask who he is here for. He says 3C before he has thought about it. You ring 112 while he is still on the stairs.")
        f = w.harm("courier", "halima", 2, "He walks in through the lobby. Somebody from the desk asks him who he is here for. The police are on the third floor before he has got the door open.", because + [c])
        line = "The police said somebody downstairs had asked him a question. I'm at my sister's. Thank you for asking it."
    else:
        return False
    w.at(T("Fri 08:42"), lambda: w.say("halima.sat", "halima", "email", [P("what", line, vital=True)], f, "courier"))
    return True


def boys(w):
    c = w.there("car park")
    if c:
        w.happened("car park", "At ten they come back, with a bottle and a rag. They see you standing by the van. You all look at each other for a while. They have somewhere else to be.")
        w.fact("van", "Two boys with a lighter see somebody from the desk standing by the van. The van stays where it is, and whole.", [w.why["van"], c], "relief")
    return bool(c)


def seizure(w):
    if c := w.there("3C"):
        w.happened("3C", "She stands up to put the kettle on and doesn't get there. You put your coat under her head and look at the clock, because somebody once told you to look at the clock. Ninety seconds. You tell the ambulance ninety seconds.")
        f = w.harm("courier", "halima", 2, "Halima ran out of tablets yesterday. She has a seizure in her own kitchen, and somebody from the desk is there to catch her.", [w.why["parcel"], c])
        w.at(T("Fri 08:42"), lambda: w.say("halima.sat", "halima", "email", [P("what", "They gave me tablets at the hospital. Enough until Monday. They said somebody had counted. Thank you for counting. Sorry about your coat.", vital=True)], f, "courier"))
    return bool(c)


def midnight(w, why):
    """The front door has forgotten everybody's key."""
    where = next((x for x in ("lobby", OFFICE) if w.there(x)), None)
    if where:
        c = w.there(where)
        w.happened(where, "Just after twelve somebody rattles at the front door for a long time. It is Femi, home from work, and the door doesn't know them. You open it from the inside, and wedge it with a chair.")
        w.fact("stray.it", "At midnight the front door stops knowing anybody's key. Somebody from the desk is still up, and opens it from the inside.", [why, c], "relief")
    return bool(where)
