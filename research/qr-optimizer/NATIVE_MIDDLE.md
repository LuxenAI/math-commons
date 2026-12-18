# Sharp declared prices for aligned versions 1 through 27

A [258-cell input](out/native-middle/L-26.txt) takes **10,212 bits**
when the two readers agree at every character boundary. Allowing a lead
of three gives **5,750 bits**. That shrinks the grid from 121 × 121 to
89 × 89, saving 45.90% of its area before the quiet zone.

Of the [108 version and level pairs](out/native-middle/prices.csv),
**50** allow a smaller version. The first reductions are 12-L, 14-M,
17-Q and 19-H. Every later starting version through 27 permits a
reduction at that level. The examples below simultaneously attain
the largest drop and greatest percentage area saving in this range.

| Cells and input | Aligned price | Declared price | Less area |
|---|---:|---:|---:|
| [258](out/native-middle/L-26.txt) | [26-L](out/native-middle/L-26-aligned.png) · 10,212 | [18-L](out/native-middle/L-26-best.png) · 5,750 | 45.90% |
| [209](out/native-middle/M-26.txt) | [26-M](out/native-middle/M-26-aligned.png) · 8,023 | [19-M](out/native-middle/M-26-best.png) · 4,815 | 40.93% |
| [156](out/native-middle/Q-26.txt) | [26-Q](out/native-middle/Q-26-aligned.png) · 5,748 | [20-Q](out/native-middle/Q-26-best.png) · 3,860 | 35.74% |
| [134](out/native-middle/H-27.txt) | [27-H](out/native-middle/H-27-aligned.png) · 4,982 | [22-H](out/native-middle/H-27-best.png) · 3,458 | 29.44% |

Use the [declared two-reader model](NATIVE_EXACT.md) on the 13,977
native cells admitting an aligned declaration. Both plans preserve the
Unicode text, raw C++ bytes and correction level. C++ can lead JS by up
to three completed scalars at any cell boundary. A partial UTF-8 scalar
is tracked separately. The inputs are synthetic. Other readers may
interpret the middle dot differently.

For each required aligned version and level, minimize the competing
unpadded price over **all** eligible inputs. Alignment itself is
allowed. The CSV gives the size and aligned price of one attaining
input, then the smallest destination version and sharp price at that
version. Together with [versions 28–40](NATIVE_CUT.md) this covers
all 160 thresholds. The [larger search](NATIVE_MIDDLE_FOUR.md)
extends the result to a lead of four.

## A sharp middle-width inequality

Price both plans at the widths of versions 10–26. Use X for the
minimum aligned price and Y for a competitor. Ignore count overflow
in the bound. Every fitting native plan has sufficient count width
by the 13-bit payload bound. A shift runs from the unique departure
from alignment to the next complete return. For one shift we obtain

    D = 43Y − 18X ≥ 62,129.

The [12-cell cycle](NATIVE_DOT.md) adds 516 to X and 216 to Y,
preserving D. To verify the additive constant, use the
[exact cut extraction](NATIVE_CUT.md) for all shifts with D below
64,000. The middle option in [the checker](native_cut.cpp) changes
both header prices in the [join calculation](NATIVE_WINDOWS.md).
An isolated Kanji costs 39, a Hanzi 43. Equal compatible aligned
runs save 26 or 30 bits at a join. On the shifted side the same
savings apply for equal modes and pages, with a 12-bit saving for
equal pages but different modes.

The projection has 33,117 states. The prefix excess cutoff 24,100
retains 6,625,104 exact labels including exits. The reverse cutoff
39,900 retains 9,149,965. Joining and extending both ways recovers
584 queue and prefix pairs, with 1,273 possible edges after the
opener. Every shift below the cutoff stays in this graph. Allow
arbitrary walks on it.

Add the normalized row of minimum aligned prices by last label and
the competitor's last page and mode as in the
[remainder proof](NATIVE_RESIDUE.md). The resulting graph has 1,289
states and 3,053 edges. The [driver](native_middle.py) verifies a
reverse potential h with zero at the terminal and

    h(i) ≤ 43 ΔY − 18 ΔX + h(j)

on each edge from i to j. Adding the opener cost 25 × 43 to its
successor's potential gives 62,129. This bound also holds outside
the graph by the 64,000 cutoff. A retained walk attains equality.

## From one shift to a price table

A shift begins on 15 and closes on 26. Neither end can merge with
the adjacent aligned pages 20, 29, 30 or the other end of a shift.
Thus Y adds across shifts and intervening aligned intervals. Pricing
those pieces independently can only overestimate X. A complete
aligned interval of independent aligned price T therefore contributes
at least 25T to the lower bound on D.

First exclude any shifted narrow plan of price z that fits version
9 or smaller and is no costlier than aligned at those widths.
Then X ≥ z. Repricing the competing plan at middle widths needs
at most three extra bits per segment, two for the header and one
for a possible lost page-29 Hanzi singleton discount. Each narrow
segment costs at least 25 bits. As z ≤ 1,856, this would imply

    D ≤ 25z + 129 floor(z/25) ≤ 55,946,

contradicting the shift floor. This excludes even a narrow tie.

For aligned versions v from 11 to 27 set x = capacity(v − 1) + 1.
Then X ≥ x, even for v = 27 where the displayed aligned price uses
wide widths. For every proposed answer y the checker confirms

    43(y − 1) − 18x < 64,000.

The largest left side is 63,662 at 13-L. All proposed destinations
here use middle widths. Any strictly cheaper shifted route must
therefore have exactly one shift. Its outside alignment costs
less than (64,000 − 62,129)/25 bits. Only zero or one outside run is
possible, with T in {0, 39, 43, 52, 56, 65, 69}.

For a single shift of independent prices A and B, a better solution
needs A + T ≥ x and B + T < y. It also needs

    18A ≤ 43(y − 1) − 62,129 < 18 × 11,101.

Track the exact A through 11,100 in increasing order, keeping the
least B per priced state. Every aligned increment is at least 13.
Discard an incomplete route only when its current D plus h reaches
64,000. The edge inequalities make this pruning safe. A second edge
scan verifies the retained minima. The 210,831 labels yield 2,080
terminal values of A. Minimizing B + T subject to A + T ≥ x and
comparing with x excludes every strict improvement. All winning
shifted examples need T = 0 and are recovered by backtracking.

Where alignment wins, the checker constructs exactly x bits. For
h = 10x modulo 13, use h alternating forced Hanzi runs with
(x − 30h)/13 total cells when h is positive. If h is zero use one
Kanji run. The examples have enough cells and the exact required
aligned version.

## Versions 1 through 10

For narrow aligned prices enumerate page sequences on 20, 29 and 30.
Kanji uses 20 and Hanzi uses 29 or 30. Every sequence can be forced
with the three cells 漢, 汉 and ·. Charge 13 per cell and 24 or 28
at each new run including the first. Discount a singleton on 29 by
one bit for Byte mode, restoring that bit on continuation. The
corresponding middle charges are 26 and 30 without discounts.

For each exact narrow price through 1,900, last page and pending
discount, keep the minimum middle price. Versions 1–9 take the first
attainable narrow price above the preceding capacity, starting at
one bit for version 1. Version 10 takes the least middle price over
narrow prices above version 9 capacity. Indeed any optimal middle
page sequence on a qualifying input must itself exceed the narrow
threshold when repriced. The three forced examples make this
relaxation attainable. Narrow charges never exceed middle charges,
so the cutoff covers every better solution. The resulting version
10 prices are 1,859, 1,460, 1,061 and 806 bits in L, M, Q, H order.
Any cheaper shifted middle route would violate the shift inequality
using X ≥ capacity(9) + 1.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The two main
hash tables together use 384 MiB.

    PYTHONPATH=.deps:. python3 -B native_middle.py

The [replay](out/replay-native-middle.txt) checks all 108 examples
against the unrestricted fixed-input solver in all three width bands
and verifies the eight highlighted PNGs with both pinned readers.
The sharp price claim across different inputs retains the lead limit.
