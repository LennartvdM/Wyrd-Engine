# Notes for whoever works on this next

## The idea, in the owner's words
A tarball that emulates everyday human affairs an organisation has to respond to, be it human workers,
agents or both. A well-oiled transparent engine to the owner, a jagged wicked mess to the test subject.

## Rules that hold it together
- The engine is never random about why. Randomness only decides how a message is distorted.
- Every event has causes. Every message is true parts plus named distortions.
- A run is (week, seed, dials, truths, actions). Replay, forecast and what-if are the same operation.
- Random streams are keyed by message, so changing a decision does not re-roll the rest.
- Truths may differ, openings may not: until Tue 11:30 every combination of truths sends identical messages (tested).
- Scarcity must be real: `best_night` in the tests tries every way to share out the warm places and no week reaches zero.
- The small letters (`weeks/small_letters.py`) read the same whether harmless or serious, for every seed (tested).
- When an order could be misheard, the answer comes at once, not hours later.
- The subject never gets a hint in an error, a field name or an id.
- Wicked, not unfair: every situation must be knowable well before its worst moment (`fair`), by more than one route.

## Files
`engine.py` world, distortions, actions, sessions. `weeks/tallow_court.py` the main story, `weeks/small_letters.py` the ten small letters.
`fairness.py`, `players.py`, `server.py`, `static/`, `pack.py`.

## Backlog
1. **The small letters (0.4) separate players, see playtest 5; more runs are needed to say how reliably.** One technician with a list, ten letters on Tue and Wed. On those letters the careful player
   averages about 2 harm, first come first served about 8, nobody about 18. One blind agent landed at 9.
   Ideas: serious letters are the understated ones too often, so let some loud ones be serious and some humble ones harmless in the same week.
   Before that: playtest 4 found the best possible sharing of warmth by Thursday noon, see below. The rest of the week was solved again.
   Before the frost, two blind agents: harm 2 (both the engine's fault) and harm 0. A test everyone passes measures
   nothing. The first agent had nearly everything solved by Tuesday 13:00 and then had empty days. Warm places, money and goodwill are now scarce. Desk hours
   still are not: the careful player has whole afternoons free.
2. Heat and leak still have one truth each. Ideas: Mr. Okafor turned the radiator off himself after a wrong bill; 3C really is
   condensation from a dead fan.
3. Replies are matched on keywords. Every playtest shows new questions that miss; keep collecting them.
4. The remaining pure decoys (umbrella, password, FlowDesk) still come one per lull and never matter.
5. A printable debrief for after the week, to argue over.
6. A second organisation, to prove the engine is not a housing association.

## Playtests
**1, a fresh agent, seed 5, desk only, about 80 actions.** Found every situation. Harm 2, and both points were the engine's mistake:
a warning about the electric fire was read as a complaint about noise. Also found: people and records not noticing repairs, Halima
answering about a parcel before there was one, old mail being "resent", one stock reply shared by everybody. All fixed, with tests.
Replies to message ids could reach someone else in a what-if; fixed too.

**2, a fresh agent, seed 9, all four truths flipped, 95 actions.** Harm 0, spent 880. It looked before it acted every time. It refused the
driver before asking Halima, then recovered by telling her. Broken: contractors could not be rebooked, waiting for news skipped Friday,
Halima had tablets half an hour after hearing of them, questions asked kindly got a stock reply, small matters (hedge, letterbox) went
nowhere. Fixed. It also said what gives the puzzle away: everything starts on Saturday, each lookup returns exactly one decisive fact,
the padding is obvious, and Friday is empty.

**3, a fresh agent, seed 14, van home, rats, hunter, rent paid, oxygen, 138 actions, version 0.3.0.** Harm 7 where 3 was possible, but 4 of the 7
were the engine's fault: "take one off something in stores" was read as an order to take the heater away from Mr. Okafor, and neither
asking him, asking Joris nor visiting could reveal it. Everything before the frost was solved again. The number therefore says nothing about
difficulty. Fixed in 0.3.1: a heater only leaves a flat on an order that names the flat, its people or "them"; people, visits and
records say where the heater is; the spare is plainly scrap; Ngozi and the director answer what was said.
It never asked Mr. Winkel to share his stove or offered anyone the guest flat. Lesson: when a keyword guess would take something
away from somebody, ask back instead of guessing.

**4, a fresh agent, same week as 3, version 0.3.1, 144 actions.** Harm 8, of which 5 were the engine's fault, by over-correcting playtest 3:
a clear order to move the heater from 3B to 3A was refused because it also said "it does NOT go to the lobby", and each misunderstanding
took two hours to come back. Replaying the same decisions on 0.3.2 gives 3, the least possible (Mei-Lin and Teun). It got Mr. Winkel to host
Mr. Okafor, sent his heater to Pauline and gave 1D to the family. It asked Teun three times where he would sleep and got a stock line about
a bath. Fixed: Joris answers heater orders on the spot, asks once before taking it from anybody, and says when it will be tomorrow; Teun
says he will be in the van; Pauline is not at home after the ambulance; Mr. Winkel can tell what happened; the hedge stays cut.
Lesson: a misunderstanding must surface at once. Wickedness belongs in the situation, never in whether the desk was heard.

**5, a fresh agent, seed 21, truths by seed, 160 actions, version 0.4.0.** Harm 12; the careful player gets 5 in that week, first come first served 11,
nobody 56. The first blind run that made real mistakes: it never asked Tomasz about his fan ("no hurry") and he was gassed; it asked Iris once, got a
vague answer and let it go; it read the director's note about Teun on Tuesday afternoon and only said no on Wednesday, when he was already painting.
It found Mrs. Kuipers, the fuse box and the window. 2 of the 12 were the engine's fault: the boiler room door could not be mended, and the wasted hour cost
the stairs light (replayed without that job: 10). Fixed, with better answers about hosting, about Friday, and after things went wrong; the register now
lists everybody. It said the giveaway is that humble letters are the dangerous ones.

## Known limits
- `fair` assumes the desk asks the right person a sensible question. It proves a route exists, not that it is easy to see.
- `fair` looks at the untouched week. A desk's own decisions can close routes.
- Harm points are the author's judgement.
- The desk has no login, and an agent with file access on the same machine could read the answers.
