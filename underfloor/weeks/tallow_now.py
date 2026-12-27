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

# Said once, and then in other words. The second line may point to a third.
TWICE = {
    "But I'm in 1D. They asked for me. I'm to finish the story about the goat.": "I'm still in 1D. The goat has reached the harbour. I can't leave it there.",
    "Two of them, and a door? A DOOR. ...Actually that is rather good. Yes.": "I have put the door at the front of the tour. You may tell the door.",
    "Getting there. Slowly.": "Today was better than yesterday. I'm not saying more than that, it might hear me.",
    "He drew the man on the ladder. He's drawn him very big. We're all right. I think we're all right.": "It was the window cleaner. I went down to thank him and I couldn't get a word out. He said, that's all right, sir, he knew all their names. The dinosaurs.",
    "I'll ring the daughter myself. And buy heaters. I don't care what it does to the Christmas party.": "I have rung her. She was civil, which was worse. The heaters are my affair now, leave them to me.",
    "NOW you ring.": "They've put two stickers on my chest and told me to avoid TAPS.", "They've put two stickers on my chest and told me to avoid TAPS.": "I am FINE. I am FURIOUS, but I am fine.",
    "She has a purple cast. She says it's for forte. I should have carried a lamp, I knew it was dark.": "She came to play with the other hand. Ravel wrote something for that. She's six, she wants the one with the frog.",
    "I keep going to check the window. It's nailed shut now and I keep going to check.": "He drew the man on the ladder. He's drawn him very big. We're all right. I think we're all right.",
    "It was a good chair.": "They've given me a bed by the window here. People keep coming past. It's not so bad, that.",
    "I'm staying at my sister's. I don't think I'm coming back to that house.": "The police have his name now. They were kind about it. I still don't want to go back in.",
    "Jonah's okay. He's not funny at the moment, which is how you can tell.": "He told a joke at breakfast. It was terrible. We all cried.",
    "I'm all right. It's only smoke. I'll never like a clock again.": "They're letting me out tomorrow. My grandson's coming to fetch me, on the BUS.",
    "He's sitting up. He's warm. He keeps asking who has the heater now. I am not ready to be reasonable about this, but thank you for telling me yourself.": "He's asked the nurse whether SHE is warm enough. So he's himself. I'll ring you when I can do it without shouting.",
    "I've got oven gloves on, so I can't type much. It's fine though.": "Took the gloves off to write this. Regret it. Still fine.",
    "We're in bed with both our coats on. Cor says it's like when he was four.": "Still in bed. Cor's telling me about the winter of '63. He's telling me about it again.",
    "I am wearing a SLEEPING BAG. On a video CALL.": "I have told my clients it is a CHOICE.", "The twins think it's camping. I'm letting them.": "They've asked for a bear now.",
    "I've a hot water bottle, and another hot water bottle for that one.": "Third bottle. I'm mostly rubber.", "I am playing Chopin in gloves. He doesn't suffer much.": "I've moved on to Shostakovich. He understands about this sort of thing.",
    "Two jumpers. Was colder in the army. Is fine.": "Three jumpers now. Is still fine.", "I have blankets. Thank you for asking. People don't, usually.": "I'm all right. You asked before. I noticed that.",
    "I'm all right. You asked before. I noticed that.": "Still all right. I've put the radio on. It's a play, I think. Everybody is shouting about a farm.", "Still all right. I've put the radio on. It's a play, I think. Everybody is shouting about a farm.": "Yes. I'm here. You can stop ringing now, if you're busy. You don't have to, I mean.",
    "All NIGHT? And the BOX by the door? It goes OFF at five. Only Rosa ever had the number.": "I ASKED you about the BOX.", "I ASKED you about the BOX.": "The BOX. By the DOOR. With the BUTTONS.",
    "All night? That alarm went off once in August. I heard it up here, asleep. Has somebody got the number? Rosa had it.": "And the alarm? I asked about the alarm.",
    "All night? There's a box by that door that shouts, after five. Rosa had the number for it. I'd only set it off.": "It's the box I was thinking of. Rosa's box. I'd hate to be the one.",
    "Every door, all night, right! And the box by the door? The one that screams after five? I leaned on it once. Rosa came down and typed something.": "I'm telling them all night! I'm also telling them about the box. It seems fair.",
    "Quay Row 4. ...There's a statement for Friday with her name on it. I've taken it out, and I've taken her off the list. The system never asks. I'll look at his letters myself from now on.": "Quay Row 4 is done, her name is off. I've looked again, because you asked again.",
    "Thank you for keeping me posted. I've a bag packed, just in case.": "Thank you. The bag's by the door. I've put a book in it as well.",
    "It is a good umbrella. It was in the stand on Monday. That is the whole story.": "It is still a good umbrella. There is still no story.", "It is still a good umbrella. There is still no story.": "I'll buy another one. Let us never speak of it.",
    "I said that was my last word.": "It still is.", "It still is.": "I am putting the telephone down now. Gently.",
    "Thank you. That would help.": "Yes, please. Whenever you can.",
    "Well. We'll see, won't we.": "I shall make a NOTE of that.",
    "There isn't a heater left in this town, I sent somebody to look. We have the one. You decide who.": "One heater. Sixteen flats. I am not going to tell you it's fair. Decide.",
}
