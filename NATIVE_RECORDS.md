# Maximum area savings at all four correction levels

[All 160 starting points](out/native-records.csv) · [Images and inputs](out/native-examples.zip) · [Reproducible table](native_records.py)

In the declared native model, **no amount of reader lead can improve
these area or version records**. A reader lead counts how many more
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

## Two unrestricted bounds

Use prices before padding. X is the best aligned wide price. M and W
are canonical competing prices for the same sequence of choices at
middle and wide count widths. At these widths a compatible Byte
segment can always be replaced by its native spelling without extra
cost. Canonicalize and merge compatible segments. Formal repricing
ignores count overflow. No actual fit reaches its first overflowing
count. An improvement requires a shift, an interval from the first
departure through the first full return of both readers.

For every isolated shift the following sharp middle bound and
[wide bound](NATIVE_BIAS.md) hold at arbitrary lead.

    D = 5M − 2X ≥ 7,263
    E = 27W − 11X ≥ 39,204

The [coverage proof](NATIVE_FLAG.md) puts every shift with
D < 7,301 inside a graph with at most three queued characters.
Its [minimum](NATIVE_SCORE.md) is attained twice. For E the
[wide run](out/replay-native-bias-wide.txt) has disjoint cuts with
73,172,161 forward and 77,532,605 reverse labels. Its thresholds
sum to (636 + 816) × 4,671 = 173 × 39,204.

A stronger test applies to **any strict improvement** over the
best version or the price at that version from the lead-four tables.
Such a proposal requires D ≥ 7,301. Indeed the [carry argument](NATIVE_CARRY.md)
adds scores across shifts and intervening aligned intervals. Their
scores are nonnegative. The ends prevent merging competing segments
and pricing aligned pieces separately can only overestimate X.
If the total D were smaller, every shift would stay in the covered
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

    5m − 2k ≥ 7,301
    27y − 11k ≥ 39,204   for a wide destination.

The [independent inverse test](test_native_records.py) starts with the
capacity of each proposed destination, bounds X from above, subtracts
the unavoidable extra aligned width charges as appropriate and compares
with x. It agrees on all 3,120 smaller destinations and at every
one-bit boundary of the relaxation.

These floors apply to attempts to beat the attained versions.
A version at or above an attained one is always allowed.

| Proposed move | x | Bit floor for improvement | Capacity | Miss |
|---|---:|---:|---:|---:|
| 40-L → 25-L | 22,497 | 10,459 | 10,208 | 251 |
| 40-M → 26-M | 17,729 | 8,553 | 8,496 | 57 |
| 37-Q → 25-Q | 10,833 | 5,794 | 5,744 | 50 |
| 37-H → 26-H | 8,433 | 4,834 | 4,768 | 66 |
| 38-H → 27-H | 8,769 | 5,033 | 5,024 | 9 |
| 29-L → 19-L | 12,249 | 6,361 | 6,360 | 1 |

Of the 3,120 possible moves, 727 survive these necessary conditions.
For each level maximize 1 − ((17 + 4u)/(17 + 4v))² and v − u over
surviving moves to version u. Both ceilings match the witnesses.
The smallest attainable version is certified for **150 of 160**
starts, including every version from 28 on. Each remaining interval
spans one version. Where the version is proved, the smaller of the
strict-improvement floor and attained price gives a valid unrestricted
floor. This proves **59 bit minima**, including 3,705 bits at 23-H
from 30-H. At 40-L the floor is 10,459 and the witness uses
10,475 bits. All minima here are over eligible inputs with the
specified starting version and correction level.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The first
three commands establish the bounds used by the table. The first
two are large searches. The second rounds up to a multiple of 27.

    PYTHONPATH=.deps:. python3 -B native_flag.py 7301 623
    PYTHONPATH=.deps:. python3 -B native_bias.py --wide --target 39190 --left 636
    PYTHONPATH=.deps:. python3 -B native_run_floor.py
    PYTHONPATH=.deps:. python3 -B native_records.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_records

The [width transfer proof](NATIVE_TRANSFER.md) gives sufficient
cutoffs for the remaining high-start price gaps.
