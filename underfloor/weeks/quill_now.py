"""What is on people's minds at Quill & Stille, hour by hour.

Asked something they have already answered, or something they have no answer to, people do not recite.
They say what has just happened to them. Each line is said once, the latest one that holds comes first,
and none of them gives a secret away: they are true, and they are about now.
"""
from ..engine import T


def N(who, start, end, text, when=None):
    return who, lambda w: T(start) <= w.now < T(end) and (not when or when(w)), text


def is_(**kw):
    return lambda w: all(w.truths[k] == v for k, v in kw.items())


def s_(name, *values):
    return lambda w: w.s.get(name) in values if values else bool(w.s.get(name))


def no_(name):
    return lambda w: not w.s.get(name)


def both(*fs):
    return lambda w: all(f(w) for f in fs)


def hurt(who):
    return lambda w: any(h["who"] == who for h in w.harms)


def fine(who):
    return lambda w: not hurt(who)(w)


NOW = [
    # Adler
    N("margriet", "Mon 08:30", "Tue 09:00", "Forgive me, I was looking for the other slipper. I don't know why. He won't need it."),
    N("margriet", "Tue 09:00", "Tue 13:00", "People keep bringing soup. I have eleven kinds of soup. I should like a piece of toast."),
    N("margriet", "Tue 15:00", "Wed 09:30", "Clara has ironed everything. She ironed a tea towel. Leave her, I said to myself."),
    N("margriet", "Wed 11:20", "Thu 10:00", "The bells were right. He'd have looked at his watch, and nodded at it."),
    N("margriet", "Thu 09:00", "Fri 17:00", "I went to the shop. I bought for two. The girl at the till knew, and said nothing, and that was kind."),
    N("clara", "Mon 08:30", "Tue 10:00", "I'm at thirty-six. Then I remember an uncle. Sorry, what did you say?"),
    N("clara", "Tue 10:00", "Tue 18:00", "I've done the list and I've done the coffee and now I'm ironing. Don't say sit down."),
    N("clara", "Tue 18:00", "Wed 09:00", "I can't sleep, so I'm doing the place cards. There aren't any places. It's a cemetery."),
    N("clara", "Wed 13:00", "Fri 17:00", "I've started on the thank-you cards. Forty-one. You're forty-two.", fine("margriet")),
    N("ruth", "Mon 08:30", "Wed 11:00", "I have been ironing a blouse. It is quite flat now.", s_("ruth", "no")),
    N("ruth", "Mon 08:30", "Wed 09:00", "I am all right, thank you. I have put the clock in the other room.", s_("ruth", "told", "own")),
    # Boon
    N("daan", "Mon 08:30", "Tue 12:00", "Mum's found his navy photo. He's got EARS, in it. None of us knew about the ears."),
    N("daan", "Tue 15:30", "Wed 14:00", "Sorry, we're all in one kitchen. My uncle's telling the one about the parrot. It's not even true."),
    N("daan", "Wed 16:00", "Thu 17:00", "We went home, like he said. Then nobody knew what to do, so we listened to the next one. Gale warnings.", fine("daan")),
    # De Boom
    N("geertje", "Mon 08:30", "Tue 18:00", "I've washed his cup, child. I shouldn't have. Now it's just a cup."),
    N("geertje", "Tue 18:00", "Thu 15:00", "The gulls still come at four. He threw them the crusts. I've told them, but they won't have it."),
    N("geertje", "Thu 15:20", "Fri 10:30", "My sister's here with a suitcase as if she's moving in. She's put salt in the sugar."),
    N("geertje", "Fri 11:30", "Fri 17:00", "I steered. They let me steer. Sixty-one years, and that's the first time.", both(s_("crew", "yes"), s_("geertje", "crew"), no_("boom_lost"))),
    N("sjors", "Mon 08:30", "Tue 18:00", "The deck's clean. We're doing it again."),
    N("sjors", "Wed 08:30", "Thu 09:00", "Nobody'll sit in his seat in the wheelhouse. Piet put his sandwich down on it and got shouted at by all of us."),
    N("sjors", "Thu 10:00", "Fri 09:00", "We practised with a crate of ice. Don't tell anyone. We dropped it once."),
    # Pereira
    N("cafe", "Mon 08:30", "Thu 08:00", "Somebody sat down at his table this morning, a tourist. Four people stood up."),
    N("cafe", "Thu 10:00", "Fri 17:00", "Milan has taken the window seat. He asked first. He asked the chair.", s_("cafe")),
    N("lucia", "Tue 09:15", "Wed 12:00", "I've been cleaning the oven. It's a clean oven. I keep looking at the telephone, and now it's you.", s_("lucia", "no")),
    N("lucia", "Tue 09:15", "Wed 22:00", "I've got a bag on the bed. There's nothing in it but a coat.", s_("lucia", "yes")),
    N("lucia", "Tue 09:15", "Fri 17:00", "I went to work. I told nobody. Then I told the man at the bus stop.", s_("lucia", "not him")),
    # Castellan
    N("pilar", "Mon 08:30", "Mon 18:00", "Wait. NO, Tía, not the GOOD plates. Sorry. There are nine of them here and I've ONE bathroom."),
    N("pilar", "Tue 09:00", "Tue 18:00", "I've got one aunt crying and one aunt correcting how she cries. What was the question?"),
    N("pilar", "Tue 18:00", "Wed 09:30", "I smelled her coat. That was STUPID. I'm all right. Don't tell Mateo that either."),
    N("pilar", "Wed 11:00", "Thu 13:00", "They're all asleep on my floor, like dogs. It's the first quiet I've had. I don't like it."),
    N("pilar", "Thu 15:00", "Fri 17:00", "They've all gone home. There's a plate on the piano. We don't PLAY the piano."),
    N("mateo", "Tue 09:50", "Wed 18:00", "I made a spreadsheet of who sits in which car. It's how I do it. Pilar shouts and I make columns."),
    N("mateo", "Wed 18:00", "Thu 13:00", "I've found my black shoes. One of them is Dad's."),
    N("mateo", "Thu 15:30", "Fri 17:00", "It's done, isn't it. I keep adding it up."),
    N("carriage", "Mon 08:30", "Tue 16:00", "I've a mare with a cough and a bride on Saturday who wants them pink. Pink! What can I do for you?", s_("horses", "pencil")),
    N("carriage", "Tue 16:00", "Thu 13:00", "The greys have been plaited, and one of them has eaten another one's plait. Thursday, two o'clock.", s_("horses", "on")),
    N("carriage", "Tue 09:00", "Fri 17:00", "No bill, my dear, it was only pencil. The greys are in the top field, being nobody's business.", s_("horses", "off")),
    N("carriage", "Thu 16:00", "Fri 17:00", "The priest wants money for a hedge.", s_("horses", "on")),
    N("mutual", "Mon 09:00", "Fri 17:00", "There's a new system. It asks me how I feel after every call. I press four."),
    # Dunne
    N("kieran", "Mon 08:30", "Tue 13:00", "I went for a walk. I walked to the school, which was stupid. The bell went and I stood up straight."),
    N("kieran", "Tue 15:00", "Thu 12:00", "I bought a tie. It's the same as his. I took it back. Now I haven't got a tie."),
    N("kieran", "Thu 12:00", "Fri 09:00", "I'm fine till about four in the morning. Then I'm nine."),
    N("moira", "Mon 08:30", "Wed 18:00", "I'm sorting his ties, two bin bags. Every one has chalk on it."),
    N("moira", "Wed 18:00", "Fri 09:00", "People stop me in the street to say what he did for them. I say thank you. I've got quite good at it."),
    N("moira", "Fri 11:30", "Fri 17:00", "I've eaten six sandwiches standing up. I think it's over. Is it over?"),
    N("class98", "Wed 12:15", "Fri 09:00", "We rehearsed in a car park. A man came out to complain, and he'd had Mr. Dunne for geography."),
    # the house
    N("quill", "Mon 09:00", "Tue 13:00", "I was practising. There is a low note in the Ave Maria I have been after since 1998."),
    N("quill", "Tue 16:00", "Wed 17:00", "I went down to see Nell, and stood on the stairs, and came back up. Do you ever do that?", s_("vos_in")),
    N("quill", "Thu 09:00", "Thu 15:20", "A man bowed to me in the street this morning. They think I know something. I sell oak."),
    N("quill", "Thu 15:20", "Fri 09:00", "She was my father's car, you know. He taught me to drive in her, with somebody in the back.", s_("hearse", "dead")),
    N("quill", "Fri 09:00", "Fri 11:30", "I was behind the curtain. I was adjusting the curtain.", s_("loan")),
    N("quill", "Fri 11:30", "Fri 17:00", "Is it Friday? I always think there will be a moment when it is finished, and then the telephone rings."),
    N("nell", "Mon 08:30", "Tue 10:00", "Six funerals this week. One week in '09 it was nine. Nine's too many. Six you can remember."),
    N("nell", "Tue 10:30", "Thu 02:00", "Leave the light on when you go up. No reason.", s_("nell", "alone", "company")),
    N("nell", "Wed 09:00", "Fri 17:00", "I slept. Imagine that.", s_("nell", "sat with")),
    N("nell", "Thu 08:00", "Fri 17:00", "I dropped a comb. I don't drop combs.", s_("nell_tired")),
    N("bram", "Mon 08:30", "Tue 13:00", "I've washed her twice! She looks great! She sounds terrible!", lambda w: w.s.get("hearse") != "dead"),
    N("bram", "Tue 13:00", "Wed 10:00", "Somebody's drawn a smiley on the hearse! In the dust! I'm leaving it on till ten!", lambda w: w.s.get("hearse") != "dead"),
    N("bram", "Wed 13:00", "Thu 13:00", "Forty-one people and nobody said a word to me! One lady gave me a mint! Good mint!"),
    N("bram", "Thu 09:20", "Thu 14:30", "Took Mr. Pereira this morning! Turned the radio off for him! First time I've really heard the hearse! What a racket!"),
    N("bram", "Thu 15:20", "Fri 09:00", "I'm sitting with her! She's still warm! The engine, I mean!", s_("hearse", "dead")),
    N("bram", "Fri 09:40", "Fri 17:00", "Van Loon's hearse has HEATED SEATS! For who?!", s_("loan")),
    N("ines", "Mon 09:00", "Tue 18:00", "I'm on page three. I've used 'warm' four times. Nobody is warm four times."),
    N("ines", "Wed 16:00", "Thu 20:00", "I read it out loud to the cat, slowly, and the cat stayed. I take that as a sign."),
    N("ines", "Fri 11:00", "Fri 17:00", "I had a whole page left over. I always do. I put them in a drawer."),
    N("hollis", "Mon 08:30", "Wed 16:00", "I'm up to my elbows in white. Everybody wants white. Nobody's favourite colour was white."),
    N("hollis", "Wed 16:00", "Fri 17:00", "The school's sent a wreath in the shape of a pencil. I've seen worse, love. I've MADE worse."),
    N("vanloon", "Thu 15:20", "Fri 09:00", "I've had it washed. Not for him. I wash it on Thursdays.", s_("loan")),
    N("vanloon", "Mon 08:30", "Fri 09:00", "I've two hearses and a son who wants to do websites. Go on, what is it."),
    # and the rest of the town
    N("anselm", "Mon 10:00", "Thu 13:00", "I have just found a mitten in the font. Every year. I never find the child."),
    N("cemetery", "Mon 08:30", "Wed 11:00", "Clay, this side. Holds its shape. You'd like it."),
    N("cemetery", "Wed 12:00", "Fri 17:00", "There's a robin sits on the spade. Same one or another one, I don't ask."),
    N("council", "Mon 09:00", "Fri 17:00", "I'm the only one on this week. The other one has gone to a conference about being short of staff."),
    N("crem", "Mon 09:00", "Fri 17:00", "Somebody has left an umbrella. We have forty. If you ever need an umbrella."),
    N("bakery", "Mon 10:50", "Fri 14:00", "I've moved the cream cakes to the other window. The sun gets at them there. That's on YOU."),
    N("dogman", "Tue 09:40", "Fri 17:00", "He ate a whole egg this morning. I may have written too soon."),
    N("school", "Wed 09:10", "Fri 16:00", "One of them has asked whether you get lonely. I left that one in."),
    N("band", "Wed 13:30", "Fri 17:00", "The big drum has dried out. It has gone up half a tone."),
]

# Told the same thing twice: the short way of saying "I told you".
AGAIN = {
    "quill": "I believe I have answered that. I was rather pleased with it.", "nell": "You asked me that.", "bram": "Same as before!", "ines": "It's as I said. I wrote it down, too.",
    "anselm": "My answer has not changed since you last rang, and nor has the Church's.", "hollis": "I've told you, love.", "carriage": "As before, my dear.", "vanloon": "I don't say things twice.",
    "cemetery": "Same hole, same place.", "council": "That is still what the form says.", "crem": "As confirmed.", "mutual": "That is all I can see on my screen.",
    "margriet": "I've told you that, dear. I'd rather not tell it again.", "clara": "You've ASKED me that.", "ruth": "I have said what there is to say.", "daan": "I told you, that's all I know.",
    "geertje": "I told you that, child. Or did I tell my sister?", "sjors": "Same as I said.", "pilar": "I TOLD you. Write it DOWN.", "mateo": "What I said. I can put it in an email.",
    "kieran": "I've said it once. I don't think I can say it again.", "moira": "I have told you more than I told the doctor.", "cafe": "That's all we know. He didn't say much.", "lucia": "I told you. There isn't any more of it.",
}

# What somebody does or agrees to can come up twice. The second time it is said differently, and means the same.
TWICE = {
    "I am at the other end of a telephone, where I do the least harm. Tell me in one sentence what you want me to say yes to, and I shall very likely say it.": "I have my coat on. I have had it on since your last message. You decide it, whatever it is. I would only stand there with my hat.",
    "I can wait. I should only like it not to be too long.": "I am still here. I have put my coat out for it, whenever it is.",
    "Left drawer, BOON, anchor on his arm. Right drawer, DE BOOM, none.": "Left, BOON. Right, DE BOOM. Come down and look, if you like. It's quiet here.",
    "It was the other way round from Saturday till I looked.": "I've had thirty-one years and one Saturday. I know which one I'll remember.",
    "The doctor signed. It's in the tray, where it always is. He's allowed to be here.": "It's still in the tray. Second one from the top.",
    "It's in pencil. It stays in pencil till Tuesday, four o'clock. 2,400, if it turns into ink.": "Pencil. Till Tuesday, four o'clock. I've sharpened it.",
    "It leaves at eleven at night. It gets in at five past eight, on the Thursday. I have looked at it three times.": "Five past eight. I've got a ticket. It's in the fruit bowl. A ticket isn't the same as going.",
    "Safe? ...What did you think I said? SPEAK. I'm down to SPEAK on Friday. I'm not going to do THAT. I'm all right. I'm in my kitchen.": "I'm all right. Really. You're the only ones who've asked.",
    "There's a night train. I have looked at it three times.": "I've got a ticket. It's in the fruit bowl. A ticket isn't the same as going.",
    "I've got a ticket. It's in the fruit bowl. A ticket isn't the same as going.": "I've packed the small bag. I'll see how far I get.",
    "Thank you. I shall stand at the back. I have had some practice.": "On the left, by the yew. I have never been given a place before. I shall be early.",
    "Oh. ...Oh, no. We've been putting his coffee down. Thursday, nine. We'll close for an hour. We never close.": "Thursday at nine. There's a card on the door already: 'Closed for one hour. For Aldo.'",
    "Oh. ...Oh, no. We've been putting his coffee down. When is it? Some of us would come.": "But when is it? We'd like to come. We'd close, for that.",
    "There's nothing to read. That's sort of the point. He never raised his voice at school, you know.": "No. Nothing written down. I'd only like it not to be a lie, that's all I've got.",
    "The tenor has a cold. We still mean well.": "We've practised in a car park. Somebody gave us two euros.",
    "Still yes! Still no! Drives: yes! Mended: no! I start her every morning, she's fine once she's angry!": "She started! First go! Well, third! That's a YES!",
    "It's sewn up the back. It's thread. I can cut thread. The red one has to be here by tonight, and nobody tells the aunts.": "The red. The blue one's folded up by her feet. So everybody's right.",
    "By the yew. Then I've not seen her. I'll find something to do with the wheelbarrow till she's done.": "You said. She can stand there till Christmas, for me.",
    "Forty of them? Then we put them at the back and let them surprise us.": "The class of 98. They've written to you, haven't they? At the back, all forty, one song, before the sister.",
    "Out, my dear. I've rubbed it out, you can see where it was.": "No horses, no coach, no bill. Shall I sing it?",
    "You again, not him. It isn't the money, I've told you. It's one word, and it's about singing. Ask him.": "The word is 'sorry'. There, now I've had to say it myself. It doesn't count when I say it.",
    "WALKING. Everybody's got flat shoes except me.": "Two o'clock, from the house, on FOOT. I've got plasters in my bag. I've got plasters for EVERYBODY.",
    "YES, she drives! NO, nobody's looked at her! Garage said NEXT Tuesday, not this one! She just screams in third!": "Still yes! Still no! Drives: yes! Mended: no! I start her every morning, she's fine once she's angry!",
    "On the CART? ...He'd laugh himself sick. Yes. Let them wash it first.": "The cart, yes, child. I've told my sister. She had to sit down.",
    "Nell? I've known her since she was nine, and I have never once known how to ask.": "I went as far as the cellar door. I could hear the radio. I'll try again with a coffee in each hand, then I can't knock.",
    "Friday I've a car standing idle, nine till half past eleven. 350, driver included. Say yes and it's in the book.": "350, Friday, nine. It's a yes or a no, I don't do perhaps.",
    "He takes sugar. I put some in with him, don't put that on a form.": "Not today. I'll say when. I know somebody has to say when.",
    "In St. Anne's? With no heating? We'll keep our coats on and play faster. Two o'clock.": "Two o'clock, St. Anne's, coats on. The trombone has found gloves he can play in.",
    "Thank you! We'll take our shoes off. It makes no difference, but we'll take them off.": "Wednesday it is. Somebody has oiled the valves with olive oil, so it will smell of salad.",
    "A daughter? Then I need one paper with his name on it and hers. Aldo, not anything else. You'd be surprised how many Pereiras there are.": "One paper, two names. That's all the form wants, and I can't want less than the form.",
    "Thirty days, then the cupboard. ...The cupboard is full. If somebody from a café stood here on day thirty-one, I'd be looking the other way.": "Day thirty-one. I've put a paper clip on it. I don't do that for everybody.",
    "We've got one tenor and thirty-nine people who mean well. Thank you!": "The tenor has a cold. We still mean well.",
    "We were there. We've left the board as it was.": "The board's still there. Somebody dusted it, one piece at a time.",
    "I'll walk, child. In front, not behind. He never could follow, and I know the way.": "On foot, child. I've got my good shoes out, and my sister has got hers.",
    "Wednesday? We can stand by. We stand by for a living. If she won't start, ring, and we're there in twenty minutes with the cart.": "Standing by. Piet has his good cap on already.",
    "Wednesday both of mine are out, with somebody in them. Friday, nine. I don't swap days.": "Not Wednesday. I'd need a third hearse and a second me.",
    "With an i, love. I've put a dot on it the size of a pea.": "M, A, M, I. I could do it in my sleep, and I think I have.",
    "Rang the garage! They can see her NEXT Tuesday! Not tomorrow, the one after! She'll last till then! She always lasts!": "Still next Tuesday! I rang again! He knows my voice now, he just says Tuesday!",
    "Washed twice. It still smells of cod, but it's clean cod. We'll be at yours at ten.": "Ten o'clock at yours, all eight, sober. I've told them sober.",
    "Is Tobias asking, or are you? Twelve years, and now it's 'can we borrow the car'. He knows what I'm waiting to hear.": "You again, not him. It isn't the money, I've told you. It's one word, and it's about singing. Ask him.",
    "Friday, nine o'clock, at your gate. I said so.": "Nine. When I say nine it's ten to.",
    "It's out already, my dear. They're eating.": "Out, my dear. I've rubbed it out, you can see where it was.",
    "The shipping forecast. Slowly, and a silence after the last one. Yes. I'll be there at three.": "Three o'clock, yes. I've been practising 'Dogger'.",
    "She rang me about a comma. She's kept the pauses. I'll sit in the front, I think.": "Front row. I've told my aunt I need the end seat. In case.",
    "I have them. Four pages. I've marked the pauses.": "They're in my bag. I check the bag every hour.",
    "We're walking. I've told everybody it was my idea. It WAS my idea.": "WALKING. Everybody's got flat shoes except me.",
    "Mami, with an i. Good thing somebody reads these.": "With an i, love. I've put a dot on it the size of a pea.",
    "I've looked. The anchor is where the label says. Would you like me to count them as well?": "Looked again. Anchor, left arm, BOON on the label and BOON on the form. No anchor, DE BOOM, DE BOOM. That's as plain as I have it.",
    "I stood there till the end. I didn't think I would.": "I'm at home. I've put the kettle on. It's strange how that still works.",
    "They'll be ready. They are always ready. It's everybody else who isn't.": "Ready.",
    "Forty-one came. I counted. Mum still has her coat on. She says she's not cold.": "She's taken the coat off. She's hung it on his hook.",
    "Ask me next week. Mum isn't talking, and I have forty-one coats to give back.": "Not now. Please. Next week.",
    "It's done, then. I keep laying two plates.": "One plate, today. I put the other one back in the cupboard and it made such a noise.",
}
