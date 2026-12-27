"""Who can sit with whom on the coldest night. Playtest 30 made seven good plans for Mr. Okafor and every one of them bounced, half of
them on an answer to something else. He will not be helped. He will go where he is asked for, by the person themselves, if there is no ice.

1D with the family:  they have to say yes to him, and he has to hear that they did (share_1d).
3A with Pauline:     she has to know what he was walking for, and somebody from the desk has to be there (share_3a).
2D with Iris, Cor:   he goes to make the tea; it only helps if it is warm there or somebody sees him (tallow_warm).
Dennis:              the ice is the trouble, so somebody has to drive him."""
import re
from ..engine import DAY, Part as P, T, has
from . import small_letters as small

HIM = ("okafor", "emeka", "3b")
DRIVE = re.compile(r"(?i)\b(drive|drives|driving|drove|van|car|taxi|by lift|a lift|door to door)\b")
SIT = re.compile(r"(?i)\b(sit|sofa|armchair|share|sharing|room for|make room|stay|join|come (down|in|over|round|and)|use a hand|have (him|emeka|mr\.? okafor)|let (him|emeka|mr\.? okafor)|take (him|emeka|mr\.? okafor) in|with (you|us))\b")
WHY = re.compile(r"(?i)\b(keep(ing)? warm|heating|radiator|pipes?|tap|cold|breath|shut (him )?off|our (own )?(mistake|error|fault))\b")
THERE = re.compile(r"(?i)\b(I('m| am|'ll| will)( be)?( also)? (com\w+|there|sit\w*|stay\w*|with you|up at|here)|with us|I come (up )?(at|after|too|as well)|until I come|bring him in with me)\b")
NOT_THERE = re.compile(r"(?i)\b(not|isn't|won't be|instead of|rather than|no longer|full|taken)\b")


def before_night(w):
    return w.s.get("boiler") == "dead" and w.now < T("Thu 23:00")


def line(x):
    return [P("answer", x, vital=True)]


def _settle(w, where, text, because):
    w.set("night.okafor", where, w.fact("frost", text, because + [w.why["boiler"]], "relief"))


def desk_at(w, where):
    return any(day == w.now // DAY and at == where for (day, _), (at, _) in w.evenings.items())


def _named(text):
    """Which of the four places is on offer. 'Not 1D' is not."""
    text = " ".join(x for x in re.split(r"(?<=[.?!;:])\s+|\n+", text) if not (has(x, "1d", "dennis", "brandt", "3a", "pauline") and NOT_THERE.search(x) and not re.search(r"(?i)\bno ice\b", x) and len(x.split()) < 9))
    names = {"1D": ("1d", "samira", "aziz", "guest flat"), "3A": ("3a", "pauline", "dreesen", "next door"), "Quay Row 4": ("dennis", "brandt", "quay row 4"), "2D": ("2d", "iris", "rooij")}
    count = {k: sum(len(re.findall(r"(?<!\w)" + x, text.lower())) for x in v) for k, v in names.items()}
    best = max(count, key=count.get)
    return best if count[best] else None


BED = re.compile(r"(?i)\b(ward|hospital|on-call|on call|your work|sister|colleagues?|that bed|the bed)\b")
ASKS = re.compile(r"(?i)\b(ask|asking|ring|call|phone|sleep|take|use|go|get|request|arrange)\b")
LET_BE = re.compile(r"(?i)\b(don't|do not|no need|needn't|without|instead of|rather than)( \w+){0,3} (ask|ring|call|phone|take|use|go)\b")


def zhou(w, stance, text, c):
    """Mei-Lin writes to nobody and comes last for the heater and for 1D. She had been cold in every game anybody ever played, careful ones
    included, so she measured nothing. There is a way out, and she says where it is, to whoever asks. She will not take it unless she is told to."""
    if w.s.get("night.zhou"):
        return line("I've got the bed. I had to sign for a pillow.") if w.s["night.zhou"] == "the on-call room" and BED.search(text) else None
    if not BED.search(text) or not ASKS.search(text):
        return None
    if LET_BE.search(text):
        return line("I wasn't going to.")
    if "zhou.frost" not in w.learned:
        w._learn(["zhou.frost"])
        return line("There is one, on the ward. You have to ask for it. I've never asked.")
    _settle_in(w, "zhou", "the on-call room", "Mei-Lin asks her ward for the on-call bed. She has worked there for nine years, and it is the first thing she has asked for.", c)
    return line("Ask? Me? ...All right. I'll ring them now, before I think about it. The sister on nights owes me a Christmas.")


def _settle_in(w, pid, where, text, c):
    w.set("night." + pid, where, w.fact("frost", text, [c, w.why["boiler"]], "relief"))


def _settled(w, text):
    """He has somewhere to go, and a second good plan does not move him."""
    where = w.s["night.okafor"]
    if where not in ("1D", "3A", "Quay Row 4") or w.s.get("guest_for") == "okafor" or not _named(text):
        return None
    if _named(text) == where:
        return line("I'm there already, thank you. I've been given the good cushion.") if SIT.search(text) or has(text, "go", "tonight") else None
    return line({"1D": "But I'm in 1D. They asked for me. I'm to finish the story about the goat.",
                 "3A": "But I'm at Mrs. Dreesen's. She has let me have a corner of the crossword. I wouldn't like to get up now.",
                 "Quay Row 4": "But I'm at Mr. Brandt's, with my shoes off. He's making soup from a book."}[where])


def talk(w, pid, stance, text, c):
    if pid == "okafor" and before_night(w) and not w.s.get("away:okafor") and w.s.get("night.okafor"):
        return _settled(w, text)
    if not before_night(w) or stance == "refuse" or pid != "zhou" and (w.s.get("away:okafor") or w.s.get("night.okafor")):
        return None
    if pid == "zhou" and not w.s.get("away:zhou"):
        return zhou(w, stance, text, c)
    if pid == "samira" and w.s.get("night.samira") == "1D" and has(text, *HIM) and SIT.search(text):
        if not w.s.get("share_1d"):
            w.set("share_1d", True, w.fact("frost", "Samira is asked whether Mr. Okafor can sit with them in 1D, and says yes. He does not know it yet.", c, "relief"))
        return line("Mr. Okafor? With the good manners, on the stairs? There's the sofa. If he doesn't mind that she screams at four. Tell him we ASKED for him, will you, or he won't come." if w.truths["frost"] == "baby" else
                    "Mr. Okafor? Noor says he can have the tent. I say he can have the sofa. Tell him we ASKED for him, will you, or he won't come.")
    if pid == "pauline" and has(text, *HIM, "next door", "your neighbour") and SIT.search(text) and w.s.get("heater_at") != "3B":
        if w.s.get("share_3a"):
            return line("I have SAID yes. I have moved the magazines.")
        why, there = w.s.get("gossip") or w.s.get("pauline_knows") or WHY.search(text), desk_at(w, "3A") or THERE.search(text)
        if why and there:
            w.set("share_3a", True, w.fact("frost", "Pauline is told what the walking was for, and that she won't be alone with him. She says that he can come.", c, "relief"))
            return line("If YOU are here. And he brings his OWN chair. And if he walks about I shall say so, and this time I shall ask him what FOR.")
        if why:
            return line("So THAT was the marching. ...I would not know what to SAY to the man. Not the two of us, on our own. If there were somebody else in the room, that would be different.")
        return None
    if pid == "dennis" and has(text, *HIM) and DRIVE.search(text):
        return line("If somebody brings him to the door, I'll have it open. I'll put the good lamp on. Does he take sugar?")
    if pid != "okafor":
        return None
    where = _named(text)
    if where == "1D" and w.s.get("guest_for") not in (None, "okafor"):
        if w.s.get("share_1d") or desk_at(w, "1D"):
            _settle(w, "1D", "Mr. Okafor goes down to 1D, because they asked for him. He brings teabags, and a story about a goat.", [c, w.why.get("share_1d") or w.why["guest_for"]])
            return line("They asked for me? By name? ...Well. I'll bring the teabags. I know a story about a goat, if that's any use.")
        if "okafor" in w.s.get("no_room", ()) or re.search(r"(?i)\b(use a hand|help|favou?r|share|both|room for|with (them|the aziz\w*|samira|noor))\b", text):
            return line("There's a family in there, with a little one. I'd be one more pair of feet. If they asked me themselves, that would be something else." if w.truths["frost"] == "baby" else
                        "There's a family in there. I'd be one more pair of feet. If they asked me themselves, that would be something else.")
        return None
    if where == "3A" and w.s.get("heater_at") != "3B" and (SIT.search(text) or has(text, "a hand", "help", "keep her company", "look after")):
        if not w.s.get("share_3a"):
            return line("Mrs. Dreesen? If she asked me, I'd go at once. She has never asked me for anything, except to be quiet.")
        if w.s.get("heater_at") == "3A" or desk_at(w, "3A"):
            _settle(w, "3A", "Mr. Okafor sits up in 3A, on his own chair, next to a woman who has complained about him. They do the crossword.", [c, w.why["share_3a"]])
        return line("She did? Mrs. Dreesen? ...I'll bring my own chair, then. And I'll take my shoes off, so she needn't hear me.")
    if where == "Quay Row 4" and DRIVE.search(text):
        if any(j[0] in ("3B", "Quay Row 4") and DRIVE.search(j[1]) for j in w.s.get("teun_list") or []):
            return line("To the door, and an arm to hold? Then it isn't ice, it's an outing. I'll put my good coat on.")
        return line("If somebody drove me to the door, and lent me an arm, then yes, gladly. Who is it that would drive?")


def job(w, who, where, text, c):
    """Somebody is sent to bring him there. Returns what they say, or None if it was about something else."""
    if not before_night(w) or not (where == "3B" or has(text, *HIM)) or w.s.get("night.okafor") or w.s.get("away:okafor") or has(text, "heater", "carry the", "umbrella", "office", "warm room"):
        return None
    if not re.search(r"(?i)\b(bring|fetch|take|walk|drive|help|collect|escort|see|get)\b", text):
        return None
    to = where if where in ("1D", "3A", "Quay Row 4") else _named(text)
    teun = who == "Teun"
    if to == "Quay Row 4":
        if not (teun and DRIVE.search(text)):
            return "3B wont go. not over that ice, with his knees. offered him an arm. he offered me a biscuit" if teun else "He won't go! Not over the ice, he says, not with those knees! I offered my arm twice! He gave me a biscuit!"
        _settle(w, "Quay Row 4", "Teun drives Mr. Okafor eighty metres in the works van, door to door. Dennis has the lamp on.", [c])
        if small.state(w, "4q") in ("bad", "held"):
            small._mend(w, "4q", "Somebody comes to stay the night at Quay Row 4, and Dennis cooks for two.", w.why["night.okafor"])
        return "drove okafor over. 80 metres, he put his seatbelt on. dennis had the door open and the lamp on. theyre talking about trams"
    if to == "1D" and w.s.get("guest_for") not in (None, "okafor"):
        if w.s.get("share_1d") or desk_at(w, "1D"):
            _settle(w, "1D", f"{who} brings Mr. Okafor down to 1D, where they have asked for him.", [c, w.why.get("share_1d") or w.why["guest_for"]])
            return "okafors in 1D. told him they asked for him and he was out the door before me" if teun else "3B's down in 1D! I said they'd asked for him, and he was out the door before me!"
        return "he wont go in 1D. says theres a family in it and nobody asked him" if teun else "He won't go into 1D! Says there's a family in it and nobody asked him!"
    if to == "3A" and w.s.get("heater_at") != "3B":
        if w.s.get("share_3a"):
            _settle(w, "3A", f"{who} carries a kitchen chair across the landing, with Mr. Okafor behind it.", [c, w.why["share_3a"]])
            return "okafors in 3A with his own chair. she told him where to put it. twice" if teun else "3B's in 3A! With his own chair! She told him where to put it! Twice!"
        return "tried 3A with okafor. she shouted next DOOR through the letterbox. he said never mind" if teun else "Tried 3A! She shouted through the letterbox! He said never mind! So he's home again!"
