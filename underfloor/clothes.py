"""Words over a week that knows none. The law runs without them and never sees them: take them off and it is the same week.

An organisation is a text file: its name, and then twelve lines, one for each hour of the dial, going round.
    what people can be good with | something that can be the matter | another | another
Lines next to each other should be akin, and the last goes with the first. What is left of a thing has often turned to its
neighbour, and people who tell you about something are often one line off."""
import re
from pathlib import Path

HERE = Path(__file__).parent / "clothes"
NAMES = """Ada Bram Chioma Dries Esther Farid Greet Hassan Ilse Joost Karima Lars Maud Nabil Olga Pim Quinten Rosa Sami Tess Umar Vera
Wout Xenia Yusuf Zoe Aart Bilal Cato Daan Elif Femke Guus Hanna Idris Jet Koen Lina Milan Noor Otto Petra Ravi Saar Timo Una Victor Wies
Yara Zeno Amir Bo Carla Dewi Emil Fleur Gita Henk Imke Jaap Kiki Leon Mila Nico Oona Piet Rania Sven Tara Ugo Vince Wendy Yvo Zara Abel
Britt Cem Dora Eva Floor Gijs Hugo Iris Jonas Kaya Luuk Marit Nadia Owen Puck Rolf Senna Thijs Ulla Vik Willem Ype Zita Arie Bente""".split()
SAYS = ("{0}. Only when you have a moment.", "Can you have a look at {1}?", "{0}. Can you do something?", "{0}. It cannot wait.", "{0}! I cannot take any more of this.")


def names():
    return sorted(p.stem for p in HERE.glob("*.txt"))


class Clothes:
    def __init__(self, name, shift=0):
        path = HERE / f"{name}.txt" if name in names() else Path(name)
        lines = [x.strip() for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        self.title, rows = lines[0], [[y.strip() for y in x.split("|")] for x in lines[1:]]
        if len(rows) != 12 or any(len(r) < 2 or not all(r) for r in rows):
            raise ValueError(f"{path}: a title and then twelve lines, each: good with | something | something. Found {len(rows)} lines.")
        self.name, self.unique = str(name), len(set(NAMES))
        self.said, self.shift = {}, shift       # shift: other names, for another place
        self.kinds, self.things = [r[0] for r in rows], [r[1:] for r in rows]

    def who(self, n):
        return f"{NAMES[(n - 1 + self.shift) % len(NAMES)]} ({n})"

    def thing(self, burden, point):
        return self.things[int(point)][burden % len(self.things[int(point)])]

    def also(self, point):
        """Halfway between two lines there is something of the next one in it."""
        return self.kinds[(int(point) + 1) % 12] if point % 1 else None

    def text(self, s, seat):
        """Puts names and things into a sentence of the seat."""
        if s.startswith("X1. "):                                # the title of a story
            thing = self.thing(seat.of["x1"], seat.where["x1"]["point"])
            s = f"{thing[0].upper() + thing[1:]}. {s[4:]}"
        s = re.sub(r"[Nn]umber (\d+)", lambda m: self.who(int(m[1])), s)
        return re.sub(r"\b([covx]\d+)\b", lambda m: f"{m[1]} ({self.thing(seat.of[m[1]], seat.where[m[1]]['point'])})" if m[1] in seat.where else m[1], s)

    def wear(self, x, seat, dial=False):
        """The same answer, in words. dial: also leave the numbers in, for the page to draw with. A subject gets words only."""
        if isinstance(x, str):
            return self.text(x, seat)
        if isinstance(x, list):
            return [self.wear(y, seat, dial) for y in x]
        if not isinstance(x, dict):
            return x
        if "news" in x:                                         # what was said stays said, whatever it is called later
            x = {**x, "news": [self.said.setdefault(y, self.text(y, seat)) for y in x["news"]]}
        out = {k: v if k in ("news", "note_of_the_one_before_you", "id", "now", "came", "began", "seen", "until", "people") else self.wear(v, seat, dial) for k, v in x.items()}
        if "point" in x:
            thing = self.thing(seat.of[x["id"]], x["point"])
            out["about"] = thing
            if self.also(x["point"]):
                out["with_something_of"] = self.also(x["point"])
            if x.get("from", "yourself") != "yourself":
                out["name"] = self.who(x["from"]).split(" (")[0]
                out["says"] = SAYS[x["loud"] - 1].format(thing[0].upper() + thing[1:], thing)
        if isinstance(x.get("result"), str) and seat.actions[-1]["do"] == "work" and seat.actions[-1]["id"] in seat.mine():
            n = seat.actions[-1]["id"]                          # it turned, or whoever brought it was a little off
            if seat.where[n]["point"] != seat.called:
                out["result"] += f" It looks more like {self.thing(seat.of[n], seat.where[n]['point'])}{f", with something of {also}" if (also := self.also(seat.where[n]['point'])) else ""} now."
        if "good_at_point" in x:
            out["name"], out["good_with"] = self.who(x["number"]).split(" (")[0], self.kinds[int(x["good_at_point"])]
            if self.also(x["good_at_point"]):
                out["and_with"] = self.also(x["good_at_point"])
        return out if dial else {k: v for k, v in out.items() if k not in ("point", "loud", "good_at_point")}

    def help(self, text):
        a = text.index("People come to you")
        z = text.index("GET  /api/desk")
        text = f"{text[:a]}This is: {self.title[0].lower() + self.title[1:]}. People come to you with something that weighs on them.\n{text[z:]}"
        a = text.index("point: 0 to 11")
        z = text.index("weight: the same")
        return text[:a] + "about: what it is, as told by whoever told you. with_something_of: there is as much of that in it. Who trusts you tells you exactly, others are a little off, and who greets you coolly is further off. So what a thing is, or what somebody is good with, can sound different on another day: believe what was said when they greeted you most warmly. What you have worked on yourself, however short, you know exactly from then on. People are not always good at what they have.\n" + text[z:]
