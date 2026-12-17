# Sharp QR prices through twelve repeated modes

[Five verified pairs](out/native-strict-deeper.zip) · [Grid and price optima](out/native-strict-deeper-grid.csv) · [Shortest length intervals](out/native-strict-deeper.csv) · [Full replay](out/replay-native-strict-deeper.txt)

Use one Model 2 QR symbol and the [strict alphabet](NATIVE_STRICT.md)
of 13,976 native cells without U+00B7. Each pair fixes the Unicode text,
two raw C++ bytes per cell, and correction level. Both plans use explicit
character-set declarations. Require zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0 to recover the text. C++ may get at most three
completed characters ahead. These are constructed inputs. Historical
priority of the bounds is unverified.

Let n count characters and d count adjacent pairs in the same native
mode, including pairs across shift boundaries. A shift is a departure
from agreement through the first full return. If the plan contains a
shift and d ≤ 12, its unpadded bit price at the indicated widths, when
it fits, satisfies

    M ≥ 32n + 893 − 37d    at versions 10–26
    W ≥ 34n + 899 − 39d    at versions 27–40.

**The same text and bytes attain both inequalities.** Take the
230-character input with 11 repeats below. At M correction it reaches
25-M at 7,846 bits. At Q correction it reaches 32-Q at 8,290 bits.
In each comparison the aligned plan costs 9,562 bits. The two
correction levels are tested separately.

| Repeat limit | Reduction | Cells | Aligned bits | Minimum competing bits |
|---:|---|---:|---:|---:|
| 10 | 29-M → 25-M | 229 | 9,549 | 7,851 |
| 11 | 29-M → 25-M | 230 | 9,562 | 7,846 |
| 12 | 29-M → 25-M | 231 | 9,575 | 7,841 |
| 10 | 29-L → 25-L | 292 | 12,256 | 9,880 |
| 11 | 29-L → 25-L | 293 | 12,269 | 9,869 |
| 12 | 29-L → 25-L | 294 | 12,282 | 9,864 |

Across all starts the number of reductions grows from 88 to 89 to
90 as the repeat limit increases. The largest reduction remains four
versions and 4,000 / 17,689 of the grid area, about 22.61% before
the quiet zone. Inputs can change between rows. Each minimum is over
the indicated class of inputs and both plans in a row encode the
same input. The ten-repeat examples are in the [previous replay](NATIVE_STRICT_TEN.md).

With **no limit on repeats**, the same calculation settles 77 of
the 97 earlier shortest lengths at lead three, including 72 exact
prices at that length. Each question fixes the earlier destination
or any smaller version. The 20 remaining length intervals have width
at most five cells.

## A lower bound at a full queue

Keep the strict alphabet, forced opener and lead-three convention of
the [eight-repeat proof](NATIVE_STRICT_REPEATS.md). A repeated pair
is a pair of neighboring cells with the same native mode. The bound
here applies to a single first-return shift.

Track two descendants of the last rule that raised the queue from two
scalars to three. If the split emits *x*, *y* after the survivor *o*,
the queue is in one of three phases. Its order is (*o*, *x*, *y*),
(*x*, *y*, *o*) or (*y*, *o*, *x*). A full-to-full step must remove
the first scalar and append one scalar. It cannot use a pending UTF-8
prefix. In the first phase allow either mode without testing *o*. In
the other phases require a legal one-scalar transition on the tracked
head. Rotate to the next phase and charge one when the mode equals the
previous mode.

There are 1,737 descendants of split outputs under one-scalar rules.
For each ordered pair, phase and previous mode, compute a shortest
distance in this relaxed graph. Seed every split at cost two. Also
inspect all exact forward labels through one repeat, recording the
actual entry price after every split from two scalars to three. Any
entry of price zero or one is included exactly, and every more costly
entry is covered at a price no higher than its actual price. Induction
over full-to-full steps then bounds the price of every full prefix from
below.

For a reverse label of distance *b*, let *m* be the first suffix mode.
Minimize over all three rotations and both previous modes, adding one
if the previous mode equals *m*. Call the result *a*, using zero at
non-full queues. Any complete path using this suffix has at least
*a + b* repeats. Therefore the reverse search may reject a label when
*a + b* exceeds the target. A feasible path keeps a representative at
every suffix, since merging identical labels can only decrease *b*.

As before, cut at the second repeated pair. The prefix has cost one,
the cut costs one, and the suffix costs at most the target minus two.
For each meeting, walk back through all affordable prefixes and
forward through all affordable suffixes. Store the largest remaining
budget at each visited label. A larger budget covers all extensions
of a smaller one. Project away mode and deduplicate. The resulting
residual set contains every shift in the repeat budget. It may contain
additional residuals, so the subsequent graph must still check prices
and repeat counts.

| Repeat cap | Reverse labels | Meetings | Prefix recoveries | Suffix recoveries | Distinct residuals |
|---:|---:|---:|---:|---:|---:|
| 10 | 18,821,124 | 3,135 | 11,523 | 444,480 | 296,571 |
| 11 | 53,914,854 | 13,604 | 24,885 | 1,274,426 | 830,537 |
| 12 | 131,764,577 | 26,478 | 43,064 | 3,087,623 | 1,976,254 |

## Pricing the recovered graph

For each retained residual restore the previous assignment and mode,
starting with the forced opener. Include every valid first-return
transition between retained residuals. The [price checker](native_strict_prices.cpp)
finds 5,784,991 reachable vertices with 17,060,452 edges. Run a
zero-one shortest path search in both directions using the repeat
indicator on each edge. At a vertex with distances f and g, any prefix
using j repeats must have f ≤ j ≤ 12 − g. Making a separate state for
each such j gives 8,052,921 states with 16,798,976 edges.

At a nonempty prefix ending in Hanzi, n − j is odd because the first
cell is Hanzi. It is even at Kanji and at the source. This lets us
store two disjoint layers, alternating at each cell. Each move charges
13 data bits, a header on assignment or mode change and 12 bits on
assignment change. The first cell pays both. Keep the two independent
minimum prices at every state for middle and wide widths.

A plan with n − d mode runs needs at least that many headers.
Alternating modes give lower bounds 29n − 16d − 2 and 31n − 18d − 2,
respectively, even ignoring declarations. At 770 cells and d ≤ 12
these exceed 26-L and 40-L. No longer input fits. The [absolute
bound](NATIVE_ABSOLUTE.md) excludes shifted destinations below 11.

The [driver](native_strict_deeper.py) checks all 1,587 attainable
isolated length and repeat pairs through 769 cells. Through ten repeats
they agree with the earlier independent graph. A second sweep over
the [lead-two graph](NATIVE_STRICT_PEAK.md) finds 1,360 pairs, exactly
the same keys for d ≥ 9. The 30 price differences there all occur at
d = 12 and lengths of at least 709, beyond capacity at both widths.

Each shift needs at least eight repeats. With d ≤ 12 there is exactly
one shift in a shifted input. Extend both ends with ordinary cells as
in the [ten-repeat proof](NATIVE_STRICT_TEN.md). Taking the minimum of
M − 32n + 37d and W − 34n + 39d over the 4,753 resulting triples,
filtered by capacity at the respective widths, gives 893 and 899.
The two witnesses above show that both constants are sharp.

For the grid table, require the aligned price to exceed the preceding
capacity and fit the stated start, each at its own widths. Minimize
version, then price, then length. The lead-two and lead-three answers
agree for all three repeat limits. For an unrestricted length bound,
split off cases with d above the limit D. If x is one bit above the
preceding capacity then the [aligned price formula](NATIVE_STRICT_TEN.md)
implies n ≥ ceil((x + (a − 13)(D + 1) − 2)/a), where a is 41 for
middle and 43 for wide. Take the lesser of this floor and the first
surviving length with d ≤ D. If the floor is strictly larger than
the witnessed length then even a cheaper encoding at that length
must be covered by the sweep.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The first
command rebuilds both price tables. The second verifies the stored
digests and repeats all subsequent checks. The third checks six
additional reader builds.

    PYTHONPATH=.deps:. python3 -B native_strict_deeper.py
    PYTHONPATH=.deps:. python3 -B native_strict_deeper.py --replay
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --deeper
