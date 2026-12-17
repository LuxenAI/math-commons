# Which cheap QR shifts can actually save a version?

The two lowest-scoring walks make the middle-width encoding **28 bits
longer**. The first bit saving comes at score **7,270**. It saves 58
bits but leaves 11-L unchanged. Saving a whole version first becomes
possible at **7,280** at L and Q and **7,287** at M and H.

These statements apply to the [629-pair graph](native_cover.txt) and
hence to [completed lead up to four](NATIVE_CUT_FOUR.md). They extend
to larger leads only where a separate [coverage proof](NATIVE_COVER.md)
checks the required cutoff. Fix the [13,977-cell declared model](NATIVE_CARRY.md),
Unicode text, C++ bytes and correction level. Each example uses the
two pinned readers. Java controls can change the middle dot.

Use X for the minimum aligned price at wide widths, M at middle
widths and Y for the competing middle-width price. The score is
**D = 5Y − 2X**. For version reductions here the destination uses
middle widths, versions 10–26. The actual aligned symbol may use
either middle or wide widths. Grid comparisons use the actual widths.

| Input | Score | Aligned | Shifted |
|---|---:|---:|---:|
| [83 cells A](out/native-score/equal-a.txt) | 7,263 | [11-L · 2,437](out/native-score/equal-a-aligned.png) | [11-L · 2,465](out/native-score/equal-a-shifted.png) |
| [83 cells B](out/native-score/equal-b.txt) | 7,263 | [11-L · 2,437](out/native-score/equal-b-aligned.png) | [11-L · 2,465](out/native-score/equal-b-shifted.png) |
| [86 cells](out/native-score/bits.txt) | 7,270 | [11-L · 2,588](out/native-score/bits-aligned.png) | [11-L · 2,530](out/native-score/bits-shifted.png) |
| [86 cells](out/native-score/L.txt) | 7,280 | [12-L · 2,644](out/native-score/L-aligned.png) | [11-L · 2,556](out/native-score/L-shifted.png) |
| [Same 86 at Q](out/native-score/Q.txt) | 7,280 | [17-Q · 2,644](out/native-score/Q-aligned.png) | [16-Q · 2,556](out/native-score/Q-shifted.png) |
| [87 cells](out/native-score/M.txt) | 7,287 | [14-M · 2,803](out/native-score/M-aligned.png) | [13-M · 2,625](out/native-score/M-shifted.png) |
| [Same 87 at H](out/native-score/H.txt) | 7,287 | [20-H · 2,803](out/native-score/H-aligned.png) | [19-H · 2,625](out/native-score/H-shifted.png) |
| [279 cells](out/native-score/wide-L.txt) | 7,287 | [27-L · 11,559](out/native-score/wide-L-aligned.png) | [19-L · 6,081](out/native-score/wide-L-shifted.png) |

## Two walks and a single repeat

Build the [priced graph](NATIVE_RESIDUE.md) with 1,398 vertices and
3,310 edges. Use canonical native charges, merging compatible pieces.
Count labelled paths with their cell, assignment and mode choices.
A terminal ends the first full return. For a prefix ending at u add
its score to the least remaining score h(u). This sum never decreases
along edges, by the verified shortest-distance inequalities.

Following only edges with unchanged sum from the opener gives exactly
two complete paths and no reachable cycle. Both have 83 cells and
X = 2,531. They differ at positions 47, 50 and 53. The same two paths
also minimize the separate wide score 27Ywide − 11X on this graph,
giving 41,360 at Ywide = 2,563. This wide result uses its own lead
restriction.

Now keep sums strictly below 7,301. Stop at a terminal or the first
repeated pair of vertex and sum. The [checker](native_score.py)
obtains 51 terminal paths and just **one** first-repeat path. The
latter returns after 12 steps to its state at cell 28. Its cycle
is a rotation of [the 12-cell turn](NATIVE_DOT.md). Deleting it
preserves the state and score and shortens any path containing it.
Repeat deletion leaves a terminal path among the 51. Reversing a
deletion requires the specific 28-cell prefix, which occurs in only
two of those paths. Both accept arbitrary repetitions because the
cycle restores all pricing and queue information. Thus the complete
formal list consists of 49 isolated walks and two families.

| Score | Cells | X | M | Y |
|---|---:|---:|---:|---:|
| 7,287 | 87 + 12t | 2,919 + 540t | 2,803 + 516t | 2,625 + 216t |
| 7,300 | 84 + 12t | 2,760 + 540t | 2,652 + 516t | 2,564 + 216t |

Here t is a nonnegative integer under formal pricing. Both families
permit t through 38 under X ≤ 23,648, the 40-L ceiling. A separate
walk enumeration through that X limit reproduces the same 127 paths
and [86 price triples](out/native-score/prices.csv).

## Passing to complete inputs

A strict improvement requires a shift. Shift endpoints on 15 and 26
cannot merge with adjoining aligned pieces or each other. Joining
independently aligned pieces can only decrease X. Scores therefore
add as lower bounds. Two shifts already cost at least 14,526. Any
nonempty preceding or following aligned stretch costs at least 113
score units. Indeed, with r runs in its best middle spelling, its
middle cost T is at least 39r. Its wide optimum is at most T + 2r.
Its contribution is at least 3T − 4r ≥ 113r. Even one such stretch
raises 7,263 above the cutoff. Hence a saving below 7,301 uses a
single shift occupying the entire symbol.

For an aligned start through version 26, X ≤ 41M/39, so the wide
ceiling still covers all aligned fits. For a wide start it is the
ordinary capacity bound. Every enumerated price exceeds the most
a narrow fit could cost after [middle repricing](NATIVE_MIDDLE.md).
Checking capacities gives the table minima. If the aligned start
itself must be wide, the floor is 7,287 for **all four** levels.

For 30-H one needs X ≥ 5,609. At 3,704 competing bits the score could
reach 7,302, but parity then requires X ≥ 5,610, giving at most 7,300.
A cheaper price gives a lower budget still. No narrow fit is possible
because at least ceil(5,609/45) cells cost 13 bits apiece. The table
contains no improvement and includes a 147-cell witness at X = 5,619,
Y = 3,705, hence 23-H. See the [full example archive](out/native-examples.zip).

## Replay

With the [pinned setup](CORE_ORDER.md#replay) run

    PYTHONPATH=.deps:. python3 -B native_score.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_score

The replay checks all 16 images with both pinned readers. The
two 83-cell pairs intentionally show more expensive shifted routes.
