"""The office as a warm room on the coldest night. Nobody planned it: a blind player opened it, got the alarm code out of
Rosa, invited half the building, and nobody could come. The director opens it until five; the code keeps it open all night.
An invitation is not enough for everybody. Who comes, and what it takes, is different for each of them."""
import re
from ..engine import Part as P, T, has
from . import small_letters as small

ASKED = ("warm", "open", "come", "down", "tea", "stay", "sleep", "night", "bring", "sit")
FAVOUR = ("favour", "favor", "need you", "need someone", "need somebody", "could use", "would you help", "could you help", "can you help", "help me", "help us", "help with", "give me a hand", "a hand with",
          "glad of the company", "glad of your company", "glad of company", "could do with company", "keep company", "keep them company", "keep us company", "pour", "look after", "keep an eye")
STAFF = ("director", "rosa", "teun", "joris", "it", "accounts", "ngozi", "courier", "seller", "meals", "dekker", "plumber", "tow", "pest", "marsh", "lotte", "dennis", "kuipers")
UNTIL_FIVE = {"okafor": "Until five, it says on the door. I'd only have to go back up again.", "samira": "Until five? She'd just be warm, and then we'd have to put all the coats back on.", "pauline": "Until FIVE. And at one minute past?",
              "zhou": "Until five I'm asleep. Or I should be."}
COMES = {
    "sam": "Is there wifi? I'll bring the laptop and a pan of soup.", "holt": "I'll bring the thermos. We always had a thermos, at the depot.", "femi": "All four of us? You sure? Jonah snores. Okay, amazing, we're coming.",
    "rooij": "Down to the office? Cor wants to know if there are biscuits. We'll come. We'll take the stairs one at a time.", "menon": "The twins in an office. With a photocopier. All right, but I did warn you.",
    "lindgren": "How bohemian. I'll bring the metronome.", "wilk": "Okay. I bring onions.", "bos": "Is there a SOCKET. And a DOOR that SHUTS. Then I shall come.", "tenant2c": "Pyjama party! Sorry. Yes. I'll bring the cake I was saving.",
}
STAYS = {"halima": "No. Thank you. There'll be people. I'll stay up here, I've blankets.", "winkel": "I've a STOVE. What would I want with an office.",
         "zhou": "On an office floor, with tea and people? I've twelve hours on the ward after. I need a bed or nothing. But thank you."}
NIGHT = "the office"
GREETING = re.compile(r"(?i)\b(this is|it's|it is|here is|from|ring|call|phone|contact|write to|reach) (the|our) (office|front desk)( at tallow (court|& quay|and quay))?\b")      # not an invitation


OVERNIGHT = re.compile(r"(?i)\b(all night|through the night|the whole night|overnight|(until|till) (the )?(morning|friday|tomorrow)|(does not|doesn't|will not|won't|never) (close|shut)|after five|one minute past|round the clock)\b")
BOX = {  # told that it stays open, by somebody who does not know the code: they remember what happens at five
    "okafor": "All night? There's a box by that door that shouts, after five. Rosa had the number for it. I'd only set it off.", "samira": "All night? But the box by the door screams after five. Rosa always saw to that. She'd never settle again.",
    "pauline": "All NIGHT? And the BOX by the door? It goes OFF at five. Only Rosa ever had the number.", "zhou": "All night? That alarm went off once in August. I heard it up here, asleep. Has somebody got the number? Rosa had it."}


def all_night(w):
    return "rosa.alarm" in w.learned


def before_night(w):
    return w.s.get("boiler") == "dead" and w.now < T("Thu 23:00")


def _sits_with_them(w):
    """He came to be useful. It only helps if the room is warm, or somebody else is there to notice."""
    if w.s.get("boiler") == "dead" and w.s.get("sits.okafor") and (w.s.get("heater_at") == "2D" or w.there("2D")) and not w.s.get("night.okafor") and not w.s.get("away:okafor"):
        w.set("night.okafor", "2D", w.fact("frost", "Mr. Okafor sits up with the van Rooijs, pours the tea, and is kept warm by accident.", w.why["sits.okafor"], "relief"))


def talk(w, pid, stance, text, c):
    if pid == "okafor" and before_night(w) and stance != "refuse" and not w.s.get("night.okafor") and not w.s.get("away:okafor") and has(text, "2d", "iris", "cor", "rooij") and not has(GREETING.sub(" ", text), "office", "downstairs", "ground floor") \
            and re.search(r"(?i)\b(sit (up )?with|keep (them|her|him|iris|cor|mrs?\.? van rooij) company|look after|look in on|keep an eye|make (them |the )?tea|pour|help (them|iris|cor))\b", text) and not re.search(r"(?i)\b(over|across) (to|the ice)\b|would you come too", text):
        if not w.s.get("sits.okafor"):
            w.set("sits.okafor", True, w.fact("frost", "Mr. Okafor is asked to sit with the van Rooijs. That is one flight down, and they need him.", c))
            w.at(T("Thu 22:50"), _sits_with_them, w)
        return [P("answer", "The van Rooijs? He had the next locker to mine at the baths, for years. One flight down I can manage, with the rail. I'll bring the teabags. Is it warm there? Not for me. For them.", vital=True)]
    if pid == "okafor" and before_night(w) and not w.s.get("night.okafor") and not w.s.get("away:okafor") and has(text, "dennis", "brandt", "quay row"):
        return [P("answer", "Mr. Brandt has rung me himself, which was good of him. But that's a lot of ice, for these knees. Now if there were somebody in this building who could use a hand...", vital=True)]
    text = GREETING.sub(" ", text)
    if has(text, "1d", "guest flat") and pid in ("okafor", "samira", "zhou") and not re.search(r"\b(is|are) (full|taken|occupied)\b", text.lower()) or pid == "okafor" and has(text, "winkel", "gert") and not has(text, *FAVOUR):
        return None                                  # another place is on offer, and that is what they answer
    if pid == "dennis" and before_night(w) and re.search(r"\b(join us|join me|come (and|over|across|round|to|sit)|sit with us|invite you|you're welcome|you are welcome|a chair for you)\b", text.lower()) and has(text, "office", "warm room", "with us", "join us"):
        return line_dennis(w, c)
    if pid == "winkel" and has(text, "stove", "host") and re.search(r"\b(let|have|take|sit|host|join|share)\b[^.!]*\b(with you|by your|at yours|to yours|in\b|your stove)", text.lower()):
        return None                                  # asked to have somebody in, not to come down
    if pid in STAFF or not before_night(w) or not has(text, "office", "warm room") or not has(text, *ASKED) or w.s.get("away:" + pid):
        return None
    line = lambda x: [P("answer", x, vital=True)]
    if pid == "tenant2c" and has(text, "knock", "every door", "everybody", "everyone", "go round", "tell people", "spread the word"):
        _round(w, c, "Ludo")
        return line("Every door? I can do that. I've met nobody in this building, this is going to be great." if all_night(w) else
                    "Every door, all night, right! And the box by the door? The one that screams after five? I leaned on it once. Rosa came down and typed something." if OVERNIGHT.search(text) else "Every door, right. Until five. And after five? They'll all ask me that.")
    if pid == "samira" and w.s.get("heater_at") == "1C" and re.search(r"(?i)\b(in|share) your (\w+ )?(room|flat)\b|\bsit (in )?with you\b", text):
        return line("There's three of us in two rooms already. I'm so sorry. And she screams at four.")
    if w.s.get(f"night.{pid}"):
        return line("I've somewhere warm, thank you. Keep the chair for somebody else.")
    if pid in UNTIL_FIVE and not all_night(w):
        return line((BOX if OVERNIGHT.search(text) else UNTIL_FIVE)[pid])
    if pid == "okafor":
        if not has(text, *FAVOUR):
            return line("That's kind. Give my chair to somebody who needs it.")
        _okafor(w, c, "Mr. Okafor will not be helped, but he will help. He goes down to pour the tea.")
        return line("Pour the tea? Well. That I can do. I'll find my good cardigan.")
    if pid == "samira":
        if w.s["roots"].get("baby") or w.truths["frost"] == "baby":
            return line("With her? There's nowhere to put her down. I'd be holding her off the carpet all night. But thank you, really, for thinking of us.")
        _samira(w, c)
        return line("Can we bring the tent? Noor's asking. And Admiral? Yes. Thank you. We'll come down after supper.")
    if pid == "pauline":
        return line("With the MACHINE? Down three flights of stairs? It runs off the wall, and so do I. I am staying next to my socket." if w.truths["frost"] == "oxygen" else "Sit in an OFFICE? With PEOPLE? I have a perfectly good coat.")
    if pid in STAYS:
        return line(STAYS[pid])
    if pid in COMES:
        w.set("office:" + pid, True, c)
        if pid == "rooij" and small.state(w, "2d") == "late":
            return line("I'll come by myself, then. I don't like it up here, with the door like that. He'd want to know if there were biscuits.")
        return line(COMES[pid])


def line_dennis(w, c):
    """Quay Row is warm. He would not come for the warmth."""
    said = lambda x: [P("answer", x, vital=True)]
    if small.state(w, "4q") == "late":
        return None
    if w.s.get("night.teun") == "Quay Row 4":
        return said("I can't, I've a guest. He's asleep in the chair. I'd not like to wake him.")
    lonely = small.state(w, "4q") in ("bad", "held")
    f = w.fact("frost", "Dennis Brandt has a warm house, and comes over to the office all the same.", c, "relief")
    w.set("office:dennis", True, f)
    if lonely:
        small._mend(w, "4q", "Dennis Brandt spends the evening among people.", f)
    return said("Tonight? With everybody? I'd have to find a shirt. ...I'll bring the fish, there's always too much for one." if lonely else "I'm warm enough, but I'll come and look. My daughter says I should get out of her way.")


# who sits where, for whoever stays the evening
SITTING = {"rooij": "Cor van Rooij has the good chair, and Iris has Cor's feet.", "sam": "Sam works at the spare desk, with a pan of soup on the printer.", "holt": "Dagmar Holt pours from a thermos as if it were a depot.",
           "femi": "Four students are laminating things.", "menon": "The Menon twins have photocopied their hands, eleven times.", "lindgren": "Bea Lindgren has a metronome on the windowsill. Nobody knows how to ask.",
           "wilk": "Tomasz Wilk is asleep sitting up, with a bag of onions on his lap.", "bos": "Astrid Bos has taken the MEETING ROOM and shut the door.", "dennis": "Dennis Brandt has brought fish for nine."}


def sitting(w):
    """What the evening looks like at seven o'clock."""
    here = [x for p, x in SITTING.items() if w.s.get("office:" + p) and not w.s.get("away:" + p)]
    if small.state(w, "2d") == "late":
        here = ["Iris van Rooij sits by the door, with her coat on and a bag packed for the hospital." if x == SITTING["rooij"] else x for x in here]
    here += ["Samira and Noor are putting up a tent."] * bool(w.s.get("office_samira")) + ["Teun is asleep under your desk."] * (w.s.get("night.teun") == NIGHT) + ["Mr. Okafor goes round with the teapot, and will not sit down."] * (w.s.get("night.okafor") == NIGHT)
    return " ".join(here) if here else "By seven nobody has come. You put a second sign on the door, with an arrow."


def _okafor(w, c, how):
    f = w.fact("frost", how, [c, w.why["boiler"]], "relief")
    w.set("night.okafor", NIGHT, f)
    w.at(T("Fri 08:45"), lambda: w.s.get("night.okafor") == NIGHT and w.say("frost.tea", "okafor", "email", [P("what", "I poured tea until four in the morning. Forty cups. I'm told I hum. Nobody has ever told me that before.", vital=True)], f, "frost"))


def _samira(w, c):
    if not w.s.get("office_samira") and not w.s.get("night.samira"):
        w.set("office_samira", True, w.fact("frost", "Samira and Noor go down to the office for the night, with a tent, a cat and a hamster.", [c, w.why["boiler"]], "relief"))


def _round(w, c, who):
    """Somebody knocks on every door. That is enough for the people who only needed to hear about it."""
    f = w.fact("frost", f"{who} knocks on every door and says that the office is warm" + (", all night." if all_night(w) else ", until five."), c)
    for pid in COMES:
        w.set("office:" + pid, True, f)
    if all_night(w) and w.truths["frost"] != "baby":
        _samira(w, f)
    return f


def job(w, who, where, text, c):
    """A colleague is sent to bring people down, or to go round the doors. Returns what they report, or None if it was about something else."""
    if not before_night(w) or not re.search(r"\b(office|warm room)\b", text.lower()) or not has(text, "bring", "fetch", "help", "walk", "take", "carry", "get them", "get him", "come down", "knock", "every door", "everybody", "everyone", "tell"):
        return None
    if has(text, "umbrella", "tram", "hedge"):
        return None
    lone = {"okafor": "3B", "samira": "1C", "pauline": "3A", "zhou": "4C"}
    if where == NIGHT:                               # "to the office" is where they should end up, not who should come
        where = next((flat for p, flat in lone.items() if has(text, p, flat.lower())), where)
    pid = next((p for p, flat in lone.items() if flat == where), None) or next((k for k, p in w.week.PEOPLE.items() if p.get("flat") == where and k in COMES), None)
    if not pid and not has(text, "knock", "every door", "everybody", "everyone", "all the residents", "all residents"):
        return None
    if not all_night(w) and (pid in UNTIL_FIVE or not pid):
        _round(w, c, who)
        return "Told them the office is open till five. They all asked the same thing: and after five?"
    if not pid:
        _round(w, c, who)
        return "Did every door. Most of them are coming down. 3B says he's fine. 3A didn't open, she shouted."
    if has(text, "knock", "every door", "everybody", "everyone"):
        _round(w, c, who)
    if pid == "okafor":
        if not w.s.get("night.okafor"):
            _okafor(w, c, f"{who} goes up to fetch Mr. Okafor, who cannot say no to somebody standing in his kitchen.")
        return "3B's down. He said no twice and then he carried MY bag."
    if pid == "samira" and w.truths["frost"] == "baby":
        return "1C won't come down, there's nowhere to put the little one. She needs a room with a door."
    if pid == "samira":
        _samira(w, c)
        return "1C's down, with a tent, a cat and something in a box."
    if pid == "pauline":
        return "3A won't budge. Says she's staying with her machine." if w.truths["frost"] == "oxygen" else "3A won't budge. Through the letterbox she said so."
    if pid == "zhou":
        return "4C says she needs a bed or nothing. Then she shut the door, nicely."
    w.set("office:" + pid, True, c)
    return f"Brought {where} down. They've a chair each and they're on the second pot."


def visit(w, where, c):
    """The desk goes up in person."""
    if where == "3B" and before_night(w) and all_night(w) and not w.s.get("night.okafor") and w.s.get("heater_at") != "3B" and not w.s.get("okafor_away"):
        _okafor(w, c, "The desk goes up in person. Mr. Okafor cannot say no to somebody standing in his kitchen.")
        return "It is very cold in here, and he is sitting in it with his coat on, doing the crossword. He says he is quite all right. You stay standing there. After a while he puts the cap on his pen and comes down to the office with you."
