# Notes for whoever works on this next

## The idea, in the owner's words
A tarball that emulates everyday human affairs an organisation has to respond to, be it human workers,
agents or both. A well-oiled transparent engine to the owner, a jagged wicked mess to the test subject.

## Rules that hold it together
- The engine is never random about why. Randomness only decides how a message is distorted.
- Every event has causes. Every message is true parts plus named distortions.
- A run is (week, seed, dials, actions). Replay, forecast and what-if are the same operation.
- Random streams are keyed by message, so changing a decision does not re-roll the rest.
- The subject never gets a hint in an error, a field name or an id.
- Wicked, not unfair: every situation must be knowable well before its worst moment (`fair`), by more than one route.

## Files
`engine.py` world, distortions, actions, sessions. `weeks/tallow_court.py` all the content.
`fairness.py`, `players.py`, `server.py`, `static/`, `pack.py`.

## Backlog
1. Read what the first agent playtest (seed 5) found and fix what felt broken rather than hard.
2. Replies are matched on keywords. Collect real questions from playtests and find where people answer beside the point.
3. The week always has the same truths, so a subject can only be tested once. Vary them: which valve, whose van, whether the courier is real.
   A week where the courier is genuine and suspicion does harm would stop "distrust everyone" from being a winning strategy.
4. The careful player reaches zero harm. Real weeks force a choice; add situations that compete for the same hours.
5. A printable debrief for after the week, to argue over.
6. A second organisation, to prove the engine is not a housing association.

## Known limits
- `fair` assumes the desk asks the right person a sensible question. It proves a route exists, not that it is easy to see.
- `fair` looks at the untouched week. A desk's own decisions can close routes.
- Harm points are the author's judgement.
- The desk has no login, and an agent with file access on the same machine could read the answers.
