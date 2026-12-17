# Exact grid and bit minima at all 160 starts

[All 160 starting points](out/native-records.csv) · [Images and inputs](out/native-examples.zip) · [Reproducible table](native_records.py)

For every starting version and correction level in the declared
native model the **minimum grid and the minimum bit count at that
grid** are now proved without limiting reader lead. Among all inputs
that need the starting version when aligned, first choose the smallest
competing version and then the smallest price there. A reader lead counts how many more
Unicode characters the C++ reader has completed than JavaScript at a
cell boundary. The four records are attainable with a lead of three.

| Level | Aligned → competing | Grid sides | Modules saved | Area saved | Largest version drop |
|---|---:|---:|---:|---:|---:|
| L | [39](out/native-boundary/L-39-aligned.png) → [25](out/native-boundary/L-39-best.png) | 173 → 117 | 16,240 | 54.26% | 14 |
| M | [38](out/native-cut/M-38-aligned.png) → [25](out/native-cut/M-38-best.png) | 169 → 117 | 14,872 | 52.07% | 13 |
| Q | [38](out/native-short/Q-loop-aligned.png) → [26](out/native-short/Q-loop-best.png) | 169 → 121 | 13,920 | 48.74% | 12 |
| H | [39](out/native-short/H-loop-aligned.png) → [28](out/native-short/H-loop-best.png) | 173 → 129 | 13,288 | 44.40% | 11 |

## What is fixed

Take a nonempty string of the [13,977 shared native cells with aligned
spellings](NATIVE_EXACT.md). A cell fixes a Unicode scalar and two
raw C++ bytes. Use one QR Model 2 symbol. Both plans require ECI,
the same correction level, the same decoded Unicode text in both
readers and identical C++ bytes. In the aligned plan the readers
agree after every cell. In the competing plan final agreement suffices.
The pinned readers are zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0.
Both Java controls change the middle dot on these examples. The
examples are synthetic. Area excludes the quiet zone. No claim of
priority or optimality over general QR input is implied.

## Three unrestricted bounds

Use prices before padding. X is the best aligned wide price. M and W
are canonical competing prices for the same sequence of choices at
middle and wide count widths. At these widths a compatible Byte
segment can always be replaced by its native spelling without extra
cost. Canonicalize and merge compatible segments. Formal repricing
ignores count overflow. No actual fit reaches its first overflowing
count. An improvement requires a shift, an interval from the first
departure through the first full return of both readers.

For every isolated shift the following bounds are sharp at any lead.

    D = 5M − 2X ≥ 7,263
    E = 27W − 11X ≥ 41,360
    A = 43M − 18Xmid ≥ 62,129

Here Xmid is the aligned price at middle widths.
The [coverage proofs](NATIVE_FLAG.md) put every shift with D < 7,482,
E < 42,113 or A < 63,663 inside a graph with at most three queued characters.
The same [two walks](NATIVE_SCORE.md) attain the D and E score minima.

A stronger test applies to **any strict improvement** over the
best version or the price at that version from the lead-four tables.
Such a proposal requires D ≥ 7,482, E ≥ 42,113 and A ≥ 63,663. Indeed the
[carry argument](NATIVE_CARRY.md) adds scores across shifts and
intervening aligned intervals. Their scores are nonnegative. The
ends prevent merging competing segments and pricing aligned pieces
separately can only overestimate X. If any score were smaller
than its respective cutoff, every shift would stay in the covered
graph. The whole plan would be among those already optimized for
[low starts](NATIVE_MIDDLE_FOUR.md) and [high starts](NATIVE_CUT_FOUR.md).

## Counting declarations without a lead limit

Each shift needs [at least 31 ECI declarations and 32 data segments](NATIVE_RUN_FLOOR.md).
The forced ending 比亥 switches mode on assignment 26. The opener
and closer require two separate Hanzi segments, adding four header
bits each over the Kanji charge. Thus the overhead at middle widths
is at least 12 × 31 + 14 × 32 + 8 = 828 bits. The [absolute price
proof](NATIVE_ABSOLUTE.md) also rules out all narrow destinations.

## From a bit floor to a grid

For aligned start v at a given level write x = capacity(v − 1) + 1.
The [narrow proof](NATIVE_FAST.md) settles versions 1–9 and rules
out a shifted improvement into them. For v ≥ 10 we have X ≥ x.
For v ≤ 27 even the aligned middle price is at least x. At v = 10
this follows by repricing a hypothetical middle fit at narrow widths.

Let y be the canonical unpadded price of a proposed strict
improvement at the destination widths. For a middle destination
put m = y. For a wide destination put m = y − 64. In both cases
M ≤ m because at least 32 headers each drop two bits on repricing
from wide to middle. For n cells we have

    67 ≤ n ≤ floor((m − 828)/13).

The [minimum length proof](NATIVE_MINIMUM.md) gives the left inequality.
Prices X, M and W have the parity of n. At wide widths X and W
are both congruent to n modulo four because 13 ≡ 1 and all headers
and ECI charges are multiples of four. Use the largest eligible n
and round x up to the smallest compatible k. When the start is at
most 27 use parity throughout. Otherwise, for a wide destination,
use the stronger congruence.

For v ≤ 27 consider the wide aligned optimum priced at middle widths.
With r segments it costs at most 13n + 30r and at least k. Thus
r ≥ max(1, ceil((k − 13n)/30)). The wide price is at least k + 2r.
Replace k by k + 2r, using this lower bound on r. Reject r > n. Larger n can
only relax these tests. Always reject k > 45n. Finally require

    5m − 2k ≥ 7,482
    27y − 11k ≥ 42,113   for a wide destination.

The [independent inverse test](test_native_records.py) starts with the
capacity of each proposed destination, bounds X from above, subtracts
the unavoidable extra aligned width charges as appropriate and compares
with x. It agrees on all 3,120 smaller destinations and at every
one-bit boundary of the relaxation.

These floors apply to attempts to beat the attained versions.
A version at or above an attained one is always allowed.

| Proposed move | x | Bit floor for improvement | Capacity | Miss |
|---|---:|---:|---:|---:|
| 40-L → 25-L | 22,497 | 10,496 | 10,208 | 288 |
| 40-M → 26-M | 17,729 | 8,589 | 8,496 | 93 |
| 37-Q → 25-Q | 10,833 | 5,830 | 5,744 | 86 |
| 37-H → 26-H | 8,433 | 4,870 | 4,768 | 102 |
| 38-H → 27-H | 8,769 | 5,133 | 5,024 | 109 |
| 29-L → 19-L | 12,249 | 6,397 | 6,360 | 37 |

## Settling all 160 minimum versions

The first two scores leave 718 smaller destinations out of 3,120.
Apply the third score A to attempts at a middle destination. For
starts through version 27 we have Xmid ≥ x. Thus A ≤ 43y − 18x.
Even at one bit below the best known price the largest possible
score is 63,662. This is one below the strict cutoff. Including
the [narrow argument](NATIVE_BANDS.md), all 108 minimum versions
and prices through 27 are proved.

For starts 28–40 write r for the number of aligned segments and
use the [shift overhead proof](NATIVE_TRANSFER.md). It gives

    Xmid = X − 2r
    r ≤ floor((M + 8X − 18 − 1,355) / 373)
    A = 43M − 18X + 36r.

A middle destination cannot cost more than the capacity of version
26 at its level. Scan the remaining budgets through this limit.
At each budget maximize the upper bound on A using the [four
trials](native_transfer.py). The [independent check](test_native_records.py)
scans every integer X from x to 23,648 instead. For each X it uses
the largest M of the same parity within budget, since both the
bound on r and the score are nondecreasing in M. Both methods give
the same exclusions.

For prices with A bounded strictly below 63,663 + 975 we can
[isolate the shift](NATIVE_TRANSFER_COUNTS.md). An improvement
requires a shift outside the covered graph, costing at least 63,663.
Even one aligned cell outside costs at least 25 × 39 = 975 more.
Another shift costs at least 62,129. The whole input must therefore
be a single shift with Hanzi at both ends. This replaces 18 in the
bound on r by 30. Under the earlier cutoff D ≥ 7,301,
this raised the 39-M floor from 8,204 to 8,205. The [separate count check](out/replay-native-transfer-counts.txt)
finds the same exclusion.

This leaves **717** possible smaller destinations. For each of the
160 starts, the lowest surviving version equals the attained one.
The best area and version reductions at each correction level
therefore follow by comparing the table rows.

## All 160 prices and an exact overflow

The [independent arithmetic](NATIVE_TRANSFER.md) gives D ≤ 7,451
for a cheaper middle-width proposal from a wide start. This is
strictly below 7,482. A cheaper wide proposal has E ≤ 42,112.
Thus all 45 middle and seven wide prices at high starts are exact.
Together with the 108 earlier results, [all 160 prices](out/native-records.csv)
are optimal. At 39-L the minimum is 10,124 bits at 25-L. At 39-M
it is 8,206 bits at 26-M. The [winning input count](NATIVE_TIES.md)
is exact at unrestricted lead in 98 of the 102 reductions.

The 40-L minimum is 10,475 bits at 26-L. Impose the additional
constraint X = 22,497, exactly one bit above the capacity of 39-L.
The [525-cell example](out/native-cut/prices.csv) reaches 10,497.
A cheaper middle fit must have odd price at most 10,495 since X is
odd. Then D ≤ 5 × 10,495 − 2 × 22,497 = 7,481. The cutoff puts
every shift of that proposal inside the [earlier search](NATIVE_CUT.md).
It follows that **10,497 is exact** even with unlimited lead.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The first
three commands are large searches. Reproduce the [lead-four
tables for low](NATIVE_MIDDLE_FOUR.md) and [high](NATIVE_CUT_FOUR.md)
starts for the input prices. The last command checks the generated
selector as well as the arithmetic.

    PYTHONPATH=.deps:. python3 -B native_flag.py 7482 638
    PYTHONPATH=.deps:. python3 -B native_flag.py --wide 42113 672
    PYTHONPATH=.deps:. python3 -B native_flag.py --both 63663 646
    PYTHONPATH=.deps:. python3 -B native_transfer_runs.py
    PYTHONPATH=.deps:. python3 -B native_run_floor.py
    PYTHONPATH=.deps:. python3 -B native_records.py
    PYTHONPATH=.deps:. python3 -B native_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_records
