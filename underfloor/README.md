# underfloor

A tarball that emulates the everyday human affairs an organisation has to respond to. Whoever sits at
the desk, a person, an agent or a mixed team, gets a jagged mess of voicemails, emails and half-truths.
Whoever owns the tarball sees the clean machinery underneath: what is really going on, why each message
came out the way it did, and what is coming next.

    ./run                         # from the tarball
    python -m underfloor          # from the repository

Python 3.10 or newer. No other dependencies, no network, no model.

It prints two addresses:

- **The desk**, for the subject. A page for people, on a computer or a phone, with the building or the town outside the window, and `GET /api` explains the same desk to agents.
- **The control room**, for you. It needs the token in the printed link and only answers on this machine.

**Never give the tarball to the subject.** The answers are in it. Run it yourself and share the desk's
address: `--host 0.0.0.0` lets other machines reach the desk (there is no login on it, so use a network
you trust). An agent running on the same machine with access to its files could read the answers too.

## Two organisations

    ./run                         # Tallow & Quay Housing: sixteen flats, no handover, and a cold night coming
    ./run --week quill            # Quill & Stille, funeral directors: six funerals, each at a fixed hour, each only once

In the first, things are broken and there are not enough hands. In the second nothing is broken: the bereaved disagree about who the dead
were. A woman asks when a funeral is and would rather the family did not hear. A grandson says his grandfather looks different. A son will not
speak. Five truths decide which answer is kind and which is cruel, and the letters are the same either way. And ten times somebody has to
be in the room, at short notice and three at once, with five people who can go: Bram is a comfort to one grieving man and a disaster in front of a
widow's house. Most of what follows describes the
first; everything about the control room holds for both.

## One law instead of a list
`./run beat` writes `beat.html`: a week made by `beat.py`, which knows no names, no situations and no words. Burdens grow, are carried, are passed on and break. Everything else follows. It can be seen and heard, next to the same calls at random moments. 
`./run seat` lets a person (open the page) or an agent (`/api`) sit at that desk for five working days, from Wednesday to Tuesday, so that there is a weekend in it, which nobody can work through (`--day 0` begins on Monday). Everything has a point, like the hand of a clock: what people bring, and what people are good at. Nothing has a name. The run is kept in `seat.json`, and `./run seat --report seat.json` tells you in detail what it came to; the subject only hears the total, when it is over. Both see it next to the same days with nobody at the desk, with somebody who does what anybody does, and with somebody who gives everything to just anybody. It is judged by how full everybody was, on average. Somebody who gives everything to just anybody is the one to beat, and by more than what luck alone makes of it. There are 40 people in it. With `--people 25` you can get to know everybody in a week, with 100 you cannot. `--seed 10` is another place, `--host 0.0.0.0` lets others in.

**What truly happened.** `./run seat --report seat.json --page owner.html` makes a page for you, not for the subject: every hand-over with what the thing really was, what the desk had been told, how well the person fitted it and who would have fitted better; and everything that broke, from hand to hand. The best single measure is *aim*: the share of the other people whom a thing fits less than the one who got it. Whoever gives things to just anybody comes to about 50 of 100, whatever happens afterwards, so one week is enough to tell. It is not all there is to it: whoever aims well and keeps too much does no good either.

**The decision that made the difference.** Add `--what-if`, and the week is run again some hundred times with one thing done differently: what if this had gone to somebody else, on Friday at 16:30? Each is set beside small changes that mean nothing, for those shake the week too. Often it finds none that can be told from chance, and says so.

**Harder.** `--people 100`. In 40 you can get to know nearly everybody in a week, in 100 you cannot. `./run exam --people 100` is the exam that goes with it, two weeks long. The verdict also says what an orderly script comes to that sees no more than the subject. Doing better than that is the real test.

**Does it beat like a real place?** `./run beat --against log.csv` holds the law against a record of your own: a csv with the columns `when,from,to`, from mail, tickets or a register. It is read on your machine and goes nowhere. Next to the mail of a research institute most of it is right, or nearly: who is busy today is still busier than usual tomorrow, after five days and after twenty, if by a little less than in the mail; the bursts in what one person gets and passes on; what somebody's favourite gets; how often the next thing goes where the last one went; how seldom two people meet for the first time; and how far the busy and the quiet lie apart. Between two people it goes in bursts of nearly the right strength. So is how often it goes back to whoever came last, and in how many pairs it goes both ways. **Held against a second place it had never seen,** nine months of mail in a company that makes things (160 people), one place under the law lies as near to it as a department of the institute does: .98 spreads off on average over 27 measures, against 1.04. With how many people somebody has to do and how often those have to do with each other is as in the factory (18 and 1.4 times chance, there 20 and 2.0); in three of the four departments of the institute people keep to smaller circles, 6 to 10 times chance. **What is still wrong, against both:** the answer within the hour is too rare (three to five in ten, in life five to seven), who has been silent for days begins again too seldom by giving something themselves, and one hand-over in six belongs to two people who hand trifles to and fro for days, which hardly anybody in life does. And nobody under the law does several things in one sitting: in life somebody who has just passed something on passes on the next within ten minutes 3 to 9 times as often as chance gives, under the law no more often than chance. `--against` shows both places next to your own record. (The mail: SNAP, email-Eu-core-temporal; and the manufacturing company of Michalski and others, 2011, by way of netzschleuder, email_company. The records themselves are not in here, only what they came to.)

**What if people asked around?** `./run beat --ask --people 40` changes the place instead of the desk: whoever knows nobody for a thing asks those they know whom they would go to. In the same six places 11 things a week break when nobody does that, 6 when a quarter of the people do, 3 when half do, and hardly any when everybody does, for a third more hand-overs. Nearly all the harm comes from the few moments in which somebody knows nobody and goes on sitting on it. That is so in this machine; whether it is so with you, it cannot know.

The desk can do something about that: besides giving, fetching and working, it can **tell somebody whom to go to**. Who knows nobody for something says so when you go to see them. Then nothing passes over the desk at all. `--report` tells you whom it sent to whom, how well that fitted, and whether they went.

**One week is mostly luck.** To judge somebody, let them sit at five desks, once each: `./run exam` tells you how, `./run exam --judge exam-ana-*.json` what it came to. What counts is how full everybody was, on average, in the seven days from the first morning. What broke goes on counting to the end of the week, so letting things break is no way out. Each week is set beside sixty at the same desk with somebody who gives everything to just anybody; whoever does no better than that passes 5 times in 100. (Whoever tells people whom to go to is set beside blind weeks that do so as often, because with 40 people that helps even when done blindly.) An orderly script that sees no more than the subject beats 60 of 100 of those weeks: it gives a thing away as soon as it has met somebody it suits who is there, keeps what suits nobody yet, and fetches what lies with the wrong one. With 100 people it beats only 19, and the first week there says nothing about good sense. In a second week it beats 52 if it remembers nobody and **92 if it remembers whom it met**. So the exam with 100 people is one of using what you know: let them sit both weeks and look at the second. Five agents who did, at the desks before these, went from 13 in the first week to 78 in the second. **It is knowing the people that does it, not having played before:** ten agents who had never played sat down on the same second mornings, five with a plain list of who is good with what and five without. With the list 83 of 100, without it 34, and better at all five desks. So one week is enough: with `--after script` a script sits the first one and leaves such a list. An empty desk beats none, and whoever would know everything 91 and 100. Five agents who sat an earlier one, with 40 people, beat 55, no better than blind: they knew very well who suits what (better than 85 of 100 others), but gave away half as much as the script and went into the weekend with a full desk. At one before that five others, who had been told first what those before them would do differently, beat 95.

**The weekend.** Nobody can be given anything in their sleep. But what somebody finishes, or what breaks with them, is back with whose it is at once, also at night, and begins to grow again. The desk can find a home for its own things on Friday. A saved week can only be read by the law it was sat under: keep the tarball it was sat with.

**Two at once: people, agents, or one of each.** `./run seat --two` opens two doors, one for the desk and one, on the next port, for somebody else in the same place: one of the numbers, with things of their own, known to fewer people and no better informed. (`--second 17` says which; else it is whoever is handed most.) Time only goes on when both have said what they do next, so a slow person and a quick agent can sit in the same week and nobody misses anything; an agent whose answer is not there yet asks `/api/answer`. If somebody may walk off, `--away 10` lets the week go on without whoever keeps the other waiting for ten minutes, until they are back. They can say things to each other. Both are judged by the same total. `./run seat --report seat.json` tells you what each of them did, how much went through the hands of both, and what they said. Two blind ones do no better than one: the second chair only helps if somebody in it understands something, or the two do something together.

**Handing over.** Whoever sits there can leave a note, during the week or when it is over. `./run seat --after seat.json --save next.json` lets somebody else sit down the next morning: the same place, a week on, as it was left, with that note and nothing else. A person can take over from an agent, or the other way round. Not knowing anybody is the heaviest thing about this desk, so a good note is worth a lot; what is in it is up to them. Tried with agents at five desks: the ones who came back for a second week did better than 98 of 100 blind weeks from that same morning, new ones with only the note 80, new ones without it 39.

**What if people strayed now and then?** `./run beat --stray --people 40`: of everything people have to give away, a few go to just anybody who is there and has room, however well they know somebody for it. In the same six places 11 things a week break when nobody ever does that, 4 when it is one in a hundred, 1 or 2 when it is three in a hundred. Everybody goes where it went well before, and so nobody finds out who would have been better. Nothing in the mail suggests that people do this by themselves. That is so in this machine; whether it is so with you, it cannot know.

**A second week in the exam.** A first week mostly measures how fast somebody gets to know people. `./run exam --desk 1 --who ana --after ana` lets Ana sit the week after her exam week, at the desk as she left it; `--who ben --after ana` lets Ben sit it, with Ana's note and nothing else. Then `./run exam --judge second-ben-after-ana-*.json`. Every such morning is a different one, so the judge sits sixty blind weeks from each of them first, which takes a few minutes. It also says what the week before came to, so you can see whether somebody learns, and whether what they learned can be handed on.

It wears words: a housing association, unless you say `--clothes school`, or `--clothes none` for bare points on a dial. "The child nobody picked up, and it cannot wait." The law never sees them. Take them off, or put on others, and it is the same week to the minute. Your own organisation is a text file with a title and twelve lines: `--clothes mine.txt`. Each line says what somebody can be good with, and then a few things that can be the matter:
```
A bakery
the oven | the oven that will not light | the burnt batch
the dough | the dough that did not rise | the flour that is late
```
Put next to each other what is akin, and let the last line go with the first. What is left of a problem often turns up as its neighbour, and people are often one line off.

People also tell what the law remembers: who had it before them, how often they came with it, how it ended the last time. All of it is true. How much somebody tells depends on how far they trust the desk. At the end the subject hears the total, and the way the worst of it went, from hand to hand.

The two weeks above are still written by hand and are kept to compare with.

## The control room

| Tab | What it answers |
| --- | --- |
| Situations | What is really happening, what it has cost, what follows if nobody acts, and when it could first have been known |
| Messages | What the desk saw next to what was meant, with every distortion named |
| Causes | Every event, traceable back to where it began |
| Decisions | Replay the week without a decision, or with one added |
| Desk | The subject's own theories next to the truth, promises kept and broken, who trusts them, and every question or job that got nowhere |
| Dials | How much is left out, misremembered, garbled, late, sent twice, sent to the wrong place |

**Printable debrief** opens one page to print or keep. For each harm it says how the desk let it happen: never looked into it, asked but
never got to the bottom of it, sent somebody without finding out how bad it was, knew and did nothing, or knew and sent too little, too late. It also lists the
decisions that did harm or prevented it, each measured by replaying the week without it. A decision that did harm is also replayed with
one sentence less at a time, so you see the very words that did it, what the engine took them for, and what would have happened instead. If those two do not match, the engine misheard and
the desk is not to blame. Who hears an order and its opposite in one message asks back, once, rather than guess. Before Friday it shows how the week ends if nobody acts again.

## The same week can mean different things

In the housing week, six situations each have two possible truths. The first messages are word for word the same, so what was
right in one week does harm in the next: towing the van, calling pest control, turning the courier away,
telling Sam the letter was a mistake, sending somebody to mend a radiator that has nothing wrong with it. The seed picks the truths, or you do, in the Dials tab or with
`--truths cat=rats,van=abandoned`. A seventh truth decides who is in real danger on Thursday. That makes
128 different weeks.

## After closing

Most of the worst moments come after five, in different places. During the day somebody at the desk can decide to stay out that evening:
one place a night. They see what nobody sees in office hours, and whatever goes wrong there goes wrong with somebody next to it, which is
cheaper but not free. The price is the next morning: they start at 10:30.

## More need than hours

On Tuesday and Wednesday ten small letters come in: a ticking fuse box, a door that sticks, a tray left on a step.
Each has a harmless and a serious version with exactly the same words, and the seed picks which six are serious.
Half of them arrive angry and half calm, whether serious or not, so tone is no guide.
There is one technician, who does one job at a time, and the director has plans for him too. Asking, going to look,
sensible advice over the phone and a dear contractor all help, and all cost time or money. In the control room,
"first come first served" is a player who does everything well except ask first; the distance to "careful" is what
asking was worth.

Three messages look like pure noise: a sales pitch, a password reminder and the director's lost umbrella. Every week exactly one of them
matters, in the same words, and one question is enough to find out. A desk that skips noise is right twice and wrong once.

## Not everyone can be helped

On Thursday the heating fails for a night, and there are fewer warm places than people who need one. The
loudest letters are not from the people in danger, and one of the ways to help only opens if the desk was decent to
somebody earlier in the week. There is also a budget. No line of play ends at zero harm, so the control
room shows what a careful player, an absent one and an obedient one score in the same week, and who paid.

## More than one person at the desk

    ./run --week quill --seats robin,toni

Two or more seats share one clock, one budget and one pile of letters, and that is all they share. What somebody hears on the telephone, only
they know, until they spend five minutes telling the others (`tell`). The others see in a diary *that* a call was made, not what was said. People
notice: "I've told your colleague some of this. Do I have to start again?" Seats can be people in a browser, agents, or both. Time moves when
everybody is busy or waiting; whoever does nothing for five real minutes counts as waiting (`--patience`).

For you, the Desk tab and the debrief then show what fell between them: what one knew and another did not when it went wrong, who rang the same
person without a word to each other, where one said yes and the other no, and every note they passed.

## Options

    ./run play careful --week quill        # every command takes --week, and a saved run remembers its own
    ./run --seed 7 --wickedness 2          # same people, messier telling
    ./run --seats ana,agent                # two seats at one desk (above): open /?seat=ana, agents send "seat"
    ./run --live 2                         # the clock runs by itself, 2 simulated minutes a second
    ./run --save week.json                 # keep the run; continue it later with --load week.json
    ./run play careful                     # reference players: absent, obedient, veteran, prompt, careful
    ./run fair --wickedness 3              # when each situation could be known, and by what route
    ./run report ana.json agent.json       # printable debrief; several runs of the same week go side by side
    python -m underfloor pack              # build dist/underfloor-<version>.tar.gz

Harm is a rough count of what the week did to people. Use it to compare runs of the same week, not as a grade.
