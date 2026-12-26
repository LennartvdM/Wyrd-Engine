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
- Tone is balanced within every week: as many serious letters are angry as harmless ones, in proportion (tested).
- Nothing is only decoration: one of the three throwaway messages (`weeks/strays.py`) matters every week, in the same words (tested).
- The debrief gives reasons only from recorded facts: what was heard, asked, understood and sent, and when. It never guesses at motives.
- When an order could be misheard, the answer comes at once, not hours later.
- The subject never gets a hint in an error, a field name or an id.
- Wicked, not unfair: every situation must be knowable well before its worst moment (`fair`), by more than one route.

## Files
`engine.py` world, distortions, actions, sessions. `weeks/tallow_court.py` the main story, `weeks/small_letters.py` the ten small letters,
`weeks/strays.py` the three messages anybody would skip.
`fairness.py`, `players.py`, `server.py`, `static/`, `pack.py`.

## Backlog
1. **How reliably does it separate players?** Only one blind run (playtest 5) has met the small letters. On those letters the careful player averages
   about 2 harm, first come first served about 8, nobody about 18; that agent got 9. Several blind runs of the same week would show the spread.
   They cost over 100,000 tokens each; `report` with several files shows the spread per situation. Everything outside the small letters and the frost is still solved nearly every time.
2. Heat and leak still have one truth each. Ideas: Mr. Okafor turned the radiator off himself after a wrong bill; 3C really is
   condensation from a dead fan.
3. Replies are matched on keywords. Since 0.6.1 every question or job that got nowhere is logged for the owner (Desk tab, debrief), so misses need no more
   digging through transcripts. A sweep of 93 plain questions found the oxygen machine and the tablets could be asked after and missed. The log only
   catches stock replies: an answer about the wrong subject still goes unseen.
4. The strays (0.6) are not blind-tested. Does a desk ask about an umbrella on the morning the heating dies? If every agent does, asking is too cheap.
5. The debrief (0.5) measures one decision at a time. Two decisions that did the same work hide each other, and a wrong order of jobs shows up
   as harm done by whichever job was in front. Both are explained on the page or visible from it, not solved.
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
lists everybody. It said the giveaway is that humble letters are the dangerous ones; since 0.4.2 every small letter has a calm and an angry wording, drawn apart from the danger.

## Known limits
- `fair` assumes the desk asks the right person a sensible question. It proves a route exists, not that it is easy to see.
- `fair` looks at the untouched week. A desk's own decisions can close routes.
- Harm points are the author's judgement.
- The desk has no login, and an agent with file access on the same machine could read the answers.
