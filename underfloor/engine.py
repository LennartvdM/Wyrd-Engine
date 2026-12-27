"""The engine. Everything that happens is a Fact with its causes; everything the desk sees is a
Message made from true parts and a list of named distortions. A run is fully determined by
(week, seed, dials, truths, actions), so replaying, forecasting and forking are all the same operation."""
import hashlib
import heapq
import random
import copy
import re
from dataclasses import asdict, dataclass

DAY = 1440
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
OPEN, CLOSE = 8 * 60 + 30, 17 * 60
END = 4 * DAY + CLOSE

STANCES = ("ask", "inform", "apologise", "reassure", "promise", "offer", "warn", "refuse")
PROMISES = ("callback", "visit", "repair", "answer")
MINUTES = {"call": 15, "write": 10, "send": 10, "visit": 45, "lookup": 5, "file": 0, "tell": 5, "evening": 0}
EVENING, SMALL_HOURS, LATE_START = 18 * 60, 26 * 60 + 30, 10 * 60 + 30     # there from six, for as long as it takes, and late the next morning

# Chance of each distortion at dial 1. Dials multiply these.
DISTORTIONS = {
    "left_out": .22, "vague": .35, "misremembered": .25, "garbled": .6, "late": .18,
    "twice": .12, "wrong_channel": .18, "two_grievances": .6,
}
GARBLE = {"radiator": "radio later", "valve": "valley", "3B": "free bee", "heating": "eating",
          "caretaker": "care taker", "Okafor": "oak afar", "Halima": "Helena", "parcel": "partial",
          "boiler": "broiler", "daughter": "door to", "freezing": "breezing"}


def stream(seed, *labels):
    """An independent random stream per label: a changed decision never re-rolls anything else."""
    key = f"{seed}|" + "|".join(map(str, labels))
    return random.Random(int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big"))


def T(text):
    """'Tue 09:05' -> minutes since Monday 00:00."""
    m = re.fullmatch(r"\s*(mon|tue|wed|thu|fri)[a-z]*\s+(\d{1,2}):(\d\d)\s*", str(text), re.I)
    if not m or int(m[2]) > 23 or int(m[3]) > 59:
        raise Refused("Times look like 'Tue 14:30', Mon to Fri.")
    return [d.lower() for d in DAYS].index(m[1].lower()) * DAY + int(m[2]) * 60 + int(m[3])


def show(t):
    before = "last " if t < 0 else ""
    return f"{before}{DAYS[t // DAY % 7]} {t % DAY // 60:02d}:{t % 60:02d}"


def has(text, *words):
    """True if any word starts a word in the text."""
    return any(re.search(r"(?<!\w)" + re.escape(w.lower()), text.lower()) for w in words)


PLEDGE = re.compile(r"(?i)\b(my word|nobody|no one|never|won't|will not)\b")
OWED = re.compile(r"(?i)\b(I|we|you)('ll| will| shall| am going to)\b(?! not\b)[^.?!]*\b(answer|let you know|tell you|ring|call|write|mail|hear|get back|come back|find out|news|update|reply|report|send you|confirm)")
URGENT = ("urgent", "emergency", "ambulance", "immediately", "right now", "danger", "certain", "stop it", "do not proceed", "plainly")


# Sentences that decide nothing. UNDECIDED says it of itself, ONLY_TALK of the whole subject: then the sentence before it goes too.
UNDECIDED = re.compile(r"(?i)\b(hold off|if i (were|was) to|until i know more|confirm or deny|before anything is|(has|have|did) (anybody|anyone)|what would it cost to"
                  r"|(cannot|can't|can not|not able to|unable to) (tell|give|say|confirm|discuss|share)|i (have|need) to check)\b")
ONLY_TALK = re.compile(r"(?i)\b(not deciding|not decided|nothing (is|has been) decided|only asking|just asking|(do not|don't) (do anything|start|change anything)( yet| before)?"
                   r"|(did not|didn't) tell (them|him|her|anybody|anyone)|nothing (was|is|has been) changed)\b")


# An order NOT to do something, clause by clause. Only for things that stay as they are if nobody does them:
# "don't use that heater" and "we don't need the horses" are orders like any other.
_UNDONE = (r"(cancel|call\w* off|scrap|remove|delete|cut|strike|drop|change|rewrite|postpone|delay|shift|move|tie|check|wait|carry|bring|stop|unplug|switch\w* (it )?off|turn\w* (it )?off"
           r"|open the drawer|stand (at|by) the gate|release the (horses|greys|four)|(take|leave|keep)[\w' ]{1,40}\b(out|off|away|anywhere)|switch[\w' ]{1,30}\boff|turn[\w' ]{1,30}\boff)\b")
UNDO = re.compile(r"(?i)[^.?!;:,\n]*(\b(do not|don't|will not|won't|would not|wouldn't|not going to|must not|should not|shouldn't) (please |just |yet |ever )?" + _UNDONE +
                  r"|\b(no need|not need|\w+n't need|nobody needs|no one needs|no call|not have|\w+n't have|needn't|need not)( you| him| her| them)?( to)? " + _UNDONE.replace(r"open the drawer", r"open|look|do anything|send|come") +
                  r"|\bnot to be " + _UNDONE.replace("cancel", "cancel(l?ed)?|moved|changed|altered|removed").replace("move|", "") + r"|\bno cancellation|\bnot (asking for|need any) more|\b\w+n't need any more)[^.?!;:,\n]*")


def settled(text):
    """What is left of a message when everything is taken out that decides nothing: 'do not do anything yet', 'has anybody cancelled it?'.
    People hear all of it, and answer all of it. They only act on this."""
    out = []
    text = UNDO.sub("", text)
    for x in re.split(r"(?<=[.?!;])\s+|\n+", text):
        if ONLY_TALK.search(x):
            out = out[:-1]
        elif re.search(r"\w", x) and not UNDECIDED.search(x):
            out.append(x)
        elif x.strip():
            out.append("")                           # keeps its place, so that ONLY_TALK takes back the right one
    return " ".join(x for x in out if x)


def without(text, leave):
    """Drops the clauses that tell somebody to leave a thing as it is, in the words that person would hear it in (a week's LEAVE)."""
    parts = re.split(r"([.?!;:,\n]+\s*|\s(?=but\b))", text)
    return "".join("" if i % 2 == 0 and re.search("(?i)" + leave, x) and not re.search(r"(?i)\b(do not|don't|cannot|can't|must not|never|not allowed)\b (leave|keep|let|allow)", x) else x for i, x in enumerate(parts))


REQUEST = re.compile(r"(?i)\b(could|can|would|will) (you|we)\b(?! (please )?(like|want|prefer|know|have|see|tell|say to|let me|give me|remind|explain|confirm|describe|read))|\bwould you mind\b|\bwould\b[^.?!]*\b(be (all right|alright|ok|okay|possible)|suit)\b")


WISH = re.compile(r"(?i)\b(please|I('d| would) like you to|I need you|you must|don't|do not)\b")


def truths_of(week, saved):
    """What was so in a saved run. A run from before some matter had a second truth keeps the one it had."""
    return {**getattr(week, "BEFORE", {}), **(saved.get("truths") or {})}


def acted_on(week, w, pid, stance, text, hear):
    """Lets somebody act on what is settled only, and answer to everything. For some, hearing a name is enough (HEARS).
    Who hears an order together with a sign of the opposite, asks once which of the two it is (UNSURE: what it is about in w.s, the signs, the question, and the short answer that means "do it"), and goes by the next message."""
    firm, ears = settled(text), getattr(week, "HEARS", {}).get(pid)
    if ears is not None and (not ears or has(text, *ears)):
        return hear(w, stance, text)
    spared = False
    if leave := getattr(week, "LEAVE", {}).get(pid):
        rest = without(firm, leave)
        spared, firm = rest != firm, rest if re.search(r"\w", rest) else ""

    def act(w, firm=firm):
        if not firm:
            return None
        n = len(w.facts)
        said = hear(w, stance, firm)
        if stance == "ask" and len(w.facts) == n and any(REQUEST.search(x) for x in re.split(r"(?<=[.?!;])\s+", firm)):
            said = hear(w, "inform", firm) or said   # "could you...?" is a request, whatever it was sent as
        return said

    what, doubt, question, yes = getattr(week, "UNSURE", {}).get(pid, (None,) * 4)
    asked = w.s.get("asked back:" + pid)
    if asked:
        w.s["asked back:" + pid] = ""                # asks once
        if len(text.split()) <= 15 and re.search("(?i)" + yes, text):
            return hear(w, "inform", asked)          # "now, please" is an answer to "now, or do I wait?"
    if doubt and firm and "asked back:" + pid not in w.s:
        def does(text):                              # would these words alone settle the matter?
            trial = copy.copy(w)
            for k, v in vars(w).items():
                if type(v) in (list, dict, set):
                    setattr(trial, k, v.copy())
            trial.s = copy.deepcopy(w.s)
            act(trial, text)
            key, _, value = what.partition("=")
            return trial.s.get(key) != w.s.get(key) and value in ("", str(trial.s.get(key)))
        parts = re.split(r"(?<=[.?!;])\s+|\n+", firm)
        clear = " ".join(x for x in parts if not re.search("(?i)" + doubt, x))
        meant = firm if spared and does(firm) else None
        if not meant and clear != " ".join(parts) and not (clear and does(clear)):
            meant = next((x for x in parts if x not in clear and does(x)), None)
        if meant:
            w.s["asked back:" + pid] = meant
            return [Part("answer", question, vital=True)]
    said = act(w)
    if firm == " ".join(text.split()) or said and not all(p.slot == "no answer" for p in said):
        return said
    return w.answer(pid, text) if stance == "ask" else w.answer(pid, text, only_hits=True) if "?" in text else None


def next_open(t):
    if t % DAY < OPEN:
        return t - t % DAY + OPEN
    return t if t % DAY < CLOSE else (t // DAY + 1) * DAY + OPEN


class Refused(Exception):
    """The desk asked for something that cannot be done. The text is shown to the subject,
    so it must never say more than the subject already knows."""


@dataclass
class Fact:
    id: str
    t: int
    situation: str
    text: str
    because: list
    kind: str = "event"          # root, event, choice, harm, relief
    label: str = ""


@dataclass
class Part:
    slot: str                    # what this piece of the message is about: who, where, since, ...
    true: str
    vague: str = None
    wrong: str = None
    clue: str = None
    vital: bool = False          # never left out or made wrong


@dataclass
class Clue:
    id: str
    situation: str
    source: str                  # person:<id>, place:<name>, record:<title>
    words: tuple
    text: str
    vague: str = None
    lead: tuple = ()             # any one of these points here
    when: object = None          # condition on the world
    opening: bool = False        # offered to an open question
    guarded: bool = False        # only told to someone kind, or trusted


@dataclass
class Message:
    key: str
    t: int
    channel: str
    sender: str
    from_label: str
    text: str
    plain: str
    situation: str
    because: list
    distortions: list
    clues: list
    id: str = ""


@dataclass
class Action:
    t: int
    seat: str
    verb: str
    args: dict


@dataclass
class Promise:
    to: str
    what: str
    by: int
    made: int
    because: list
    status: str = "open"
    word: bool = False          # "you have my word that nobody will say it": nothing is owed by that hour, so nothing can be late


class World:
    def __init__(self, week, seed=1, dials=None, truths=None, seats=("desk",)):
        self.week, self.seed, self.seats = week, seed, tuple(seats)
        # what is really going on: the seed decides, unless the owner does
        self.truths = {k: (truths or {}).get(k) or stream(seed, "truth", k).choice(v) for k, v in week.TRUTHS.items()}
        for k, v in self.truths.items():
            if v not in week.TRUTHS[k]:
                raise ValueError(f"{k} can be: {', '.join(week.TRUTHS[k])}")
        self.dials = {k: float((dials or {}).get(k, 1)) for k in DISTORTIONS}
        self.now, self._n = 0, 0
        self.queue, self.facts, self.messages, self.outcomes, self.actions = [], [], [], [], []
        self.unanswered = []                         # for the owner only: questions and jobs that got nowhere
        self.s, self.why = {}, {}                    # live variables, and the fact that last set each
        self.trust = {p: 3 for p in week.PEOPLE}
        self.known = {p for p, v in week.PEOPLE.items() if v.get("listed", True)}
        self.learned, self.harms, self.promises, self.cases, self.spent = {}, [], [], [], []
        self.contacts = []                           # (t, verb, person or place, stance, what was said)
        self.busy = {}
        self.acting = None                         # the seat whose action is having its effect right now
        self.knows = {x: {} for x in self.seats}   # clue -> when, per seat: everybody reads the letters, nobody hears the other's calls
        self.notes, self.touched = [], []          # what seats told each other, and (t, seat, how, person or place, stance)
        self.asked_twice = {}
        self.evenings, self.staying, self.nights = {}, {}, []       # (day, seat) -> where they mean to go tonight, and who is out there now
        self.heading = {}                          # where each seat is on its way to, and when it gets there
        self._said = {}
        self.spoke = {}                                                     # when each of them was last on the telephone
        self.brushed = {}                            # clue -> how often somebody has been vague about it to somebody who asked
        self.told_plainly, self.repeated, self.said_now = set(), set(), set()   # what people have told the desk already
        week.start(self)
        self.advance(0)

    # -- time -----------------------------------------------------------------
    def at(self, t, fn, *args):
        self._n += 1
        heapq.heappush(self.queue, (max(int(t), self.now), self._n, fn, args))

    def next_event(self):
        return self.queue[0][0] if self.queue else END + 1

    def advance(self, t):
        t = min(t, END)
        while self.queue and self.queue[0][0] <= t:
            when, _, fn, args = heapq.heappop(self.queue)
            self.now = max(self.now, when)
            fn(*args)
        self.now = max(self.now, t)

    # -- the clean side ---------------------------------------------------------
    def fact(self, situation, text, because=(), kind="event", t=None, label=""):
        because = [because] if isinstance(because, str) else [b for b in because if b]
        f = Fact(f"F{len(self.facts) + 1}", self.now if t is None else t, situation, text, because, kind, label)
        self.facts.append(f)
        return f.id

    def set(self, name, value, because):
        self.s[name], self.why[name] = value, because

    def harm(self, situation, who, points, text, because):
        f = self.fact(situation, text, because, "harm")
        self.harms.append({"t": self.now, "situation": situation, "who": who, "points": points, "fact": f})
        return f

    def mood(self, person, change):
        self.trust[person] = max(0, min(5, self.trust[person] + change))

    def spend(self, amount, what):
        self.spent.append({"t": self.now, "amount": amount, "what": what})

    # -- the jagged side --------------------------------------------------------
    def _roll(self, r, name):
        return r.random() < min(.95, DISTORTIONS[name] * self.dials[name])

    def _bend(self, r, parts):
        out, applied, clues = [], [], []
        for p in parts:
            omit, vague, wrong = (self._roll(r, n) for n in ("left_out", "vague", "misremembered"))
            if omit and not p.vital and len(parts) > 1:
                applied.append({"name": "left_out", "slot": p.slot, "was": p.true, "became": ""})
            elif wrong and p.wrong and not p.vital:
                out.append(p.wrong)
                applied.append({"name": "misremembered", "slot": p.slot, "was": p.true, "became": p.wrong})
            elif vague and p.vague and not (p.slot == "answer" and self.brushed.get(p.clue, 0) >= 2):     # twice is a mood, five times is a wall
                if p.slot == "answer":
                    self.brushed[p.clue] = self.brushed.get(p.clue, 0) + 1
                out.append(p.vague)
                applied.append({"name": "vague", "slot": p.slot, "was": p.true, "became": p.vague})
                if p.vital and p.clue:
                    clues.append(p.clue)
            else:
                out.append(p.true)
                if p.clue:
                    clues.append(p.clue)
                if p.slot in ("answer", "again"):
                    self.told_plainly.add(p.clue)
        return " ".join(out), applied, clues

    def say(self, key, sender, channel, parts, because, situation="ordinary", aside=None, exact=False):
        """Someone sends the desk something. `aside` is a second, unrelated grievance.
        `exact` is for old mail that arrives as it was written."""
        r = stream(self.seed, "message", key)
        because = [because] if isinstance(because, str) else list(because)
        parts, applied_first, plain = list(parts), [], " ".join(p.true for p in parts)
        if exact:
            m = Message(key, 0, channel, sender, self.week.PEOPLE[sender]["mail"], plain, plain, situation, because, [], [p.clue for p in parts if p.clue])
            return self.at(self.now, self._deliver, m)
        if aside:
            about, extra = aside
            if self._roll(r, "two_grievances"):
                parts[1:1] = extra
                plain += " / Separately: " + " ".join(p.true for p in extra)
                applied_first.append({"name": "two_grievances", "slot": "message", "was": "two messages",
                                      "became": f"mixed with '{about}'"})
            else:
                self.at(self.now + 35, self.say, key + ".second", sender, channel, extra, because, about)
        text, applied, clues = self._bend(r, parts)
        applied = applied_first + applied
        person, delay = self.week.PEOPLE[sender], 0
        via, note = getattr(self.week, "PASSED_ON", ("Accounts", "Not sure whose this is, came to Accounts. Yours? >> "))
        label = person["mail"] if channel in ("email", "text") else person["phone"]
        if channel == "text":
            label = person["phone"]
        if channel == "voicemail" and self._roll(r, "garbled"):
            for word, heard in getattr(self.week, "GARBLE", GARBLE).items():
                if word in text and r.random() < .7:
                    text = text.replace(word, heard)
                    applied.append({"name": "garbled", "slot": word, "was": word, "became": heard})
        if channel in ("email", "voicemail") and not person.get("colleague") and self._roll(r, "wrong_channel"):
            applied.append({"name": "wrong_channel", "slot": "channel", "was": channel, "became": f"passed on by {via}"})
            text = note + text
            channel, label, delay = "forwarded", f"{via}, originally from {label}", 25
        if self._roll(r, "late"):
            extra = r.randrange(30, 150, 5)
            delay += extra
            applied.append({"name": "late", "slot": "time", "was": show(self.now), "became": show(self.now + delay)})
        m = Message(key, 0, channel, sender, label, text, plain, situation, because, applied, clues)
        self.at(self.now + delay, self._deliver, m)
        if self._roll(r, "twice"):
            again = Message(key + ".again", 0, channel, sender, label, ("" if channel == "forwarded" else "(resending in case you missed this) ") + text, plain,
                            situation, because, applied + [{"name": "twice", "slot": "message", "was": "one", "became": "two"}], clues)
            self.at(self.now + delay + r.randrange(90, 300, 5), self._deliver, again)

    def _deliver(self, m):
        if m.key.endswith(".again") and any(c[2] == m.sender for c in self.contacts if c[0] >= self.now - 360):
            return                                   # nobody resends to a desk that has just been in touch
        m.t, m.id = self.now, f"m{len(self.messages) + 1}"
        self.messages.append(m)
        self.known.add(m.sender)
        self._learn([f"from:{m.sender}"] + m.clues)

    def _learn(self, clues):
        for c in clues:
            self.learned.setdefault(c, self.now)
            for x in [self.acting] if self.acting else self.seats:
                self.knows[x].setdefault(c, self.now)

    # -- what the desk can do -----------------------------------------------------
    def resolve(self, who):
        who = str(who).strip()
        for m in self.messages:
            if m.id == who:
                return m.sender
        low = who.lower()
        for pid in sorted(self.known):
            p = self.week.PEOPLE[pid]
            if low in (p["name"].lower(), p["phone"], p["mail"].lower()):
                return pid
        near = [pid for pid in sorted(self.known) if low and low in self.week.PEOPLE[pid]["name"].lower().split()]
        if len(near) == 1:
            return near[0]
        raise Refused(f"No contact details for '{who}'.")

    def _place(self, where):
        for p in self.week.PLACES:
            if p.lower() == str(where).strip().lower():
                return p
        raise Refused(f"'{where}' is not a place you know.")

    def act(self, seat, verb, args):
        """Start an action now. Its result arrives when it is finished."""
        if verb not in MINUTES:
            raise Refused(f"No such action. Available: {', '.join(MINUTES)}, wait.")
        if self.now >= END:
            raise Refused("The week is over.")
        if self.now != next_open(self.now):
            raise Refused("The desk is closed.")
        if self.busy.get(seat, 0) > self.now:
            raise Refused(f"Busy until {show(self.busy[seat])}.")
        a = {k: str(v).strip()[:2000] if not isinstance(v, list) else [str(x)[:80] for x in v[:50]]
             for k, v in args.items() if v not in (None, "")}
        need = {"call": ("to", "text"), "write": ("to", "text"), "send": ("to", "where", "text"),
                "visit": ("where",), "lookup": ("text",), "file": ("title",), "tell": ("text",), "evening": ("where",)}[verb]
        for k in need:
            if not a.get(k):
                raise Refused(f"'{verb}' needs '{k}'.")
        run = dict(a)
        if verb in ("call", "write"):
            run["to"], run["stance"] = self.resolve(a["to"]), a.get("stance", "ask")
            if run["stance"] not in STANCES:
                raise Refused(f"Stance must be one of: {', '.join(STANCES)}.")
            if run["stance"] == "promise":
                run["what"], run["by"] = a.get("what", "answer"), T(a.get("by", ""))
                if run["what"] not in PROMISES:
                    raise Refused(f"You can promise: {', '.join(PROMISES)}.")
                if run["by"] <= self.now:
                    raise Refused("That time has passed.")
        if verb == "send":
            run["to"] = self.resolve(a["to"])
            if run["to"] not in self.week.WORKERS:
                raise Refused("That isn't someone you can send.")
        if verb in ("send", "visit", "evening"):
            run["where"] = self._place(a["where"])
        if verb == "evening" and self.now // DAY == 4:
            raise Refused("On Friday the week ends at five.")
        if verb == "tell":
            others = [x for x in self.seats if x != seat]
            if not others:
                raise Refused("There is nobody else at this desk.")
            run["to"] = [x for x in others if x == a["to"]] if a.get("to") else others
            if not run["to"]:
                raise Refused(f"At this desk with you: {', '.join(others)}.")
        elif "to" in run:
            a["to"] = self._name(run["to"])     # message ids can shift in a replay, people do not
        self.actions.append(Action(self.now, seat, verb, a))
        if verb == "file":
            self.cases = [c for c in self.cases if c["title"] != a["title"]]
            msgs = a.get("messages", [])
            self.cases.append({"t": self.now, "seat": seat, "title": a["title"], "theory": a.get("text", ""),
                               "messages": msgs if isinstance(msgs, list) else re.findall(r"m\d+", msgs)})
            return self.now
        if verb == "evening":
            plan = (self.now // DAY, seat)
            if plan not in self.evenings:
                self.at(self.now // DAY * DAY + EVENING, self._evening, seat)
            again = plan in self.evenings
            self.evenings[plan] = (run["where"], self.fact("desk", f"{'Not there after all: the' if again else 'The'} desk means to spend the evening at {run['where']}.", kind="choice"))
            self.outcomes.append({"t": self.now, "seat": seat, "verb": verb, "args": a, "text": f"{'Changed' if again else 'Noted'}. Tonight after closing you go to {run['where']}. Tomorrow you start at 10:30."})
            return self.now
        took = MINUTES[verb]
        self.busy[seat] = self.now + took
        if verb == "visit":
            self.heading[seat] = (run["where"], self.now + took)
        self.at(self.now + took, self._finish, seat, verb, run, a)
        return self.now + took

    def _finish(self, seat, verb, run, shown):
        self.acting = seat
        if verb in ("call", "write", "send", "visit"):
            self.touched.append((self.now, seat, verb, run["where"] if verb in ("send", "visit") else run["to"], run.get("stance", "")))
        text = getattr(self, "_do_" + verb)(run)
        self.acting = None
        self.outcomes.append({"t": self.now, "seat": seat, "verb": verb, "args": shown, "text": text})

    def _name(self, pid):
        return self.week.PEOPLE[pid]["name"]

    def reachable(self, pid, t=None):
        t = self.now if t is None else t
        if self.s.get(f"away:{pid}"):
            return False
        if getattr(self.week, "at_home", lambda *x: False)(self, pid, t):
            return True
        return any(a * 60 <= t % DAY < b * 60 for a, b in self.week.PEOPLE[pid]["hours"])

    def _tell(self, pid, run, how):
        c = self.fact("desk", f"The desk {how} {self._name(pid)} ({run['stance']}): \"{run['text']}\"", kind="choice")
        self.contacts.append((self.now, how, pid, run["stance"], run["text"]))
        if run["stance"] == "promise":
            p = Promise(pid, run["what"], run["by"], self.now, [c], word=run["what"] == "answer" and bool(PLEDGE.search(run["text"])) and not OWED.search(run["text"]))
            self.promises.append(p)
            self.at(run["by"] + 1, self._due, p)             # doing it on the stroke of the hour is in time
        reply, wished = self.week.hear(self, pid, run["stance"], run["text"], c), settled(run["text"])
        if reply is None and self.facts[-1].id == c and run["stance"] not in ("ask", "reassure", "apologise") and "?" not in run["text"] and (WISH.search(wished) or REQUEST.search(wished)):
            self.missed("no reaction", pid, run["text"], "nothing: no answer, and nothing changed")
        if reply is None and "?" in run["text"] and run["stance"] != "ask":       # a question is a question, in whatever spirit
            reply = self.answer(pid, run["text"], only_hits=True)
        if reply and (more := self._besides(pid, run["text"], reply)):
            reply = reply + [more]
        stock = self._deflect(pid)
        if (run["stance"] == "ask" or "?" in run["text"]) and (reply is None or any(p.slot == "no answer" or p.true == stock for p in reply)):
            hiding = any(k.guarded and k.source == "person:" + pid and (not k.when or k.when(self)) and has(run["text"], *k.words) for k in self.week.CLUES)
            self.missed("held back" if hiding else "question", pid, run["text"], next((p.true for p in reply if p.slot == "no answer"), stock) if reply else "a polite nothing")
        return reply, c

    def _besides(self, pid, text, reply):
        """Three questions in one letter: whatever is answered first must not hide the one that matters. At most one more answer,
        only to a sentence that is a question, and only with something that helps to see what is going on (the week may add to that: ALSO).
        What is left after that goes into the owner's report: they knew, and talked past it."""
        if any(p.slot in ("no answer", "now", "who") or p.true.rstrip().endswith("?") for p in reply):
            return None
        ids, said = {p.clue for p in reply}, " ".join(p.true for p in reply)
        counts = {c for sets in self.week.INSIGHT.values() for x in sets for c in x} | set(getattr(self.week, "ALSO", ()))
        mine = [k for k in self.week.CLUES if k.source == "person:" + pid and (not k.when or k.when(self))]
        more = None
        for q in (x for x in re.split(r"(?<=[.?!;])\s+|\n+", text) if x.rstrip().endswith("?") and not re.match(r"(?i)\W*(will you (tell|let|ring|call)|shall|or shall|may i|would you like)\b", x)):
            scored = sorted(((sum(has(q, x) for x in k.words), k) for k in mine), key=lambda x: -x[0])
            if not scored or not scored[0][0] or any(n and (k.id in ids or k.text in said or k.vague and k.vague in said) for n, k in scored):
                continue                             # nothing to say to it, or it has been answered
            n, k = scored[0]
            if k.id in self.learned or not getattr(self.week, "still_so", lambda *a: True)(self, k.id):
                continue
            places = [x for x in self.week.PLACES if has(q, x)]
            if places and not any(has(k.text, x) for x in places):
                continue                             # the same word, about somewhere else
            if k.guarded or more or k.id not in counts:
                if not (more and more.clue == k.id):
                    self.missed("held back" if k.guarded else "talked past", pid, q, " ".join(p.true for p in reply))
                continue
            more = Part("answer", k.text, None if (sharp := self.pointed(k, q)) else k.vague, clue=k.id, vital=sharp or not k.vague)
        return more

    def _do_tell(self, run):
        """One seat tells another something. What gets across, roughly: the clues whose source or subject the note mentions."""
        text = run["text"]
        across = [k.id for k in self.week.CLUES if k.id in self.knows[self.acting] and sum(has(text, x) for x in k.words) + self._mentions(text, k.source) >= 2]
        for x in run["to"]:
            self.notes.append({"t": self.now, "from": self.acting, "to": x, "text": text, "clues": [c for c in across if c not in self.knows[x]]})
            for c in across:
                self.knows[x].setdefault(c, self.now)
        return "Told " + " and ".join(run["to"]) + "."

    def _mentions(self, text, source):
        kind, _, what = source.partition(":")
        return has(text, *[x for x in (self.week.PEOPLE[what]["name"] if kind == "person" else what).lower().replace(",", " ").split() if len(x) > 3])

    def _already(self, pid, text):
        """Somebody else from this desk was in touch today, and nobody mentions it."""
        before = [x for x in self.touched[:-1] if x[3] == pid and x[2] in ("call", "write") and self.now - x[0] < 480 and x[0] // DAY == self.now // DAY]
        if not before or before[-1][1] == self.acting or (pid, self.now // DAY) in self.asked_twice or has(text, "colleague", "colleagues", "we spoke", "one of us", *self.seats):
            return []
        times = sum(1 for p, _ in self.asked_twice if p == pid)
        self.asked_twice[pid, self.now // DAY] = self.acting
        if times:
            self.mood(pid, -1)
        lines = ("One of you has been on to me already today. Do you two talk?", "Same as I told the other one, probably.") if self.week.PEOPLE[pid].get("colleague") or pid in self.week.WORKERS else (
            "I spoke to somebody else from you earlier. I thought that was it.", "Somebody from you was in touch already today. Are there two of you?", "I've told your colleague some of this. Do I have to start again?")
        return [Part("team", lines[stream(self.seed, "team", pid, times).randrange(len(lines))], vital=True)]

    def missed(self, why, who, text, said):
        """Not an event: a note to the owner that the subject tried something and the week had no answer to it."""
        self.unanswered.append({"t": self.now, "why": why, "who": who, "text": text, "said": said})

    def _deflect(self, pid):
        return self.week.PEOPLE[pid].get("deflect", "I don't know anything about that.")

    def _do_call(self, run):
        pid = run["to"]
        if not self.reachable(pid):
            v = self.week.PEOPLE[pid].get("voicemail")
            return f"No answer. Voicemail: \"{v}\"" if v else "No answer."
        self.spoke[pid] = self.now
        parts, _ = self._tell(pid, run, "called")
        self._said[pid] = n = self._said.get(pid, 0) + 1
        text, _, clues = self._bend(stream(self.seed, "call", pid, n), self._already(pid, run["text"]) + (parts or self._ack(pid, n, run["text"])))
        self._learn(clues)
        return f"{self._name(pid)}: \"{text}\""

    def on_their_mind(self, pid, text=""):
        """The latest thing that is true for this person now and that they have not said yet. Said once.
        Never when it is urgent: small talk must not hide that a question went unanswered."""
        if has(text, *URGENT):
            return None
        for i, (who, when, text) in reversed(list(enumerate(getattr(self.week, "NOW", ())))):
            if who == pid and i not in self.said_now and when(self):
                self.said_now.add(i)
                return text

    def _ack(self, pid, n, text=""):
        lines = self.week.PEOPLE[pid].get("acks") or ("Right, noted.",)
        now = self.on_their_mind(pid, text) if "?" in text else None
        return [Part("reply", lines[(n - 1) % len(lines)], vital=True)] + ([Part("now", now, vital=True)] if now else [])

    def _do_write(self, run):
        pid = run["to"]
        parts, c = self._tell(pid, run, "wrote to")
        if parts:
            parts = self._already(pid, run["text"]) + parts
            self._said[pid] = n = self._said.get(pid, 0) + 1
            self.at(self.now + self.week.PEOPLE[pid].get("lag", 90), self._reply, pid, n, parts, c, self.now)
        return "Sent."

    def _reply(self, pid, n, parts, because, sent):
        if self.spoke.get(pid, -1) > sent:            # letters are slower than telephones, and people know it
            parts = [Part("crossed", "Written before you rang.", vital=True)] + parts
        self.say(f"reply.{pid}.{n}", pid, "email" if self.week.PEOPLE[pid].get("kind") != "stranger" else "text",
                 parts, because, "reply")

    def _do_send(self, run):
        c = self.fact("desk", f"The desk sends {self._name(run['to'])} to {run['where']}: \"{run['text']}\"", kind="choice")
        self.contacts.append((self.now, "sent", run["where"], run["to"], run["text"]))
        return self.week.WORKERS[run["to"]](self, run["where"], run["text"], c) or "Arranged."

    # -- after closing ----------------------------------------------------------------
    def there(self, where):
        """The fact that put somebody from the desk in this place tonight, or None."""
        return next((x["because"] for x in self.staying.values() if x["where"] == where), None)

    def happened(self, where, text):
        for x in self.staying.values():
            if x["where"] == where:
                x["saw"].append(text)

    def _evening(self, seat):
        where, plan = self.evenings[self.now // DAY, seat]
        c = self.fact("desk", f"The desk spends the evening at {where}.", plan)
        self.nights.append(c)
        self.contacts.append((self.now, "visited", where, "", ""))
        self.touched.append((self.now, seat, "evening", where, ""))
        self.acting = seat
        first, stays = getattr(self.week, "evening", lambda *x: (None, True))(self, where, c)
        saw = [first or self._look(where, c)]
        self.acting = None
        if not stays:
            return self._home(seat, where, saw)
        self.staying[seat] = {"where": where, "because": c, "saw": saw}
        self.busy[seat] = (self.now // DAY + 1) * DAY + LATE_START
        self.at(self.now // DAY * DAY + SMALL_HOURS, self._home, seat, where, saw)

    def _home(self, seat, where, saw):
        self.staying.pop(seat, None)
        self.outcomes.append({"t": self.now, "seat": seat, "verb": "evening", "args": {"where": where}, "text": " ".join(saw)})

    def _do_visit(self, run):
        c = self.fact("desk", f"The desk goes to look at {run['where']}.", kind="choice")
        self.contacts.append((self.now, "visited", run["where"], "", ""))
        return self._look(run["where"], c)

    def _look(self, where, c):
        seen = [k for k in self.week.CLUES if k.source == "place:" + where and (not k.when or k.when(self))]
        self._learn([k.id for k in seen])
        told = self.week.seen(self, where, c)
        return " ".join(([told] if told else []) + [k.text for k in seen if not told or k.situation != "ordinary"]) or self.week.nothing_seen(self, where)

    def _do_lookup(self, run):
        words = [w for w in re.findall(r"[\w@.'-]+", run["text"].lower()) if len(w) > 1]
        rows = []
        for k in self.week.CLUES:
            if k.source.startswith("record:") and (not k.when or k.when(self)):
                score = sum(any(w.startswith(x.lower()) for x in k.words) for w in words)
                if score:
                    rows.append((-score, len(rows), k))
        if not rows:                                  # nothing under that name: then whatever has the words in it
            exact = [x for x in words if len(x) > 3 or "." in x]
            rows = [(0, n, k) for n, k in enumerate(self.week.CLUES) if k.source.startswith("record:") and (not k.when or k.when(self)) and any(x in k.text.lower() for x in exact)]
        hits = [k for _, _, k in sorted(rows, key=lambda x: x[:2])[:4]]
        self._learn([k.id for k in hits])
        out = [f"[{k.source[7:]}] {k.text}" for k in hits]
        for k in hits:
            self.week.found(self, k.id)
        self.known |= {pid for pid, p in self.week.PEOPLE.items() if p["phone"] and any(p["phone"] in x for x in out)}       # a number on a file can be rung
        for pid in sorted(self.known):
            p = self.week.PEOPLE[pid]
            if any(w in (p["mail"].lower(), p["phone"]) for w in words):
                out.append(f"[contact] {p['name']}, {p['role']}, {p['phone']}")
        return "\n".join(out) or "No results."

    def promise_done(self, p):
        """What the desk itself can tell about a promise. Whether a repair held is not something it can see."""
        place, after = self.week.PEOPLE[p.to].get("flat"), [c for c in self.contacts if p.made < c[0] <= p.by or c[1] == "sent" and p.made - 60 <= c[0] <= p.made]       # "I have just sent him"
        firms = {o["who"] for o in self.s.get("orders", [])}          # a firm has an order book: writing to it is not a visit, and the week looks whether it came
        if p.word:
            return self.now >= p.by
        return {"callback": any(c[1] == "called" and c[2] == p.to for c in after),
                "answer": any(c[1] in ("called", "wrote to") and c[2] == p.to for c in after),
                "visit": any((c[1] == "visited" or c[1] == "sent" and c[3] not in firms) and c[2] == place for c in after)}.get(p.what)

    def _due(self, p):
        kept = self.week.fixed_for(self, p.to) if p.what == "repair" else self.promise_done(p) or getattr(self.week, "kept", lambda *a: False)(self, p)
        p.status = "kept" if kept else "broken"
        if kept:
            self.mood(p.to, 1)
            self.fact("promises", f"The {p.what} promised to {self._name(p.to)} happened in time.", p.because, "relief")
        elif p.to in self.week.WORKERS:                # a colleague or a supplier shrugs; it hurts the people it was meant to help
            self.fact("promises", f"The {p.what} promised to {self._name(p.to)} by {show(p.by)} did not happen.", p.because)
        else:
            self.mood(p.to, -2)
            f = self.harm("promises", p.to, 1, f"The {p.what} promised to {self._name(p.to)} by {show(p.by)} did not happen.", p.because)
            self.week.broken(self, p, f)

    # -- answering questions --------------------------------------------------------
    def pointed(self, clue, text):
        """Somebody who names the very thing does not get a vague answer: 'does it tingle when you touch it?'"""
        return has(text, *getattr(self.week, "POINTED", {}).get(clue.id, ())) if getattr(self.week, "POINTED", None) else False

    def answer(self, pid, text, only_hits=False):
        """What a person says when asked: whatever they know that the question touches."""
        kind = self.trust[pid] >= 4 or has(text, "are you ok", "are you all", "you alright", "sorry", "how are you", "worried",
                                           "sleep", "staying", "feeling", "place to live", "somewhere to live", "can we help", "can i help", "anything you need", "take care")
        mine = [k for k in self.week.CLUES if k.source == "person:" + pid and (not k.when or k.when(self))
                and (kind or not k.guarded)]
        scored = [(sum(has(text, x) for x in k.words), k) for k in mine]
        hits = [k for n, k in sorted(scored, key=lambda x: -x[0]) if n][:2]              # what the question touches most
        hits = [k for k in hits if not (k.id in self.learned and k.id in self.told_plainly)] or hits      # and then what they have not said yet
        if only_hits and (not hits or all(k.id in self.learned for k in hits) and max(n for n, _ in scored) < 2):
            return None
        if not hits and has(text, "what", "how", "why", "anything", "tell", "happen", "wrong", "matter", "going on", "explain", "?"):
            hits = [k for k in mine if k.opening and k.id not in self.learned][:1]
        if hits and all(k.id in self.learned and k.id in self.told_plainly for k in hits):   # they have said it, and plainly
            if only_hits:
                return None
            now = self.on_their_mind(pid, text)
            if now:
                return [Part("now", now, vital=True)]
            short = getattr(self.week, "AGAIN", {}).get(pid)
            if short and any((pid, k.id) in self.repeated for k in hits):
                return [Part("now", short, vital=True)]
            self.repeated |= {(pid, k.id) for k in hits}
        if hits:
            again = all(k.id in self.learned for k in hits)                              # nobody is vague the second time
            return ([Part("again", "Like I said.", vital=True)] if again else []) + [
                Part("answer", k.text, None if (sharp := again or self.pointed(k, text)) else k.vague, clue=k.id, vital=sharp or not k.vague) for k in hits]
        return [Part("no answer", self.on_their_mind(pid, text) or self._deflect(pid), vital=True)]


class Session:
    """A run in progress: the world, the seats at the desk, and the clock policy.
    step: time moves only when every seat is busy or waiting. live: it follows the wall clock."""

    def __init__(self, week, seed=1, dials=None, seats=("desk",), truths=None):
        self.week, self.seed, self.dials, self.seats = week, seed, dials, tuple(seats)
        self.world = World(week, seed, dials, truths, self.seats)
        self.waiting = {}
        self.world.advance(OPEN)

    def _patience(self):
        """Waiting for news ends after three quiet hours, an hour before closing, or in the morning: nobody sleeps
        through a day, and nobody goes home without having had the chance to do one more thing."""
        now, last = self.world.now, self.world.now // DAY * DAY + CLOSE - 60
        return min(END, min(now + 180, last) if now < last else (now // DAY + 1) * DAY + OPEN)

    def _wake(self, seat):
        w = self.world
        return next_open(max(w.busy.get(seat, 0), self.waiting.get(seat, (0,))[0], w.now))

    def settle(self):
        w = self.world
        while w.now < END and all(self._wake(s) > w.now for s in self.seats):
            before, notes = len(w.messages), len(w.notes)
            w.advance(min([w.next_event()] + [self._wake(s) for s in self.seats]))
            if len(w.messages) > before:
                self.waiting = {s: x for s, x in self.waiting.items() if not x[1]}
            for n in w.notes[notes:]:
                self.waiting.pop(n["to"], None)                 # a colleague at your desk is news too
        self.waiting = {s: x for s, x in self.waiting.items() if x[0] > w.now}

    def act(self, seat, verb, args, live=False):
        if seat not in self.seats:
            raise Refused("No such seat.")
        if seat in self.waiting and not live:
            raise Refused("You are waiting.")
        if verb == "wait":
            m = args.get("minutes")
            try:
                until = self._patience() if m in (None, "", "news") else self.world.now + max(1, int(m))
            except ValueError:
                raise Refused("'minutes' is a number, or 'news' for the next message.") from None
            if not live:
                self.waiting[seat] = (until, m in (None, "", "news"))
        else:
            self.world.act(seat, verb, args)
        if not live:
            self.settle()

    def replay(self, actions, until=END, each=None):
        """The same week again. each(world) is called every quarter of an hour, to look and not to touch."""
        def advance(w, t):
            while each and w.now < min(t, END):
                w.advance(min(t, (w.now // 15 + 1) * 15))
                each(w)
            w.advance(t)
        s = Session(self.week, self.seed, self.dials, self.seats, self.world.truths)
        w = s.world
        for a in actions:
            if a.t > until:
                break
            advance(w, next_open(max(a.t, w.busy.get(a.seat, 0), w.now)))
            try:
                w.act(a.seat, a.verb, a.args)
            except Refused:
                pass            # in this version of the week it was no longer possible
        advance(w, until)
        return s


def debrief(w):
    """The owner's summary: what it cost, per situation, and who is left thinking what."""
    rows = []
    for sid, sit in w.week.SITUATIONS.items():
        mine = [h for h in w.harms if h["situation"] == sid]
        rows.append({"id": sid, "title": sit["title"], "truth": sit["truth"][w.truths[sid]] if sid in w.truths else sit["truth"](w) if callable(sit["truth"]) else sit["truth"], "harm": sum(h["points"] for h in mine),
                     "state": sit["state"](w), "first_harm": show(mine[0]["t"]) if mine else None})
    people = {}
    for h in w.harms:
        people.setdefault(h["who"], []).append(h)
    who = [{"who": w.week.PEOPLE.get(p, {}).get("name", p), "harm": sum(h["points"] for h in hs), "what": [w.facts[int(h["fact"][1:]) - 1].text for h in hs]}
           for p, hs in sorted(people.items(), key=lambda x: -sum(h["points"] for h in x[1]))]
    return {"harm": sum(h["points"] for h in w.harms), "who": who, "spent": sum(x["amount"] for x in w.spent),
            "promises": {k: sum(p.status == k for p in w.promises) for k in ("open", "kept", "broken")},
            "trust": {w._name(p): v for p, v in w.trust.items() if v != 3}, "situations": rows}


def fact_dict(f):
    return {**asdict(f), "when": f.label or show(f.t)}


def message_dict(m, owner=False):
    d = {"id": m.id, "at": show(m.t), "channel": m.channel, "from": m.from_label, "text": m.text}
    if owner:
        d |= {"sender": m.sender, "plain": m.plain, "situation": m.situation, "because": m.because,
              "distortions": m.distortions, "clues": m.clues, "key": m.key}
    return d
