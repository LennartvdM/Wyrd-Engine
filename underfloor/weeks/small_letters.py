"""Ten small letters in the middle of the week. Each has a harmless and a serious version, and the letter is
word for word the same in both. The seed decides which are serious: always five of the eight repairs and one of
the two calls for company. There is one technician. The letters never say which is which, only asking or looking does. Nor does the tone:
each can arrive calm or angry, and half of the serious ones and half of the harmless ones are angry, every week."""
from ..engine import DAY, Clue, Part as P, T, has, stream

# flat, who writes, when, when it goes wrong, how bad. `stop` is sensible advice that holds things until somebody comes.
SMALL = {
    "1b": dict(flat="1B", pid="holt", sent="Tue 12:50", due="Wed 20:00", points=3, title="Ticking in 1B",
               letter=[P("what", "There's a small tick in my fuse box. Tick, tick. Is that the new meter?", vital=True), P("where", "Holt, 1B.")],
               vague="It ticks. I've got used to it.",
               bad="It's warm when I lay my hand on it. I've moved the tea towels away from it.", fine="My grandson came to look. It's the clock on top of it. It is only the clock on top of it.",
               see_bad="The fuse box is ticking, and it is warm. There is a brown stain spreading from one corner.", see_fine="The fuse box is silent. The clock standing on it is not.",
               stop=("switch", "turn it off", "turn off", "at the main", "mains", "unplug", "breaker", "power off"), stop_says="Off at the main, then. I've candles. It'll be like the strikes.", stop_harm=(1, "Dagmar Holt sits in the dark and the cold rather than bother anyone again."),
               harm="The fuse box in 1B burns out in the evening. Dagmar Holt breathes in the smoke.", after="There's been a small fire. I'm at the hospital, they say it's only smoke. It did tick, I did say.",
               done="1B fuse box was cooking. new breaker in. another day and thats a fire", nothing="1B its a clock", thanks="Not a tick out of it. I miss it a bit."),
    "4d": dict(flat="4D", pid="bos", sent="Tue 13:05", due="Wed 15:00", points=2, title="The tap in 4D",
               letter=[P("what", "Hi, the kitchen tap drips a bit. Whenever suits, I work from home anyway.", vital=True), P("who", "Astrid Bos, 4D.")],
               vague="It is DRIPPING. How many ways can one drip.",
               bad="It drips behind the cupboard as well now. The socket back there has gone green.", fine="It drips. Into the sink. Every four seconds, I've timed it, and so have my clients.",
               see_bad="The tap drips into the sink, and also down the wall behind the cupboard, onto a socket that has gone green.", see_fine="A tap drips into a sink. It is quite a good sink.",
               stop=("turn off", "turn the water", "stopcock", "socket", "unplug", "water off", "shut off", "switch off", "breaker"), stop_says="FINE. Water off, plug out. I am now washing up in the BATH. Write that down.", stop_harm=(0, ""),
               harm="The wet socket in 4D shorts. Astrid Bos gets a shock and loses the kitchen.", after="I have had an ELECTRIC SHOCK. From a TAP. I had told you about the TAP.",
               done="4D tap done. it was running onto a socket, thats dry and off now", nothing="4D new washer. took two minutes. she filmed it", thanks="It has stopped. I have informed my clients."),
    "2d": dict(flat="2D", pid="rooij", sent="Tue 13:15", due="Wed 17:00", points=3, title="The door of 2D",
               letter=[P("what", "Our front door sticks a little. We don't go out much, so it's all right.", vital=True), P("who", "Iris van Rooij, 2D, and Cor.")],
               vague="It sticks. It's an old door. We're old too.",
               bad="It hasn't opened since Sunday, from the inside. Cor says we've food till Friday.", fine="You have to give it a push. Cor gives it a push.",
               see_bad="Iris talks to you through the letterbox. The door does not move, from either side. Behind her somebody is coughing.", see_fine="The door sticks, and then it opens. Cor bows.",
               stop=("fire brigade", "112", "neighbour", "window", "locksmith", "break", "force", "push from"), stop_says="Cor doesn't want a fuss with firemen. But the boy from 2B is outside pushing now, and we can get a hand through.", stop_harm=(1, "Iris and Cor spend another night behind a door that opens the width of a hand."),
               harm="Cor van Rooij falls. The ambulance crew needs forty minutes to get through the door.", after="Cor fell. They had to saw the door. He's in hospital, he keeps apologising about the door.",
               done="2D door had dropped, they were locked in. planed it, new hinge. they gave me cake through the letterbox first", nothing="2D sticks a bit. gave it some wax", thanks="We went out! Only to the lobby. It was very nice."),
    "2q": dict(flat="Quay Row 2", pid="kuipers", sender="meals", sent="Tue 13:50", due="Wed 18:00", points=4, title="The tray on the step", kind="see",
               letter=[P("what", "Meals service here. No answer again at Quay Row 2, Mrs. Kuipers, so we left the tray on the step.", vital=True), P("detail", "Third time now. We have to charge for them all the same.")],
               vague="", bad="", fine="I'm at my sister's till Friday. I TOLD them. It's always fish.",
               see_bad="Three trays on the step. Through the letterbox you hear a voice, very small, saying it is quite all right. She fell on Sunday. You stay until the ambulance has her.", see_fine="Three trays on the step, and a neighbour's cat who has had the fish. A note in the window says: AT MY SISTER'S.",
               stop=(), stop_says="", stop_harm=(0, ""),
               harm="Greta Kuipers is found on her kitchen floor, where she has been since Sunday.", after="Our driver looked through the letterbox today. She was on the floor. Since SUNDAY. Didn't anyone go?", after_from="meals",
               done="went to Quay Row 2. shes been on the floor since sunday. ambulance has her, shes talking", nothing="Quay Row 2 nobody in, note in the window says shes at her sisters", thanks="They're very kind here. There's no fish."),
    "4b": dict(flat="4B", pid="menon", sent="Tue 14:10", due="Wed 14:00", points=4, title="The window in 4B",
               letter=[P("what", "The window in the twins' room doesn't quite shut. I'm sure you have more urgent things!", vital=True), P("where", "Ravi Menon, 4B.")],
               vague="It's just the window, honestly, whenever suits.",
               bad="The catch has come off. One of them worked out how to open it yesterday. He's three. He's very proud.", fine="There's a draught, that's all. I've put a towel along it.",
               see_bad="The catch is off. A small boy shows you how he can open the window all by himself. It is four floors down.", see_fine="A window with a towel along the bottom. It does not open at all, in fact. It is painted shut.",
               stop=("lock", "keep them out", "keep the", "another room", "somewhere else", "stay out of", "don't let", "do not let", "tie", "secur", "fasten", "wedge", "slept", "shut that room", "shut the room", "shouldn't be in", "should not be in", "other room", "front room", "living room", "move the", "sleep in", "wedge", "tape", "screw", "block", "out of that room", "out of the room", "nail"), stop_says="You're right. Of course you're right. We'll all sleep in the living room, they'll think it's a holiday.", stop_harm=(1, "The Menons sleep four to a room, and somebody sits against the bedroom door."),
               harm="One of the Menon twins is seen sitting on the outside sill, four floors up. A window cleaner talks him in.", after="He was OUTSIDE. On the ledge. A man on a ladder talked to him about dinosaurs until I got there. I can't stop shaking.",
               done="4B put a new catch and a stop on that window. kid could open it. four floors. glad i went", nothing="4B window is painted shut, just draughty", thanks="He's furious, he can't open it any more. Thank you. Thank you."),
    "4a": dict(flat="4A", pid="lindgren", sent="Tue 14:40", due="Wed 17:00", points=2, title="The light outside 4A",
               letter=[P("what", "The light on the top stairs is flickering. Very atmospheric! Bea Lindgren, 4A, piano.", vital=True)],
               vague="It has a sort of mood.",
               bad="Oh, it's gone out altogether now. I have pupils on Wednesday at five. The youngest is six, she counts the steps.", fine="It flickers in time to Satie, if you're generous. You can see perfectly well.",
               see_bad="The top flight is black. You find the last step with your shin.", see_fine="A light flickers at the top of the stairs. Somebody is playing along with it.",
               stop=("cancel", "postpone", "torch", "lamp", "meet them", "come down", "downstairs", "walk them", "candle", "another day"), stop_says="I'll meet them at the bottom with a bicycle lamp. They'll adore it.", stop_harm=(0, ""),
               harm="A six-year-old misses a step on the dark stairs outside 4A and breaks her wrist.", after="Little Saar fell on the stairs and broke her wrist. It was pitch dark. She has an exam in March.",
               done="top stairs light was dead, new fitting", nothing="4A changed the starter in the light. she played me something", thanks="Light! Rather harsh, but light."),
    "3d": dict(flat="3D", pid="wilk", sent="Tue 15:20", due="Wed 21:00", points=4, title="The fan in 3D",
               letter=[P("what", "Kitchen fan stopped. No hurry.", vital=True), P("where", "T. Wilk, 3D.")],
               vague="Is only a fan.",
               bad="I keep the gas on for the warmth, evenings. Fan is off, so, bit of headache. I sleep a lot. Is fine.", fine="Smells of onions in here. I like onions.",
               see_bad="The windows are running with wet. A gas ring is burning with no pan on it, and Tomasz has to think about what day it is.", see_fine="It smells of onions. Tomasz offers you some.",
               stop=("turn off", "turn the gas", "gas off", "open", "window", "don't use", "do not use", "stop using", "shut off", "switch off", "switched off", "turned off", "shut the gas", "heater off", "at the bottle", "open everything", "clean air", "ventilate", "get some air", "outside", "fresh air", "doctor", "monoxide"), stop_says="Gas off. Window open. Is cold. But okay, my head is better already, this is strange.", stop_harm=(1, "Tomasz Wilk goes without heat or a hot meal, because nobody came."),
               harm="Tomasz Wilk is found on the landing and cannot say his own name. Carbon monoxide.", after="They have taken Tomasz from 3D away. He didn't know me. The firemen say gas. I have a HEADACHE myself.", after_from="pauline",
               done="3D fan replaced. he was heating the place with the gas ring, ive told him never again. co alarm up", nothing="3D new fan. he gave me an onion", thanks="Fan is good. Too loud. Is good."),
    "2b": dict(flat="2B", pid="femi", sent="Wed 08:45", due="Thu 07:30", points=3, title="The shower in 2B",
               letter=[P("what", "Hey! Shower in 2B is being weird, there's four of us so it'd be great if someone could look sometime. Femi", vital=True)],
               vague="It's just being weird, you know?",
               bad="You get a sort of buzz off the tap. Like a joke pen. Jonah says it wakes him up.", fine="It goes cold after two minutes. We've got a rota. It's quite democratic.",
               see_bad="Femi dares you to touch the shower tap. It bites.", see_fine="A rota on the bathroom door, with a stopwatch on a string.",
               stop=("don't use", "do not use", "stop using", "nobody", "turn off", "switch off", "unplug", "breaker", "no one", "don't touch", "do not touch", "keep off"), stop_says="Okay okay, nobody touches it. Four of us. No showers. You'll hear from the neighbours.", stop_harm=(1, "Four students wash in a bucket and one of them misses an interview over it."),
               harm="Jonah in 2B is thrown across the bathroom by the shower and taken to hospital.", after="Jonah's in hospital. The shower basically threw him. We thought it was funny. It was funny till today.",
               done="2B shower was live. LIVE. earthed it now, nobody touch the old one", nothing="2B its the thermostat. theyve a rota, quite impressed", thanks="It's just water now! Boring. Great."),
    "5q": dict(flat="Quay Row 5", pid="lotte", sent="Wed 09:10", due="Thu 02:00", points=4, title="The lock at Quay Row 5",
               letter=[P("what", "Hello, how does it work if you want a different lock? And who pays for that? Lotte Vermeer, Quay Row 5.", vital=True)],
               vague="It's nothing dramatic. I was only wondering.",
               bad="He still has a key. My ex. On Sunday I woke up and he was sitting at the end of the bed.", fine="I dropped my key in the harbour. I've the spare, I just feel silly.",
               see_bad="Lotte opens after asking twice who it is. There is a chair by the door with the back broken off.", see_fine="Lotte shows you where the key went in. You both look at the harbour for a bit.",
               stop=("sister", "stay with", "friend", "somewhere else", "police", "112", "chain", "bolt", "chair", "not alone", "hotel", "another place"), stop_says="My sister's, then. It's two buses. Okay. I'll go tonight.", stop_harm=(1, "Lotte Vermeer sleeps on her sister's sofa because her own door has the old lock."),
               harm="He lets himself in at Quay Row 5 in the night. Lotte Vermeer gets out through the kitchen window.", after="He came back last night. I got out. I'm at my sister's. I did ask about the lock.",
               done="new lock on Quay Row 5. two keys, both hers. put a chain on as well", nothing="Quay Row 5 lock is fine, cut her a spare key", thanks="I slept. The whole night. I'd forgotten."),
    "4q": dict(flat="Quay Row 4", pid="dennis", sent="Wed 10:10", due="Thu 20:00", points=2, title="The chair at Quay Row 4", kind="see",
               letter=[P("what", "My wife had one of those chairs that lift you up. Does that go back to you? Dennis Brandt, Quay Row 4.", vital=True)],
               vague="It's only the chair I was asking about.",
               bad="She died on the third. You're the first person I've spoken to since the funeral, I think. It's a good chair.", fine="My daughter's here clearing out. She says it's yours, I say it's ours. We've a bet on.",
               see_bad="Dennis has laid the table for one and a half. He shows you how the chair goes up and down. You stay for two cups.", see_fine="Dennis and his daughter are taking turns in the chair.",
               stop=("visit", "come by", "come and", "drop in", "coffee", "sorry for your loss", "sorry about your wife", "company", "talk", "daughter", "family"), stop_says="That's kind. I'd put the kettle on for that.", stop_harm=(1, "Dennis Brandt puts the kettle on and looks out of the window until it is dark."),
               harm="Dennis Brandt puts the chair out on the pavement himself, and sits in it in the frost until somebody notices.", after="We found the man from number 4 on the pavement, in a chair, half frozen. Do you people know him?", after_from="meals",
               done="carried that chair at Quay Row 4 up and down for a bit. think he just wanted someone to talk to. stayed for coffee", nothing="Quay Row 4 its their own chair. daughter won ten euros", thanks="I'm going to keep the chair. It's a good chair."),
}
BY_PID = {e["pid"]: k for k, e in SMALL.items()}
BY_FLAT = {e["flat"]: k for k, e in SMALL.items()}


def _res(name, flat, phone, mail, lag, deflect, hours=(8, 21)):
    return dict(name=name, role="resident", flat=flat, phone=phone, mail=mail, hours=[hours], lag=lag, deflect=deflect)


# what each letter is about: asked about something else a second time, they do not sing the same song again
ABOUT = {"1b": ("fuse", "tick", "clock", "meter", "box", "power", "electric", "warm"), "4d": ("tap", "drip", "water", "socket", "cupboard", "leak"), "2d": ("door", "stick", "stuck", "open", "shut", "hinge", "get out", "go out"),
         "2q": ("tray", "fall", "fell", "sister", "meals", "food"), "4b": ("window", "catch", "twins", "draught", "shut"), "4a": ("light", "stair", "dark", "lamp", "flicker"), "3d": ("fan", "gas", "headache", "head", "kitchen", "smell"),
         "2b": ("shower", "tap", "buzz", "shock", "water", "wash"), "5q": ("lock", "key", "ex", "door", "safe"), "4q": ("chair", "wife", "yours", "borrow", "belong")}

PEOPLE = {
    "holt": _res("Dagmar Holt", "1B", "555-0121", "d.holt@post.example", 90, "I drove a bus for thirty years. I don't gossip."),
    "femi": _res("Femi Adeyemi", "2B", "555-0141", "femi.a@post.example", 60, "No clue, sorry! Ask Jonah. Don't ask Jonah.", (10, 23)),
    "rooij": _res("Iris van Rooij", "2D", "555-0126", "iris.cor@post.example", 60, "I'll ask Cor. Cor doesn't know either."),
    "wilk": _res("Tomasz Wilk", "3D", "555-0149", "t.wilk@post.example", 120, "I don't know this. I work, I sleep."),
    "lindgren": _res("Bea Lindgren", "4A", "555-0139", "bea.piano@post.example", 50, "I was playing, I'm afraid. I hear nothing when I play."),
    "menon": _res("Ravi Menon", "4B", "555-0166", "menon.family@post.example", 45, "Sorry, one second, NO, put that down. Sorry. What was it?"),
    "bos": _res("Astrid Bos", "4D", "555-0170", "a.bos@post.example", 15, "I am on a CALL."),
    "kuipers": _res("Greta Kuipers", "Quay Row 2", "555-0182", "none", 600, "You'll have to ask my sister."),
    "dennis": _res("Dennis Brandt", "Quay Row 4", "555-0184", "d.brandt@post.example", 60, "I wouldn't know. My wife did all that."),
    "lotte": _res("Lotte Vermeer", "Quay Row 5", "555-0186", "lotte.v@post.example", 40, "I don't really know the neighbours."),
    "meals": dict(name="Quayside Meals", role="meal delivery", phone="555-0240", mail="planning@quaysidemeals.example", hours=[(8, 16)], lag=60,
                  deflect="We only do the trays. The driver rang, that's all I have here."),
}
ACKS = {"holt": ("Right you are, driver.", "Good to know."), "femi": ("Cool, cool.", "You're a legend."), "rooij": ("Cor says thank you too.", "That's very kind."), "wilk": ("Okay.", "Is good."),
        "lindgren": ("How lovely.", "Splendid."), "menon": ("Brilliant, thank you. Sorry about the noise.", "Okay, great."), "bos": ("I will HOLD you to that.", "Noted. With the time."),
        "kuipers": ("All right, dear.",), "dennis": ("Right. Thank you for ringing.", "That's all right."), "lotte": ("Okay. Thank you.", "Thanks, really."), "meals": ("I'll tell the driver.",)}
PLACES = [f"Quay Row {n}" for n in range(1, 6)]


# harmless, but still a tap that drips: once somebody has seen to it, it no longer does. (what they say then, what a contractor reports)
TIDY = {
    "4q": ("I'm sitting in it. She's paid up.", "Quay Row 4, it's their own chair, love. We had a go in it, both of us."),
    "4d": ("It has stopped. It took two minutes. I have been listening to it for a MONTH.", "4D, new washer. Two minutes, love. My daughter did it, I held the torch."),
    "2d": ("It opens with one finger! Cor keeps opening it. There's a draught now.", "2D, planed the door and packed the hinge. It opens with one finger. He bowed."),
    "4a": ("It's quite steady now. I had got used to it, I play faster without.", "4A, new starter in the stairs light. She played us something."),
    "3d": ("Fan is good. Too loud. Is good.", "3D, new fan. Smells of onions, that's just him."),
    "2b": ("Six whole minutes now! We've retired the rota. Jonah's framing it.", "2B, new thermostat. They had a rota, bless them."),
}
# asked about exactly this, nobody says "it's just being weird"
POINTED = {"1b": ("burn", "scorch", "stain", "ticking", "is it warm", "is it hot", "smoke"), "4d": ("socket", "electric", "down the wall", "behind the", "underneath", "wet under"), "2d": ("can you get out", "get out of", "breath", "cough", "opens at all", "open at all", "from the inside", "in a hurry", "open easily", "go easily", "shut it again", "each of you open", "you open it", "all the way"),
           "4b": ("can the children", "can they open", "can he open", "can she open", "open it", "catch", "how high", "climb"), "4a": ("gone out", "pitch dark", "completely dark", "see the steps", "who uses the stairs", "children on the stairs", "go out altogether", "out completely", "dark enough", "too dark", "miss a step", "trip", "could fall", "somebody fall", "someone fall"),
           "3d": ("gas", "headache", "dizzy", "sick", "windows shut", "ventilat"), "2b": ("tingl", "shock", "electric", "buzz", "prickl", "bite"), "5q": ("who has a key", "somebody have a key", "someone have a key", "somebody else have", "someone else have", "are you safe", "feel safe", "afraid", "your ex", "has a key", "got a key", "have a key", "still have the key", "rather they didn"),
           "4q": ("are you alone", "on your own", "who was it for", "your wife", "whose chair")}
# asked for a list of the usual things, they say that it is none of those: still vague, but it says where not to look
NOT_THAT = {"2b": (("too hot", "too cold", "hot or cold", "pressure", "drain", "leak"), "Nah, none of that! It's weird-weird, you know?")}
CAUSE = {"1b": "loose wire in the box, it got hot and took the breaker with it. just that flat, i had a look next door", "4d": "tap was leaking down the back onto a socket, and the earth was off as well. just that flat, ive tested either side",
         "2d": "frame had dropped, the door was sitting on the floor", "4b": "catch had rusted through", "4a": "fitting was burnt out, a bulb wouldnt have done it", "3d": "fan motor was dead and he had the gas on for warmth. nowhere for it to go",
         "2b": "the element had split so the water was live. just theirs", "5q": "nothing wrong with the lock. its who had the key"}


def state(w, k):
    return w.s.get("small." + k)


def _is(k, *states):
    return lambda w: state(w, k) in states and w.s.get("small.sent." + k)


# what they say when it is too late, each in their own way
HELD = {
    "holt": ("We're doing as you said, me and the candles. Is somebody coming, though?", "Still off at the main. I've read the paper twice, by candle. When is he coming, dear?", "It's quiet without it. It's also dark. I'm not complaining, I'm only saying it's dark."),
    "bos": ("The water is OFF, the plug is OUT, and I am WAITING.", "I have now washed a WOK in a BATH. When.", "Nobody has come. I say that for the RECORD."),
    "rooij": ("We can get a hand through. Cor waves at people. Is somebody coming, though?", "The boy from 2B passes us the bread through the gap. It's rather nice. But we'd like to go out.", "Cor's waiting in the hall with his coat on. In case."),
    "menon": ("We're all in the living room, as you said. Is somebody coming, though?", "I slept against that bedroom door last night. When do you think, roughly?", "They've asked when the holiday's over. I'd like to know as well, to be honest."),
    "lindgren": ("I have the bicycle lamp ready. Is somebody coming, though?", "I've begun counting the steps myself. When might it be mended?"),
    "wilk": ("Gas is off, window open. Is cold. Somebody comes?", "Still no gas. I eat bread. Is okay. When, you think?"),
    "femi": ("Nobody's touched it! We smell amazing. Is somebody coming, though?", "Day whatever of no shower. Jonah's washing at the pool. When's it getting looked at?"),
    "lotte": ("I'm at my sister's, like you said. Is somebody coming about the lock, though?", "I've only got the one bag with me. Do you know when it'll be done?", "I keep thinking he's in there now. With my things. Can somebody just change it, please?"),
    "dennis": ("I've put the kettle on. Is somebody coming, though?", "I've had two cups. I'll leave it on."),
}
COMING = {"holt": "Good. I'll listen for the bell, it runs on a battery.", "bos": "I shall BELIEVE it when I HEAR it.", "rooij": "Cor's combing his hair.", "menon": "Oh, thank you. We'll be here. Obviously we'll be here.", "lindgren": "Marvellous. I'll leave the lamp at the bottom.",
          "wilk": "Okay. I'm home.", "femi": "Legend.", "lotte": "Okay. Okay, good. Will you ring me when it's in?", "dennis": "I'll get the good cups."}
LATE = {"holt": "I'm all right. It's only smoke. I'll never like a clock again.", "bos": "NOW you ring.", "rooij": "Cor's asking who'll water the plants. He isn't asking about the door.", "menon": "I keep going to check the window. It's nailed shut now and I keep going to check.",
        "lindgren": "She has a purple cast. She says it's for forte. I should have carried a lamp, I knew it was dark.", "wilk": "They say two days more in hospital. I wrote no hurry. I thought, no hurry.", "femi": "Jonah's okay. He's not funny at the moment, which is how you can tell.",
        "lotte": "I'm staying at my sister's. I don't think I'm coming back to that house.", "kuipers": "I didn't like to shout, dear.", "dennis": "It was a good chair."}
# the register knows everybody, and mostly nothing of use
REGISTER = {"holt": "D. Holt, tenant since 1996. Repairs this year: none reported.", "femi": "O. Adeyemi and three others, student let since September. Deposit: paid in coins.", "rooij": "I. and C. van Rooij, tenants since 1979. Repairs this year: none reported.",
            "wilk": "T. Wilk, tenant since June. Repairs this year: none reported.", "lindgren": "B. Lindgren, tenant since 2008. Permission to teach piano until 20:00.", "menon": "R. and S. Menon, tenants since 2022. Two children.", "bos": "A. Bos, tenant since 2020. Repairs this year: seven reported, seven done.",
            "kuipers": "G. Kuipers, tenant since 1988. Lives alone. Next of kin: a sister.", "dennis": "J. and D. Brandt, tenants since 2001.", "lotte": "L. Vermeer, tenant since 2023. Former joint tenant removed from the lease in August."}

# the same letters on a bad day
ANGRY = {
    "1b": [P("what", "My fuse box is TICKING. If this is one of your new METERS I want it OUT.", vital=True), P("where", "Holt, 1B.")],
    "4d": [P("what", "My kitchen tap DRIPS and I am on video calls ALL DAY. This is my LIVELIHOOD.", vital=True), P("demand", "I want someone here within the HOUR.", vital=True)],
    "2d": [P("what", "Cor says I must write it in capitals. OUR FRONT DOOR STICKS AND WE WANT IT SEEN TO.", vital=True), P("who", "Iris van Rooij, 2D, and Cor.")],
    "2q": [P("what", "Meals service. THIRD time nobody answers at Quay Row 2, Mrs. Kuipers! We leave the tray on the step and we BILL you for it!", vital=True)],
    "4b": [P("what", "The window in the twins' room does NOT shut. I have asked NICELY. How hard can a WINDOW be.", vital=True), P("where", "Ravi Menon, 4B.")],
    "4a": [P("what", "The light on the top stairs is FLICKERING and it is driving me up the WALL. One cannot teach piano in a DISCO. Bea Lindgren, 4A.", vital=True)],
    "3d": [P("what", "Kitchen fan BROKEN. I pay rent for fan also.", vital=True), P("where", "T. Wilk, 3D.")],
    "2b": [P("what", "OK so the shower in 2B is being REALLY weird and there's FOUR of us and we are NOT happy!! Femi", vital=True)],
    "5q": [P("what", "I want a DIFFERENT LOCK and I want to know who PAYS for it. This week!! Lotte Vermeer, Quay Row 5.", vital=True)],
    "4q": [P("what", "That lift-up chair of my wife's. Is it YOURS or is it MINE? Can NOBODY give a straight answer? Dennis Brandt, Quay Row 4.", vital=True)],
}

CLUES, SITUATIONS, INSIGHT = [], {}, {}
for _k, _e in SMALL.items():
    _lead = (f"from:{_e.get('sender', _e['pid'])}",)
    for _v in ("bad", "fine"):
        if _e[_v]:
            CLUES.append(Clue(f"small.{_k}.{_v}", "small." + _k, "person:" + _e["pid"], (), _e[_v], _e["vague"] or None, _lead, when=_is(_k, _v)))
        CLUES.append(Clue(f"small.{_k}.see.{_v}", "small." + _k, "place:" + _e["flat"], (), _e["see_" + _v], None, _lead, when=_is(_k, _v)))
    CLUES.append(Clue(f"rec.small.{_k}", "small." + _k, "record:" + _e["flat"], (_e["flat"].lower(), *PEOPLE[_e["pid"]]["name"].lower().split()), REGISTER[_e["pid"]]))
    INSIGHT["small." + _k] = [(f"small.{_k}.{x}{v}",) for v in ("bad", "fine") for x in ("", "see.") if x or _e[v]]
    SITUATIONS["small." + _k] = dict(
        title=_e["title"], state=lambda w, k=_k: {"bad": "serious", "fine": "harmless", "held": "held by good advice", "tidied": "harmless, and seen to", "mended": "dealt with", "late": "went wrong"}[state(w, k)],
        truth=lambda w, e=_e, k=_k: "Harmless: " + e["see_fine"] if w.s["small.was." + k] == "fine" else f"Serious, until {e['due']}: " + e["see_bad"])


def start(w, root):
    repairs, others = [k for k, e in SMALL.items() if "kind" not in e], [k for k, e in SMALL.items() if "kind" in e]
    bad = set(stream(w.seed, "small", "repairs").sample(repairs, 5) + stream(w.seed, "small", "others").sample(others, 1))
    tone = stream(w.seed, "small", "tone")
    angry = set(tone.sample(sorted(bad), 3) + tone.sample(sorted(set(SMALL) - bad), 2))
    for k, e in SMALL.items():
        v = "bad" if k in bad else "fine"
        w.set("small.tone." + k, "angry" if k in angry else "calm", root)
        w.set("small." + k, v, root)
        w.set("small.was." + k, v, root)
        if k == "2q" and v == "bad":
            w.set("away:kuipers", True, root)
        w.at(T(e["sent"]), _send, w, k, e, root)
        if v == "bad":
            w.at(T(e["due"]), _due, w, k, e)


EARLY = {"2d": "2D", "2q": "Quay Row 2"}            # these two have been going on since Sunday, letter or no letter


def early(w, where, c):
    """Somebody is at the door before the letter is. Returns what is to be seen there, or None if that is nothing new."""
    k = next((k for k, flat in EARLY.items() if flat == where), None)
    if not k or w.s.get("small.sent." + k):
        return None
    text = SMALL[k]["see_" + state(w, k)].replace("Three trays", "Two trays")
    w.set("small.sent." + k, True, w.fact("small." + k, f"Somebody goes to {where} before anybody has written about it. " + text, [c, w.why["small." + k]]))
    w._learn([f"small.{k}.see.{state(w, k)}"])
    return text


def _send(w, k, e, root):
    if w.s.get("small.sent." + k):                       # found before it was written
        if state(w, k) not in ("mended", "tidied"):
            w.say("small." + k, e.get("sender", e["pid"]), "email", ANGRY[k] if w.s["small.tone." + k] == "angry" else e["letter"], w.why["small.sent." + k], "small." + k)
        return
    f = w.fact("small." + k, ("It is serious. " + e["see_bad"]) if state(w, k) == "bad" else ("There is nothing much wrong. " + e["see_fine"]), root)
    w.set("small.sent." + k, True, f)
    w.say("small." + k, e.get("sender", e["pid"]), "email", ANGRY[k] if w.s["small.tone." + k] == "angry" else e["letter"], f, "small." + k)


def _due(w, k, e):
    from . import tallow_evening
    if state(w, k) in ("mended", "tidied"):
        return
    why = [w.why["small.sent." + k], w.why["small." + k]]
    if state(w, k) == "held":
        points, text = e["stop_harm"]
        if points:
            w.harm("small." + k, e["pid"], points, text, why)
    elif state(w, k) == "bad" and not tallow_evening.caught(w, k, why):
        f = w.harm("small." + k, e["pid"], e["points"], e["harm"], why)
        w.set("small." + k, "late", f)
        t = w.now + 50 if 480 <= w.now % DAY < 960 else (w.now // DAY + (w.now % DAY >= 480)) * DAY + 515
        w.at(t, lambda: w.say(f"small.{k}.after", e.get("after_from", e["pid"]), "email", [P("what", e["after"], vital=True)], f, "small." + k))


def _mend(w, k, text, c):
    f = w.fact("small." + k, text, [c, w.why["small.sent." + k]], "relief")
    w.set("small." + k, "mended", f)
    return f


def job(w, who, where, c):
    """A repairer arrives. Returns (line to report, fact, hours it took), or None if nobody here wrote in."""
    k = BY_FLAT.get(where)
    if not k or not w.s.get("small.sent." + k) or state(w, k) in ("mended", "tidied"):
        return None
    e = SMALL[k]
    if state(w, k) == "fine":
        f = w.fact("small." + k, f"{who} goes to {where}. It was harmless all along.", [c, w.why["small.sent." + k]])
        if k in TIDY:
            w.set("small." + k, "tidied", f)
        return e["nothing"] if who == "Teun" or k not in TIDY else TIDY[k][1], f, 1
    if state(w, k) == "late" and w.s.get("small.safe." + k):
        return (f"back at {where}. still safe, nothing to add" if who == "Teun" else f"{where} was made safe already, love."), w.fact("small." + k, f"{who} looks at {where} once more.", [c, w.why["small." + k]]), 1
    if state(w, k) == "late":
        w.s["small.safe." + k] = True
        return f"been to {where}. bit late isnt it. made it safe" if who == "Teun" else f"{where} made safe. We'd rather have come sooner, love.", w.fact("small." + k, f"{who} makes {where} safe, after the fact.", [c, w.why["small." + k]]), 3
    return e["done"], _mend(w, k, f"{who} gets to {where} in time.", c), 1 if "kind" in e else 3


def seen(w, where, c):
    """The desk goes itself. For the two who need a person rather than a tool, that is the answer."""
    k, told = BY_FLAT.get(where), early(w, where, c)
    if k and "kind" in SMALL[k] and w.s.get("small.sent." + k) and state(w, k) in ("bad", "held"):
        _mend(w, k, f"The desk goes to {where} in person, and that is what was needed.", c)
    return told


# who is there afterwards, and who is not: a visit always says so
AFTER = {
    "holt": "The wall is black round the fuse box, and there is no fuse box. Dagmar Holt sits by the open window in her coat. The clock is in the bin.",
    "bos": "There is not much kitchen left. Astrid Bos shows you her hand, and then the socket, and says nothing, which is worse.",
    "rooij": "Half a door, and a sheet of plywood. Iris van Rooij is in there alone, watering the plants from a list.",
    "kuipers": "Nobody is in. The trays are gone, and somebody has scrubbed the step.",
    "menon": "The window has been nailed shut. Ravi Menon stands in front of it anyway, with a twin on each arm.",
    "lindgren": "Bea Lindgren has hung her bicycle lamp at the top of the stairs. The lid of the piano is down.",
    "wilk": "Nobody answers. There is tape across the door, and still a smell of onions.",
    "femi": "Three of the four are in. A chair stands against the bathroom door. Femi doesn't make a joke.",
    "lotte": "Nobody is in. The kitchen window is open, and there is a chair lying on the grass below it.",
    "dennis": "Nobody is in. On the pavement are four marks, where the feet of a chair were.",
}


def look(w, k):
    """What a second look finds, once the letter has been written."""
    pid, st = SMALL[k]["pid"], state(w, k) if w.s.get("small.sent." + k) else None
    name = PEOPLE[pid]["name"]
    if st == "late":
        return AFTER[pid]
    if k == "2q" and st == "mended":
        return "Nobody is in. The trays are gone. A neighbour is watering the pots, and says that Greta Kuipers rang from the hospital to ask about them."
    if k == "4q" and st == "mended":
        return "Dennis Brandt opens before you have rung. There are two cups out."
    if k == "5q" and st == "held":
        return "Nobody is in. Lotte Vermeer is at her sister's, as you said. The old lock is still on the door."
    return {"mended": f"Whatever was wrong here has been put right. {name} shows you, twice.", "tidied": f"It wasn't much, and now it isn't anything. {name} shows you, twice.",
            "held": f"{name} is doing exactly as you said. The thing itself is still broken."}.get(st, "You ring. Nobody comes to the door.")


# ordinary ways to say the same thing
for _k, _more in {
    "1b": ("cut the electric", "cut the power", "cut off", "electricity off", "kill the power", "big switch", "trip the"),
    "4d": ("kill the power", "cut the power", "power off", "electricity off", "keep away from the sink", "don't touch", "do not touch", "close the valve", "at the valve"),
    "2d": ("fire service", "firemen", "firefighters", "shoulder", "someone outside", "somebody outside", "outside push"),
    "4b": ("don't leave", "do not leave", "never leave", "watch them", "keep an eye", "away from that window", "away from the window"),
    "4a": ("fetch them", "with a light", "call them off", "call off", "somewhere else", "elsewhere", "hold the lesson", "no lessons"),
    "3d": ("not cook", "not heat", "air the flat", "air it", "air the", "get out", "out of the flat", "go out", "leave the flat", "on the landing", "close the gas"),
    "2b": ("no showers", "keep out", "stay away", "stay out", "flick the", "not shower", "not use"),
    "5q": ("sleep somewhere", "go somewhere", "another address", "different place", "he doesn't know", "spend the night"),
}.items():
    SMALL[_k]["stop"] = SMALL[_k]["stop"] + _more

# Warned about the thing, but not told what to do: they do not say "Okay", they say this. The same whether it is serious or not.
WHAT_THEN = {"holt": "With the box, dear? What is it you want me to do with it?", "bos": "And WHAT exactly do you want ME to do about it?", "rooij": "Cor would like to know whether we are supposed to do something.",
             "menon": "Sorry, what do you want us to do? Now, I mean?", "lindgren": "Of course, of course. And what would you like me to do?", "wilk": "Okay. And I do what?", "femi": "Wait, so what are we supposed to DO?", "lotte": "Okay. But what should I do?"}


def talk(w, pid, stance, text, c):
    k = BY_PID.get(pid)
    if not k or not w.s.get("small.sent." + k):
        return None
    e, st = SMALL[k], state(w, k)
    line = lambda x, **kw: [P("answer", x, vital=True, **kw)]
    if stance == "ask" or "?" in text:
        told = f"small.told.{k}.{st}"
        if w.s.get(told) and not has(text, *ABOUT[k], "what is it", "danger", "exactly", "still", "is it", "fixed", "mended", "repaired", "been there", "problem") and st in ("mended", "tidied", "late", "fine"):
            return None                              # said that already, and this is about something else
        w.s[told] = True
    if st == "tidied":
        return line(TIDY[k][0]) if stance == "ask" or "?" in text else None
    if st == "mended" and k == "5q" and w.now // DAY == w.facts[int(w.why["small.5q"][1:]) - 1].t // DAY:
        return line("It's in. I've locked it four times, just to hear it.") if stance == "ask" or "?" in text else None
    if st == "mended":
        return line(e["thanks"]) if stance == "ask" or "?" in text else None
    if st == "late" and k == "4b" and w.s.get("small.safe.4b") and any(m.key == "small.4b.after" and m.t < w.now for m in w.messages) and has(text, "catch", "restrictor", "nail", "lock", "real", "shut"):
        return line("A real catch, yes. With a key. The key's on top of the fridge, and he can't reach the fridge. I've checked. So has he.")
    if st == "late":
        return line(LATE[pid])
    if st == "held":
        if stance != "ask" and has(text, "coming", "on his way", "on their way", "will come", "comes", "booked", "today at", "tomorrow at") and not has(text, "can't", "cannot", "not coming", "not yet", "no time", "still", "sorry") and not w.s.get("small.coming." + k):
            w.s["small.coming." + k] = True
            return line(COMING[pid])
        n = w.s.get("small.waits." + k, 0)
        w.s["small.waits." + k] = n + 1
        return line(HELD[pid][min(n, len(HELD[pid]) - 1)])
    if st == "fine" and k == "4q" and f"small.{k}.fine" in w.learned and has(text, "yours", "your own", "keep it", "keep the chair", "won the bet", "belongs to you", "not ours", "isn't ours"):
        w.set("small.4q", "tidied", w.fact("small.4q", "Dennis Brandt hears whose chair it is.", [c, w.why["small.sent.4q"]], "relief"))
        return line("Ours? HA. That's ten euros she owes me. I'm going to go and sit in it at her.")
    if st == "fine" and k == "2q" and w.now < 4 * DAY and f"small.{k}.fine" in w.learned and has(text, "heating", "pipe", "freez", "frost", "water", "minus"):
        return line("The heating? On twelve. And I turned the water off under the sink, I'm seventy-nine, not seven. Is it cold there, then?")
    if st == "fine" and k == "2q" and w.now >= 4 * DAY and (stance == "ask" or "?" in text):
        return line("I'm home, dear, just now. There were three trays on my step. It was fish.")
    if st == "bad" and e["stop"] and has(text, *e["stop"]) and (stance != "ask" or f"small.{k}.bad" in w.learned or f"small.{k}.see.bad" in w.learned):
        f = w.fact("small." + k, f"{w.week.PEOPLE[pid]['name']} takes the desk's advice, for now: \"{e['stop_says']}\"", [c, w.why["small.sent." + k]], "relief")
        w.set("small." + k, "held", f)
        return line(e["stop_says"])
    if stance == "warn" and "?" not in text and st in ("bad", "fine") and pid in WHAT_THEN and has(text, *(x for x in ABOUT[k] if x != "ex")) and not (st == "fine" and has(text, *e["stop"])):
        return line(WHAT_THEN[pid])
    if stance == "ask" or "?" in text:
        plain = not e["vague"] or has(text, *POINTED.get(k, ()))
        vague = NOT_THAT[k][1] if k in NOT_THAT and has(text, *NOT_THAT[k][0]) else e["vague"]
        return [P("answer", e[st], None if plain else vague, clue=f"small.{k}.{st}", vital=plain)]
