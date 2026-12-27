"""After closing, in the funeral week. In office hours the bereaved say what one says to an undertaker. In the evening they are
still wearing the same clothes, and there is nobody else in the room. What it costs is a morning, and here every morning has a grave in it."""
from ..engine import T


def go(w, where, c):
    """What somebody from the desk sees from six o'clock on. (None, True) leaves it to an ordinary look round."""
    is_, day = lambda **kw: all(w.truths[k] == v for k, v in kw.items()), w.now // 1440
    before = lambda at: w.now < T(at)

    def learned(*ids):
        w._learn(ids)

    if where in ("cold room", "chapel") and w.s.get("vos_in") and T("Wed 12:00") <= w.now < T("Thu 02:00") and w.s["nell"] != "sat with":
        w.set("nell", "sat with", w.fact("nell", "Somebody stays with Nell for the night while she works on Hendrik Vos. The radio is on. She tells one story, about sugar.", c, "relief"))
        learned("nell.vos")
        return "The light in the cold room is still on. Nell doesn't ask why you came. She turns a crate over with her foot, for you. Around midnight she says that they were married, eleven years, and that he took four sugars and told everybody two. She is finished at half past one. She washes both cups.", True
    if where == "cold room" and before("Wed 12:00"):
        if w.s["boon"] == "swapped":
            learned("boon.drawers")
        elif not w.s.get("boon_checked"):
            learned("boon.drawers.ok")
        side = "DE BOOM" if w.s["boon"] == "swapped" else "BOON"
        return f"Nell has gone home. You have the place to yourself, and two old men in dark blue jerseys, in two drawers side by side. You sit with them for a bit. The one marked {side} has a blue anchor on his left arm.", True
    if where == "chapel":
        return "Twelve chairs and a lamp. " + ("At seven a woman with glasses lets herself in, because somebody told her that she could. You go and stand in the corridor. It takes her an hour and ten minutes. She has put the chair back." if w.s["ruth"] == "own" and day == 1 else "You sit down on one of them, to see what it is like. It is like that."), True
    if where == "flower room":
        return "Buckets, and the smell of cut stalks. The scissors on the string are gone. There is a light on in the garage.", True
    if where == "garage":
        if w.s["hearse"] == "dead":
            return "Bram is lying under the hearse with a torch in his mouth, talking to it. He has washed the fish van, twice, so that it would look less like a fish van.", True
        return "Bram is giving the hearse a last polish. He turns the key, so that you can hear it. 'She always sounds like that!' he says. Then he listens too, for longer than you do. 'She always sounds a BIT like that!'", True
    if where == "Adler house":
        if before("Wed 09:00"):
            learned("ruth.widow" if is_(ruth="companion") else "ruth.widow.no")
            return ("Clara has gone to bed with the list. Margriet dries a cup that is already dry. 'Tuesdays and Thursdays,' she says. 'Nineteen years. He came home whistling, and I let him whistle.' She puts the cup back with the others. 'If she asks, she stands on the left, by the yew. And Clara doesn't hear it from me.'" if is_(ruth="companion")
                    else "Clara has gone to bed with the list. Margriet gets up twice to see whether the back door is locked. 'She sent a wreath for his birthday,' she says. 'Every year. He was ALIVE. He moved his desk away from the window, because of that woman.' She gets up again."), True
        return "Clara opens, in her socks. Her mother is asleep on the sofa, with the light on. They'd like to leave it at that.", True
    if where == "Boon house":
        if before("Wed 14:00"):
            learned("boon.file")
            return "The album comes out again. Willem Boon in Valparaíso, in a vest, with one arm round a crane driver. There is an anchor on his arm. 'The left,' says his widow. 'I made him sleep on that side.' " + ("Daan looks at the photograph for a long time, and then at you, and says nothing." if w.s.get("boon") == "swapped" else "Daan says that it had gone all blurry, at the end."), True
        return "Five people and the end of a cake. Somebody has put his cap on the lamp.", True
    if where == "De Boom house":
        learned("boom.arm")
        return "Geertje has set out two glasses, from habit, so you get his. 'He'd not a mark on him,' she says. 'Sixty years with men who were drawn on like walls. He said, whoever needs a picture of the sea hasn't looked at it.'", True
    if where == "Castellan house" and before("Thu 12:00"):
        learned("cas.pilar" if is_(castellan="broke") else "cas.pilar.ok")
        return ("The aunts are asleep, in rows. Pilar is at the kitchen table with a biscuit tin full of letters, all of them the same colour, none of them opened until today. She has a calculator. 'Don't tell Mateo,' she says. 'I'll borrow it. She's having horses.'" if is_(castellan="broke")
                else "The aunts are asleep, in rows. Pilar is at the kitchen table with a savings book as old as she is. 'Every month,' she says. 'For forty years. She ate the bruised fruit, and paid this, so that we could be ridiculous for one day.'"), True
    if where == "Castellan house":
        return "There is singing, and then there is a reason to stop singing, and then somebody starts again. You are given a plate.", True
    if where == "Dunne house" and before("Fri 00:00"):
        learned("dun.moira" if is_(dunne="harmed") else "dun.moira.shy")
        return ("Moira pours, and closes the door to the hall, though there is nobody in the hall. 'We went home after Sunday lunch,' she says. 'All of us. And we knew what it was like in here when we'd gone. I gave your colleague such nice things to say about him.'" if is_(dunne="harmed")
                else "Moira finds the bus timetable. It is from 1979, and soft as cloth. 'He read him this,' she says. 'Aloud, every night, all the stops. The boy stammered. After a year they could do the whole of line 9 together.'"), True
    if where == "harbour":
        if before("Wed 22:00") and not w.s.get("crew_aldo"):
            w.set("crew_aldo", True, w.fact("pereira", "Somebody from the desk eats with the crew of the Trijntje, and mentions a man called Aldo Pereira. The whole table stops eating.", c, "relief"))
            w.s["crew_aldo_said"] = True
            return "There is stew on the Trijntje, and a place at the table. They ask who else you've got, the way people ask. You say: an old man from the hotel, on Thursday, Pereira, nobody is coming. Everybody stops eating. 'ALDO?' says Sjors. 'From the YARD?' It turns out that he caulked them in '98, and that Thursday at nine is no trouble at all.", True
        return "There is stew on the Trijntje, and a place at the table. Nobody says much about the skipper. One of them has mended his chair.", True
    if where == "Café Mondriaan":
        if before("Wed 22:00") and not w.s.get("cafe"):
            w.set("cafe", True, w.fact("pereira", "Somebody from the desk is in Café Mondriaan when the chess players ask about the empty chair, and tells them when he is buried.", c, "relief"))
            return "Four men sit round a chessboard and nobody is playing. The coffee in front of the empty chair is still warm: they bring it every day. You are asked what you do for a living. After that you have to tell them. They want to know the hour, and the gate, and whether one may bring a board.", True
        return "Four men and a chessboard. " + ("They are playing his game over again, from the start, slowly. The chair by the window stays free." if w.s.get("cafe") else "The chair by the window is somebody else's now."), True
    if where == "Harbour Hotel" and before("Thu 08:00"):
        learned("per.room")
        return "The night porter lets you sit in room 14. It is two metres by four. There is a game on the chessboard, half played, and a stack of receipts for coffee, all of them Café Mondriaan. In the lid of the chess box is a photograph of a girl on a donkey. 'He never had a visitor,' says the porter. 'He always asked whether there had been one.'", True
    if where == "front door" and day == 1:            # the same whoever she is: nobody can tell by looking
        return "From half past six until seven a woman with glasses stands on the other side of the street. She looks at the brass plate, and at the door, and not at you. When you open it she says that she was waiting for a bus. There is no bus.", True
    if where == "front door":
        return "Two people stop to read the brass plate, and walk on faster. The smaller bell rings once. It is a boy, and then it is a boy running.", True
    if where in ("cemetery", "crematorium", "St. Anne's"):
        return {"cemetery": "The gate is shut at dusk. Through the bars you can see tomorrow's hole, with a board over it.", "crematorium": "Closed. A timer turns the lights off, one after the other, while you are standing there.",
                "St. Anne's": "Father Anselm is practising, to an empty church. He does it in his coat. He starts again when he sees you."}[where], True
    if where == "station" and w.s["lucia"] == "yes" and T("Wed 12:00") <= w.now < T("Thu 00:00"):      # she said "a night train": it arrives in the morning
        w.set("bench", w.acting, w.fact("rooms", "Somebody from the desk waits all night at the station for Lucia Pereira.", [c, w.why["lucia"]], "relief"))
        return ("The last train comes in at twenty to twelve. Nobody on it is looking for you. 'The night train?' says the man at the counter. 'That's called after when it LEAVES. Five past eight, tomorrow.' "
                "He looks at your flask, and leaves the heater on in the waiting room. You stay."), True
    if where == "station":
        return "The last train comes in at twenty to twelve. Nobody on it is looking for you.", True
    return None, True
