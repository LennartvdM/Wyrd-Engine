"""What if people asked around, or went to just anybody now and then? Trials on the whole place instead of one week at the desk.

In the law somebody who knows nobody for a thing goes on sitting on it. Here a share of the people do one thing more: they ask those
they know whom *they* would go to, and go there. The same places, from the same first day, with nobody at the desk doing anything
special. Mail does not look like that, so it is not in the law. But it is something one can change in a real place.

The other trial needs no knowledge at all: of everything people have to give away, a share goes to just anybody who is there and has
room, however well they know somebody for it. Nothing in the mail says that people do this, so it is not in the law either."""
import statistics
from multiprocessing import Pool

from .beat import Beat

STRAYS = (0, .01, .03, .1)
SHARES, PLACES, SETTLE, WEEKS = (0, .25, .5, 1), (1, 2, 3, 4, 5, 6), 26, 8


def _one(job):
    seed, people, share, what = job
    w = Beat(seed, people, **{what: share}).run(SETTLE * 7)
    n, k = len(w.events), len(w.weighs)
    w.run(WEEKS * 7)
    return {"seed": seed, "share": share, "breaks": sum(e[1] == "break" for e in w.events[n:]) / WEEKS,
            "full": 100 * statistics.mean(w.weighs[k:]) / sum(c.holds for c in w.c), "passes": sum(e[1] == "pass" for e in w.events[n:]) / WEEKS}


def trial(people=40, places=PLACES, shares=None, workers=None, what="ask"):
    """what: "ask" or "stray"."""
    shares = shares or {"ask": SHARES, "stray": STRAYS}[what]
    with Pool(workers) as p:
        return p.map(_one, [(s, people, share, what) for s in places for share in shares], chunksize=1)


def text(rows, people, what="ask"):
    out = [f"{len({r['seed'] for r in rows})} places of {people} people, looked at for {WEEKS} weeks after half a year.",
           "Whoever knows nobody for a thing asks those they know whom they would go to." if what == "ask" else
           "Now and then something goes to just anybody who is there and has room, instead of to whom one would go.", "",
           f"{'who does that' if what == 'ask' else 'how often':16}{'breaks a week':>16}{'from place to place':>24}{'how full, %':>14}{'hand-overs a week':>20}"]
    for share in sorted({r["share"] for r in rows}):
        x = [r for r in rows if r["share"] == share]
        b = [r["breaks"] for r in x]
        who = {0: "nobody (the law)" if what == "ask" else "never (the law)", 1: "everybody" if what == "ask" else "always"}.get(share, f"{100 * share:.0f} of 100")
        out.append(f"{who:16}{statistics.mean(b):16.1f}{f'{min(b):.1f} to {max(b):.1f}':>24}{statistics.mean(r['full'] for r in x):14.1f}{statistics.mean(r['passes'] for r in x):20.0f}")
    return "\n".join(out)
