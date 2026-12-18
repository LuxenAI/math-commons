# Local sharp prices around strict four-character paths

The [twelve examples](native_strict_five.py) lie in one explicit graph
of strict reader shifts. Within that graph the eleven bit prices below
are optimal. **39-L → 34-L also requires at least 535 cells** there.
The graph admits arbitrary walk lengths, repeated shifts and aligned
stretches. It covers a selected family of paths at completed lead at
most four. Other paths, even with the same lead limit, remain open.

| Aligned start | Smallest version | Minimum competing bits | Cells attaining that price |
|---|---|---:|---:|
| 33-L | 29-L | 12,994 | 398 |
| 34-L | 30-L | 13,679 | 423 |
| 35-L | 31-L | 14,386 | 446 |
| 36-L | 32-L | 15,066 | 466 |
| 37-L | 33-L | 15,826 | 494 |
| 38-L | 34-L | 16,620 | 520 |
| 39-L | 34-L | 17,424 | 544 |
| 40-L | 35-L | 18,069 | 565 |
| 38-M | 34-M | 13,207 | 407 |
| 39-M | 35-M | 13,865 | 429 |
| 40-M | 36-M | 14,544 | 448 |

## Defining the search region

Use the [strict native contract](NATIVE_STRICT.md), fixing text, two
raw bytes per cell and correction level. Both plans declare ECIs. A
residual holds the unfinished UTF-8 prefix and the queue of completed
C++ scalars still to be matched by JS. Take all 167,358 strict local
transitions, including the empty-queue matches. Allow at most four
queued scalars, or three with a pending prefix.

The [anchor list](native_strict_anchors.txt) specifies 171 residuals.
Each row gives the prefix ID from [the transition generator](native_limit.py)
and the queued Unicode scalar values in order. Include every rotation
of a queue with empty prefix. This gives 479 anchors. For discovery
these came from three intermediate paths found by expanding six cells
in each direction around the [earlier tuned examples](NATIVE_TUNED.md).
The list itself completely specifies the seeds for replay.

From any anchor, expand through at most nine cells forward and through
at most nine cells backward. The two sets have 477,866 and 386,446
residuals. Keep their intersection of 3,902 residuals. The two
anchors used to admit a residual may differ. Then add all residuals
on the twelve [witness paths](native_strict_five.txt). Each path
specifies a string, its raw bytes and a one-byte assignment for each
cell. The checker reconstructs each residual from the opener using
the listed modes and assignments. This adds 70 residuals for 3,972
in total. Include *every* local transition between admitted states,
even between states contributed by different witnesses. A shift
starts on 15, leaving ±, and must stay in this set through the first
empty return. Discard unreachable states and states that cannot
finish. With a separate opening vertex there are 3,760 vertices and
10,731 labelled edges. The [replay](native_strict_nearby.py) checks
every cell of each supplied path against this graph.

## Pricing the entire stream

The [unrestricted strict bound](NATIVE_STRICT.md) excludes reductions
of seven or more versions. All destinations from these starts
therefore use wide widths. As in the [lead-two proof](NATIVE_STRICT_PEAK.md),
the aligned price X charges 13 per cell and a header plus declaration
per native mode run. The competing price Y charges 13 per cell,
a header on each assignment or mode change, and a declaration on
each assignment change. The first cell opens both. Headers cost 16
for Kanji and 20 for Hanzi. The allowed Byte alternatives cannot
improve these wide prices.

Add the preceding assignment and mode to the state. Before and after
a shift, aligned stretches need only the previous mode, with standard
assignments 20 and 29. A new shift may start immediately after a
return. Charge X across joins, including when the same aligned mode
continues. At least one shift is necessary for any improvement. The
result has 10,736 price states and 31,077 edges.

## A length penalty proves the shorter example sharp

For n cells set T = Y + cn. Use (c,b) = (0,23) for minimum bits
and (20,38) for the shorter example. The 36-cell period costs
1,488 aligned and 1,104 shifted, hence

    31(1,104 + 36c) = 1,488b

for either choice. The checker finds an integer potential f bounded
above by zero at each accepting state, then verifies on every edge
from i to j with increments x,y that

    f(i) ≤ 31(y + c) − bx + f(j).

Summation makes f(i) a lower bound on the remaining 31T − bX.
The two source values are 42,484 and 52,022. For a start v require
X ≥ capacity(v − 1, level) + 1. Search in increasing T through one unit
below the candidate minimum. Discard a prefix only if the potential
excludes the remaining budget or a prefix at the identical state
already has no greater T and at least as much X. Both tests preserve
every possible improvement. The finite search finds no accepting
label meeting both bounds.

At 39-L this gives Y + 20n ≥ 28,199. A 34-L symbol has 17,528 bits,
so 533 cells or fewer would give at most 28,188. For 534 cells
use the aligned cost formula

    X = 13 × 534 + 30r + 2δ,

where r is the number of mode runs and δ counts Hanzi runs minus
Kanji runs. Since the modes alternate, δ is zero at even r and ±1
at odd r. With 489 runs even the larger cost is 21,614 bits, within
38-L. The next possible aligned price is **21,642** at 490 runs.
Repeating the search with this threshold excludes Y + 20n ≤ 28,208,
the maximum affordable at 534 cells. This eliminates the last
shorter candidate.

The shorter example attains 28,199 with 17,499 bits in 535 cells.
This also proves its price minimum at that length within the graph.
The minimum-price example over all lengths uses nine more cells
and 75 fewer bits.

Use the [pinned dependencies](CORE_ORDER.md#replay). The
[log](out/replay-native-strict-nearby.txt) includes the number of
labels checked for each rejection.

    PYTHONPATH=.deps:. python3 -Bu native_strict_nearby.py
