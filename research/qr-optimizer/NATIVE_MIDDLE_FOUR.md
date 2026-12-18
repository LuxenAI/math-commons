# Sharp prices through version 27 with a four-character lead

All [108 version and level prices](out/native-middle/prices.csv)
remain sharp when C++ can complete **four** characters ahead of JS.
The [258-cell input](out/native-middle/L-26.txt) still attains the
largest relative saving in this range, shrinking 26-L to 18-L.
Together with [versions 28–40](NATIVE_CUT_FOUR.md), this covers all
160 starting thresholds.

Use the [same two-reader model](NATIVE_MIDDLE.md) on the 13,977
native cells admitting aligned declarations. Both plans preserve the
text, raw C++ bytes and level, and both require ECIs. Price the best
aligned reading X and the competitor Y at middle widths. For a
single shift let D = 43Y − 18X.

## Extract all cheap shifts

Run the [four-character cut closure](NATIVE_CUT_FOUR.md) with the
middle header charges for **both** plans. The [checker](native_cut_four.cpp)
uses the same projected prefix potential and exact cuts. The minimum
projected terminal score is 3,775. With prefix cutoff 25,460 and reverse
cutoff 38,203 the two windows retain 132,913,234 interior prefix labels
and 165,416,217 suffix labels. The closures contain 413 queue and
prefix pairs, with maximum completed lead three. Thus every shift
reaching lead four requires D ≥ 63,663.

The [independent repricing](NATIVE_CUT_FOUR.md#checking-the-retained-queues)
uses 895 priced states and gives a minimum of 62,129. All 413 pairs
occur on complete shifts below the cutoff. The smallest possible
single-shift score therefore remains exactly 62,129 at lead four.

To fit the new score range use 2²⁴ home groups with 18 prefix or
22 suffix slots per group. A slot contains 40 explicit key bits,
16 price bits, seven displacement bits and one active bit. Store
the exact score plus 16,384. Check the range at each insertion,
with no division or rounding.

The finite projected prefix values h range from −1,605 to 18,005.
Each stored prefix costs at least its own h and less than h + 25,460.
The projected reverse allowances H range from −2,895 to 16,930.
For any retained suffix S, the projected prefix attaining H can
continue along the projection of S to a terminal. By the potential
inequalities and the join formula,

    3,775 ≤ D(S) + H < 38,203.

The empty suffix also satisfies this bound. Hence every retained score
lies between −13,155 and 43,464. Adding the offset fits a nonzero
16-bit value. The two packed tables total 5,120 MiB.

## Transfer to complete symbols

Every cheaper shift stays at lead three, with D ≥ 62,129 by the
[three-character proof](NATIVE_MIDDLE.md). More expensive shifts
satisfy that inequality directly. The competing declarations at the
two ends of each shift cannot merge with adjacent aligned stretches
or another shift. Pricing pieces independently can only overestimate
X, and aligned stretches contribute nonnegative D. Thus every input
containing a shift has D ≥ 62,129.

At versions 1–9, any shifted plan fitting there at no higher cost
than alignment would have D ≤ 55,946 after repricing as in the
three-character proof. This is impossible. The same argument excludes
any narrow fit from a higher aligned version.

For each aligned version v from 10 to 27 put x = capacity(v − 1) + 1.
Then X ≥ x, since at v = 10 the previous version uses no costlier
narrow widths. For the recorded sharp price y a cheaper competing
plan needs D ≤ 43(y − 1) − 18x. The [driver](native_middle_four.py)
checks all 72 such budgets. The largest is 63,662 at 13-L. Every
shift in a strict improvement must therefore stay at lead three.
The previous sharp exclusions and examples apply unchanged.

## Replay

Run with the [pinned setup](CORE_ORDER.md#replay), C++17 and about
six GiB of available memory. The first command regenerates the
price table and checks the examples. The second verifies the lead
extension and [records the counts](out/replay-native-middle-four.txt).

    PYTHONPATH=.deps:. python3 -B native_middle.py
    PYTHONPATH=.deps:. python3 -B native_middle_four.py
