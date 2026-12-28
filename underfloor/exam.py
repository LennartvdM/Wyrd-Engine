"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

The desks are the five of 400 places where it goes worst when everything is given to just anybody: there the desk matters most.
BLIND says how much broke in sixty such blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well."""
import math

from .beat import Beat
from .seat import WEEKS, Seat, breaks, finish

DESKS = (699, 497, 674, 424, 467)
PEOPLE, DAY_ONE, TIMES = 40, 2, 60
BLIND = {
    699: (71, 72, 78, 78, 52, 67, 82, 75, 81, 75, 72, 54, 99, 81, 69, 54, 60, 84, 68, 75, 76, 84, 72, 75, 63, 68, 58, 84, 74, 70, 62, 63, 82, 69, 66, 75, 82, 61, 80, 70, 70, 70, 78, 73, 90, 67, 71, 79, 83, 77, 78, 72, 69, 82, 65, 85, 73, 80, 79, 69),
    497: (68, 53, 69, 96, 47, 76, 54, 52, 51, 71, 82, 56, 76, 41, 66, 60, 60, 61, 67, 62, 72, 51, 61, 57, 65, 74, 49, 76, 38, 45, 73, 47, 47, 49, 64, 50, 39, 77, 82, 69, 63, 54, 62, 70, 61, 51, 74, 69, 59, 75, 74, 83, 60, 41, 65, 65, 47, 64, 59, 49),
    674: (77, 60, 74, 66, 77, 66, 58, 76, 70, 77, 65, 76, 63, 80, 67, 62, 67, 82, 67, 69, 61, 70, 62, 65, 69, 87, 77, 72, 67, 70, 67, 58, 85, 60, 69, 73, 66, 62, 86, 57, 65, 65, 69, 63, 58, 54, 60, 70, 58, 80, 67, 66, 61, 69, 73, 68, 67, 64, 84, 60),
    424: (83, 72, 63, 73, 63, 89, 75, 73, 71, 75, 76, 71, 80, 70, 101, 73, 73, 78, 54, 78, 87, 72, 86, 70, 70, 60, 59, 94, 62, 91, 77, 75, 72, 74, 64, 90, 55, 102, 69, 70, 106, 70, 69, 81, 109, 71, 76, 88, 86, 74, 72, 66, 65, 81, 68, 62, 70, 64, 79, 80),
    467: (26, 39, 45, 41, 68, 76, 49, 51, 66, 65, 58, 32, 65, 23, 41, 74, 20, 76, 35, 35, 32, 37, 51, 39, 29, 62, 25, 59, 64, 58, 34, 71, 73, 53, 40, 59, 45, 49, 48, 84, 71, 60, 44, 41, 52, 32, 61, 40, 40, 60, 43, 58, 51, 36, 81, 68, 53, 32, 30, 80),
}


def share(desk, broke):
    """The part of the blind weeks at this desk in which more broke. A tie counts for half."""
    b = BLIND[desk]
    return (sum(x > broke for x in b) + sum(x == broke for x in b) / 2) / len(b)


def chance(shares):
    """How often blind weeks at so many desks together do at least as well (the sum of so many even draws, Irwin and Hall)."""
    n, x = len(shares), len(shares) - sum(shares)
    return sum((-1) ** k * math.comb(n, k) * (x - k) ** n for k in range(int(x) + 1)) / math.factorial(n)


def judge(runs):
    """What the owner hears. runs: saved weeks of one subject, one for each desk."""
    seen, lines = {}, []
    for saved in runs:
        n = saved["seed"]
        if n not in DESKS or (saved["people"], saved["day"]) != (PEOPLE, DAY_ONE):
            raise ValueError(f"This is not a desk of the exam: place {n}.")
        if saved.get("after"):
            raise ValueError("Somebody sat there before. That is another week than the one of the exam.")
        if n in seen:
            raise ValueError(f"Desk {DESKS.index(n) + 1} is in here twice. Each may be sat once, and the first time counts.")
        s = Seat(n, PEOPLE, saved["actions"], Beat(n, PEOPLE).run(WEEKS * 7 + DAY_ONE), DAY_ONE)
        if s.w.now < s.end:
            raise ValueError(f"Desk {DESKS.index(n) + 1} was not sat to the end.")
        seen[n] = len(breaks(finish(s), s.start))
    for n in sorted(seen, key=DESKS.index):
        lines.append(f"Desk {DESKS.index(n) + 1}: {seen[n]} broke. With somebody blind {sum(BLIND[n]) / TIMES:.0f} on average, from {min(BLIND[n])} to {max(BLIND[n])}. Better than {100 * share(n, seen[n]):.0f} of 100 blind weeks.")
    shares = [share(n, b) for n, b in seen.items()]
    p, mean = chance(shares), 100 * sum(shares) / len(shares)
    lines += ["", f"Over {len(shares)} desk{'s' * (len(shares) > 1)}: better than {mean:.0f} of 100 blind weeks. Somebody who gives everything to just anybody does this well {'less than once in 1000 times' if p < .001 else f'{100 * p:.1f} times in 100'}."]
    if len(shares) < len(DESKS):
        lines.append(f"Not an answer yet: {len(DESKS) - len(shares)} of the {len(DESKS)} desks still to be sat.")
    else:
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite: of those who do look who it is for, about one in twenty-five also ends up here.")
    return "\n".join(lines)
