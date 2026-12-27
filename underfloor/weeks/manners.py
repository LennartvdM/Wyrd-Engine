"""What people say when the desk asks them something ordinary that is not about their own trouble: could you take
somebody in, are you warm, how are you mending, would you like your picture taken. Every line here was written because
a blind player asked and got an answer to another question."""
import re
from ..engine import Part as P, T, has
from . import small_letters as small

GUEST = ("teun", "akkerman", "okafor", "emeka", "winkel", "gert", "pauline", "dreesen", "zhou", "mei-lin", "samira", "aziz", "iris", "cor", "rooij", "neighbour", "neighbor", "technician", "colleague", "resident",
         "someone", "somebody", "anyone", "anybody", "him", "her", "them", "one of", "a man", "a woman", "a family", "a person", "guest")
_BED = re.compile(r"\b(host|sofa|couch|armchair|warm corner|spare (bed|room|chair)|put \w+ up|take (?!the |your |a |you )[\w.' ]{1,25} in\b|share your|(chair|bed|place|corner|room|seat) (by|at|near|beside|with|for|free)\b"
                  r"|take in (one|a|some\w+|mr|mrs|ms|him|her)\b|(would|could|will|can) you (have|take) (mr|mrs|ms|one|some(one|body)|him|her|a (quiet |single )?(guest|man|woman|neighbou?r))\b(?! (a )?(word|call|look|ring|message|down|up|home|back|over|to|there|out|outside|a |the |some))"
                  r"|(sit|sit down|sleep|stay|night|warm up|be|come) (\w+ )?(at|with|by|beside|in|on) (yours\b|you\b(?! (sister|family|daughter|mother))|your (place|house|home|flat|sofa|floor|stove|fire|heater|living|spare|kitchen)))")

BEDS = {
    "holt": "I've the one bed, dear, and the one good hip.", "bos": "I have a STUDIO in here. With a MICROPHONE. No.",
    "rooij": "Cor would love it. But we've only the two chairs, and most of Cor is in both of them.", "menon": "With the twins? They'd be woken at five and asked about dinosaurs. I'm so sorry.",
    "lindgren": "There is the piano stool. One cannot sleep on a piano stool. I have tried.", "wilk": "Is one room and one blanket. Sorry.",
    "femi": "There's four of us and Jonah's already on the sofa. There's floor, but honestly it's a bad floor.", "halima": "No. I'm sorry. I can't have anybody here. I'm sorry.",
    "zhou": "I sleep in the daytime. It wouldn't be fair on anybody. Sorry.", "sam": "I'd say yes but it's one room and most of it is laundry.", "pauline": "A STRANGER? In MY hall?",
    "samira": "There's three of us in two rooms already. I'm so sorry.", "okafor": "In here? There is one chair and one bed. I'd give them the bed, you see, and then they'd refuse, and there we'd both be. No. I'd be ashamed.",
    "rosa": "I would, love, but I moved. It's two trains and a ferry, and the ferry's stopped.", "ngozi": "I'm four hours away and the roads are shut.",
    "joris": "I live with my mum! She said no before I'd finished asking!", "accounts": "I have one room and a clarinet.", "it": "That isn't an IT question.",
    "director": "At MY house? My mother has the spare room. And every hotel in town is full, I have tried, for the inspector.",
}
COLD = {
    "holt": "I've a hot water bottle, and another hot water bottle for that one.", "bos": "I am wearing a SLEEPING BAG. On a video CALL.", "rooij": "We're in bed with both our coats on. Cor says it's like when he was four.",
    "menon": "The twins think it's camping. I'm letting them.", "lindgren": "I am playing Chopin in gloves. He doesn't suffer much.", "wilk": "Two jumpers. Was colder in the army. Is fine.",
    "femi": "We're all in one room under everything we own. It's honestly kind of nice.", "halima": "I have blankets. Thank you for asking. People don't, usually.", "sam": "I've got oven gloves on, so I can't type much. It's fine though.",
    "tenant2c": "Two jumpers and a very small stove for camping. Not lit! Not lit.", "winkel": "I've a stove. I've always had a stove. They laughed at me in 1994.",
}
OFFICE = {"dennis": "I'm at your office most of the time, I think. Nobody has asked me to leave.", "rooij": "We're down in your office. Cor has the good chair. He says he's never going home.", "sam": "I'm at your spare desk. Somebody rang for you, I took a message, it was about bins.", "femi": "We're all in your office! Jonah's found the laminator.",
          "bos": "I am in your MEETING ROOM. It has a DOOR. I may STAY.", "holt": "I'm down in your office with the thermos. It's like the canteen in '84."}
WARM_HERE = {"lotte": "It's warm, yes. We've our own boilers on the Row.", "dennis": "It's warm here, yes. We've our own boilers on the Row. There's a chair free, if it comes to that."}


def bed_asked(text):
    """One sentence has to ask for a place and name a guest. Two separate questions in one letter are not a request for a bed."""
    return any(_BED.search(s) and has(s, *GUEST) and not re.search(r"\b(don't|do not|never)( \w+)? (take|let|put|host|have)\b", s) for s in re.split(r"(?<=[.?!:;])\s+", text.lower()))


def _dennis(w, text, c):
    """The one door nobody planned for. Three out of three blind players rang it, so now it opens."""
    if has(text, "okafor", "emeka"):
        return "He's welcome. But I rang him, to say so, and he won't cross that ice with his knees. If I still had the car I'd fetch him."
    if has(text, "winkel", "gert") and not has(text, "guest", "somebody", "someone"):
        return "Winkel, with the hedge? He's got a stove. He told me about it in 1994, and most winters since. He'd not leave it."
    if not has(text, "teun", "akkerman", "technician", "repairman"):
        return "I'd not know what to say to a lady. A man on his own, who's had a day's work, him I could manage. Have you got one of those?"
    if w.s.get("night.teun"):
        return "He's got somewhere, you said. The chair's still here if he hasn't."
    k, lonely = "4q", small.state(w, "4q") in ("bad", "held")
    f = w.fact("frost", "Dennis Brandt gives Teun the lift-up chair for the night. It goes flat, if you hold the button.", [c, w.why["boiler"]], "relief")
    w.set("night.teun", "Quay Row 4", f)
    if lonely:
        small._mend(w, k, "Somebody comes to stay the night at Quay Row 4, and Dennis cooks for two.", f)
    return "He can have her chair. It goes flat if you hold the button. ...Does he eat fish?" if lonely else "He can have the chair. My daughter says that settles it, it's ours."


def talk(w, pid, stance, text, c, frozen):
    """An ordinary answer to an ordinary question, or None if this person has something better to say."""
    line = lambda x: [P("answer", x, vital=True)]
    if stance == "refuse" or w.s.get(f"away:{pid}"):
        return None
    k = small.BY_PID.get(pid)
    st = small.state(w, k) if k and w.s.get("small.sent." + k) else None
    if pid == "dennis" and frozen and st != "late" and has(text, "teun", "akkerman") and has(text, "come to you", "come over", "come round", "have him", "supper", "the night", "stay with you"):
        return line(_dennis(w, text, c))
    if pid == "halima" and frozen and w.now < T("Thu 23:00") and stance in ("offer", "ask") and has(text, "a warm house", "one of the houses", "guest", "small room", "a room", "another flat", "other place", "warm place", "somewhere warm"):
        return line("No. Thank you. I don't sleep in houses I don't know. Here I know what every sound is.")
    if bed_asked(text) and not (pid == "menon" and has(text, "window", "catch", "ledge")) and not (pid == "okafor" and has(text, "winkel", "gert")) and not (pid == "rosa" and has(text, "code", "alarm")):
        if pid == "dennis" and frozen and st != "late":
            return line(_dennis(w, text, c))
        if pid == "dennis":
            return line("There's a chair, if it ever comes to that.")
        if pid == "lotte":
            return line("Here? No. Not here, please. I don't sleep here myself, some nights." if st in ("bad", "held") else "I'm at my sister's. Nobody should be in that house." if st == "late" else "I'd say yes, but it's one room and I snore. My sister says it's like the ferry.")
        if pid == "tenant2c":
            return line("There's only the sofa, and he's very firm about the sofa." if w.s["cat"] == "ludo" else "There's only the sofa, and I'm on it.")
        if pid in BEDS and not (pid == "rooij" and st in ("bad", "held", "late")):
            return line(BEDS[pid])
    if pid == "femi" and w.s.get("stray.it") == "late" and has(text, "toe", "toes", "foot", "feet", "doctor", "frostbite", "numb"):
        return line("Went to the walk-in. They're staying on, apparently. One's gone purple. Jonah has given it a name.")
    if pid == "rooij" and st in ("mended", "tidied") and has(text, "photo", "photograph", "picture"):
        w.set("photo", "rooij", w.fact("visit", "Iris and Cor van Rooij would love to be photographed, with their door.", c, "relief"))
        return line("Cor's gone to find his tie. He'd like the door to be in it. Open.")
    if pid == "rooij" and st in ("mended", "tidied") and has(text, "breath", "breathing", "cough", "how is cor", "how's cor", "his chest"):
        return line("He coughs. He says it's the good kind. He's been up and down to that lobby four times.")
    if pid == "rooij" and st == "late" and has(text, "how is he", "how is cor", "how's cor", "breath", "breathing", "cough", "coming home"):
        return line("They've got a tube in his nose and he's told the whole ward about our plants. Not this week, they say.")
    if pid == "rooij" and st == "late" and has(text, "your door", "the door", "yourself", "and you", "family", "stay with"):
        return line("I leave the door open now. There's a draught, but I leave it open.")
    if frozen and w.s.get("office:" + pid) and not (pid == "rooij" and st == "late") and has(text, "warm", "cold", "heating", "freezing", "heater", "tonight", "last night", "through the night", "office"):
        return line(OFFICE.get(pid, "We came down to your office in the end. It was warm. Somebody kept pouring tea."))
    if frozen and has(text, "warm", "cold", "heating", "freezing", "heater", "tonight", "last night", "through the night"):
        if pid in WARM_HERE and st != "late":
            return line(WARM_HERE[pid])
        if pid in COLD and not (st in ("bad", "held") and pid in ("wilk", "rooij")) and st != "late":
            return line(COLD[pid])
    if k and w.s["boiler"] == "mended" and has(text, "warm", "heating", "radiator", "radiators", "boiler") and pid not in WARM_HERE and st != "late" and not has(text, "alarm", "new fan", "fuse", "breaker", "catch", "window"):
        if pid == "kuipers":                          # the Row has its own boilers
            return line("I'm home, dear. I've put the heating on, and the radio. The water runs. It ran brown first, and then it ran." if w.now >= T("Fri 12:00") else "I left it on twelve. My sister says that's how you get into the papers.") if st in ("fine", "tidied") else None
        return line("It's coming back, thank you. You can hear it ticking all over the building.")
    if st in ("mended", "tidied", "fine", "late") and w.s.get(f"small.told.{k}.{st}") and has(text, "how are you", "getting on", "how is it going", "how are things", "all right now", "everything all right", "everything ok"):
        return line({"mended": "Better than last week, thank you.", "fine": "Nothing to report. Is that allowed?", "tidied": "Nothing to report. Is that allowed?", "late": "Getting there. Slowly."}[st])
    return None
