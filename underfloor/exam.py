"""Does somebody at the desk understand anything, or were they lucky? One week cannot tell. These five can.

The desks are five of 400 places, chosen because it goes badly there when everything is given to just anybody, and much better when
somebody looks who it is for: there the desk matters most.
BLIND says how much broke in sixty such blind weeks at each. A subject's week is worth the share of those it beats. Blind weeks
are worth a half on average, so five of them say how likely it is that somebody who understands nothing does as well."""
import math

from .beat import LAW, Beat
from .seat import WEEKS, Seat, breaks, finish

DESKS = (673, 490, 446, 661, 613)
PEOPLE, DAY_ONE, TIMES = 40, 2, 60
BLIND = {
    673: (56, 47, 54, 53, 43, 47, 50, 51, 55, 45, 66, 47, 49, 52, 61, 61, 64, 47, 66, 62, 39, 63, 34, 62, 39, 61, 42, 53, 46, 61, 64, 59, 54, 39, 55, 62, 49, 41, 45, 26, 33, 57, 61, 44, 59, 42, 61, 66, 58, 46, 44, 44, 57, 51, 50, 74, 52, 54, 51, 57),
    490: (70, 50, 59, 54, 71, 67, 66, 63, 52, 59, 58, 66, 66, 65, 44, 72, 56, 64, 63, 49, 66, 62, 52, 57, 45, 56, 61, 55, 69, 41, 37, 52, 64, 53, 52, 66, 39, 57, 53, 61, 57, 43, 42, 58, 72, 54, 83, 57, 56, 56, 41, 47, 44, 66, 67, 57, 60, 60, 44, 45),
    446: (57, 77, 96, 84, 67, 70, 79, 55, 122, 67, 83, 60, 57, 50, 72, 92, 86, 99, 98, 74, 77, 83, 70, 82, 67, 67, 69, 90, 73, 79, 88, 56, 76, 77, 85, 67, 80, 76, 89, 61, 73, 68, 82, 62, 78, 75, 74, 82, 84, 78, 68, 78, 53, 81, 85, 58, 74, 86, 70, 74),
    661: (77, 71, 73, 61, 59, 85, 76, 96, 71, 99, 66, 80, 66, 82, 80, 71, 75, 61, 87, 72, 71, 84, 69, 58, 92, 85, 81, 77, 88, 72, 70, 84, 83, 82, 72, 90, 84, 106, 64, 62, 71, 61, 78, 80, 76, 91, 88, 81, 92, 83, 81, 76, 81, 75, 77, 83, 66, 80, 73, 85),
    613: (47, 26, 17, 40, 65, 52, 56, 27, 33, 43, 58, 59, 68, 37, 58, 62, 57, 41, 77, 48, 57, 35, 35, 60, 22, 30, 53, 54, 55, 46, 52, 18, 23, 52, 26, 45, 73, 37, 48, 35, 48, 30, 30, 32, 49, 48, 28, 52, 37, 22, 57, 44, 45, 65, 41, 15, 47, 63, 42, 65),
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
        if saved.get("law", 1) != LAW:
            raise ValueError("This week was sat under an older law. It cannot be compared with the blind weeks of this one.")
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
        lines.append("So this was not luck." if p < .05 else "So this may well have been luck. That is not proof of the opposite: of those who do look who it is for, about one in a hundred also ends up here.")
    return "\n".join(lines)
