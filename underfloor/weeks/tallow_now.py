"""What is on people's minds at Tallow Court, hour by hour. See quill_now.py: the same idea, for the housing week."""
from ..engine import T
from .quill_now import N


def cold(w):
    return w.s.get("boiler") == "dead"


def away(pid):
    return lambda w: not w.s.get("away:" + pid) and not (pid == "okafor" and w.s.get("okafor_away"))


NOW = [
    N("okafor", "Mon 08:00", "Tue 18:00", "I was doing the crossword. Seven letters, 'patient'. I had 'waiting', and it fits, but it's wrong."),
    N("okafor", "Tue 18:00", "Thu 05:00", "The children on the stairs said good evening to me. All of them, in turn. I had to say it five times."),
    N("okafor", "Thu 08:00", "Fri 12:00", "There are flowers on the inside of my window, made of ice. My wife would have drawn them.", lambda w: cold(w) and away("okafor")(w)),
    N("pauline", "Mon 09:00", "Tue 18:00", "I have written to the council about the hedge, to the baker about his bread, and to you. You're the only one who rings."),
    N("pauline", "Tue 18:00", "Thu 05:00", "I've had my hair done. Nobody has remarked on it. I'm only saying."),
    N("pauline", "Fri 09:00", "Fri 17:00", "I've been round the whole landing with a flask. Don't tell anyone, they'll expect it.", away("pauline")),
    N("halima", "Mon 08:00", "Wed 20:00", "Sorry, I had the radio on low. I like it on when I'm in the kitchen."),
    N("halima", "Wed 20:00", "Fri 17:00", "I made too much rice. I always make too much. I'm sorry, what were you asking?"),
    N("zhou", "Mon 15:00", "Wed 12:00", "I just woke up. Is it still today?"),
    N("zhou", "Wed 12:00", "Fri 17:00", "Long night. A man thanked me for his breakfast, and it was the wrong breakfast."),
    N("sam", "Mon 08:00", "Tue 23:00", "Sorry, on my break, I've got nine minutes and a sandwich."),
    N("sam", "Wed 08:00", "Thu 11:00", "I did a double yesterday. I put my keys in the fridge. It's fine."),
    N("samira", "Mon 08:00", "Wed 20:00", "One second. No, the baby has the phone. There. No. There."),
    N("samira", "Wed 20:00", "Fri 17:00", "She laughed today, the little one. At a sock. I haven't slept, but she laughed at a sock."),
    N("winkel", "Mon 07:00", "Wed 12:00", "I've a file. I've had a file since 1994. It's in two boxes now."),
    N("winkel", "Wed 12:00", "Fri 17:00", "I was up at four, with a torch. Somebody has to be."),
    N("noor", "Mon 16:00", "Wed 12:00", "i made 12 posters. i ran out of orange"),
    N("noor", "Wed 16:00", "Fri 17:00", "my teacher said i can do my talk about admiral. i have to do it on friday"),
    N("joris", "Mon 08:00", "Tue 17:00", "I've found the key that opens the cupboard with the keys! That's my whole morning!"),
    N("joris", "Wed 09:00", "Thu 05:00", "I've got paint on my phone! If I sound green, that's why!", lambda w: w.s.get("lobby") in ("painting", "painted")),
    N("joris", "Thu 08:00", "Fri 12:00", "I've been up all those stairs eleven times! I've met everybody! They're all nice, and they're all furious!", cold),
    N("teun", "Mon 08:00", "Mon 18:00", "Eating my lunch. It's a good lunch."),
    N("teun", "Thu 08:00", "Fri 17:00", "Still coughing. Tools don't mind.", away("teun")),
    N("accounts", "Mon 09:00", "Wed 12:00", "I'm four cents out. I've been four cents out since October."),
    N("accounts", "Wed 12:00", "Fri 17:00", "We've a concert on Saturday. Second clarinet. You don't notice the second clarinet unless I stop."),
    N("it", "Mon 09:00", "Fri 17:00", "I'm on hold with our own supplier. I know all the words now."),
    N("director", "Mon 09:00", "Wed 12:00", "I am in a corridor. I live in corridors this week. Yes?"),
    N("director", "Wed 12:00", "Thu 14:00", "The inspector's assistant has asked whether we have a biscuit policy. I said yes. Find out."),
    N("rosa", "Mon 09:00", "Fri 17:00", "Twenty-two years I had that building, love, and I still wake up when it's windy."),
    N("ngozi", "Wed 16:40", "Fri 08:00", "I'm in the car park at work. It's the only place I can ring from without somebody handing me something."),
    N("tenant2c", "Mon 10:00", "Fri 17:00", "I'm learning the trombone. Has anybody said anything? They haven't said anything to me. They've said it to the door."),
]

AGAIN = {
    "okafor": "I believe I told you. It doesn't matter.", "pauline": "I have TOLD you that. It's in my letter.", "halima": "I said. Sorry. That's all there is.", "zhou": "Same as I said. I'm going back to bed.",
    "sam": "Yeah, like I said, that's it really.", "samira": "Sorry, didn't I say? I've lost track of who I've told.", "winkel": "It's in the FILE.", "noor": "i already told you that", "joris": "Same as last time!",
    "teun": "Said that.", "accounts": "The ledger hasn't changed since you last asked.", "it": "That's already in your ticket.", "director": "I have answered that. Use your judgement.",
    "rosa": "I told you that, love. Write it on the wall, I always did.", "ngozi": "I've already told you that.", "tenant2c": "What I said. It hasn't moved.",
}
