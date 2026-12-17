# Stronger M, Q and H results with a different ending

An [80-scalar suffix](core_suffix.txt) changes the sharp bounds
from the [83-scalar seed family](CORE_CYCLE.md). The best M saving
rises from 67.06% to **68.23%**. At Q it rises from 65.44% to
**67.06%** and at H from 65.44% to **65.92%**. Each row compares the
best explicitly declared plan with the best automatic plan for its
own input. Different rows and families use different inputs.

| Level | Input | Declared | Automatic | Area saved |
|---|---|---|---|---:|
| L | [976 bytes](out/core-suffix/L-410.txt) | [39, 21,634 bits](out/core-suffix/L-410-old.png) | [20, 6,826 bits](out/core-suffix/L-410-new.png) | 68.56% |
| M | [696 bytes](out/core-suffix/M-270.txt) | [37, 15,334 bits](out/core-suffix/M-270-old.png) | [19, 5,006 bits](out/core-suffix/M-270-new.png) | 68.23% |
| Q | [522 bytes](out/core-suffix/Q-183.txt) | [38, 11,419 bits](out/core-suffix/Q-183-old.png) | [20, 3,875 bits](out/core-suffix/Q-183-new.png) | 67.06% |
| H | [422 bytes](out/core-suffix/H-133.txt) | [39, 9,169 bits](out/core-suffix/H-133-old.png) | [21, 3,225 bits](out/core-suffix/H-133-new.png) | 65.92% |

All eight PNGs recover the text in both [pinned readers](PROJECTION.md)
and the exact C++ bytes at the specified correction level. The Q input
has only five spare bits in 20-Q. [Other libraries disagree](CORE_IMPLICIT.md).

## Finding the ending

A new Hanzi cell can cost 45 declared bits at wide widths and
13 automatic bits at middle widths. For a candidate with automatic
price B and declared price D, this leaves 45B − 13D unchanged.
I searched ordered queues with up to two completed characters of
lead, favoring small values of that expression. I joined partial
paths to the existing suffix and inserted aligned copies where
the page would otherwise repeat. For example, the second 邯 and
second 崖 require fresh declarations in the attaining plan while
extending a single automatic Hanzi run. The score falls from
28,364 for the earlier repeating construction to 25,928.
The search was heuristic. The exact claims use only the supplied
words and the independent checks below.

## Sharp bounds for this ending

Use any nonempty prefix of m cells from the same
[7,115-letter alphabet](core_cycle_bound.py) with the same splice
requirement as in the [area proof](CORE_CYCLE.md). The prefix has a
declared Hanzi encoding on short assignments. At its end C++ has
emitted the prefix text and ｡, with E2 pending under assignment
20. JS has emitted the prefix text. Append the given 156 bytes
and 80 text scalars. Require a fit on both sides. Competitors can
change every segment boundary and use any lead.

On the automatic branch the prefix cells force Hanzi. Immediately
after them the first character ｡ forces Byte. The first byte A1
works in Shift JIS, and all alternative scalar interpretations fail.
The real JS parser gives suffix minima of 1,402, 1,478 and 1,522
bits by count band even when C++ is ignored. Including the prefix
header gives the lower bound

    automatic bits ≥ 13m + (1,418 or 1,496 or 1,542).

The [checker](core_suffix.py) verifies the supplied declared ending,
including the unfinished C++ scalar, JS segment outputs and every
switch. The ending costs 3,184 wide bits after crediting the initial
declaration shared with the prefix. Charging each prefix cell at
most 45 bits gives

    best declared bits ≤ 45m + 3,184.

For every possible automatic version u, bound m from the available
capacity using the first inequality. Substitute that maximum in the
second inequality. Convert the upper price to a declared version
ceiling v, bounded by 40. Minimizing the fraction (17 + 4u)² /
(17 + 4v)² over u proves exactly the four limits above. The
[log](out/replay-core-suffix.txt) gives the exact fractions.

## Attainment

The direct encoder uses the [alternating prefix](core_cycle.py)
with 19 ≤ m ≤ 454. For n = m − 19, the [reverse parser](core_double.py)
finds exact declared minima on all 436 fixed inputs of

* 3,638 + 40n + 6 floor(n/10) at narrow widths
* 3,863 + 43n at middle widths
* 3,184 + 45m at wide widths.

Every one exceeds the corresponding automatic price. The prefix
and the independently tested suffix attain the automatic bound
whenever the count fits. A narrow count overflow already exceeds
9-L capacity. The four selected inputs also pass an independent JS
search over the entire message. Historical priority and the best
possible saving over other suffixes remain open.

With the [pinned setup](CORE_ORDER.md#replay) run

    export PYTHONPATH=.deps:.
    python3 -B core_suffix.py
    python3 -B core_encode.py out/core-suffix/M-270.txt result.png --level M
