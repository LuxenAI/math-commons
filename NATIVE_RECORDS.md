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

For every such improvement the [moving cut](NATIVE_BIAS.md) gives

    5M − 2X ≥ 7,055
    27W − 11X ≥ 39,204.

For the first inequality the [middle run](out/replay-native-bias.txt)
splits the scaled score at 616 and 795 units of 4,440. Its total
threshold is 6,264,840, or 888 times 7,055. Long crossing fingerprints
must be disjoint. Among 111,499,388 forward and 135,731,612 reverse
labels there were three short comparisons. Using the exact pending
prefix, queued scalars, carried flags and boundary prices, the least
joined score was 6,455,760, above the threshold.
The [wide run](out/replay-native-bias-wide.txt) has disjoint cuts
with 73,172,161 forward and 77,532,605 reverse labels. Its thresholds
sum to (636 + 816) × 4,671 = 173 × 39,204. A hash collision could
fail a disjointness test but cannot hide an actual common residual.
The [carry argument](NATIVE_CARRY.md) adds the bounds across shifts.
The ends preclude savings from merging competing segments. Pricing
aligned pieces separately can only overestimate X.

## Counting declarations without a lead limit

Every shift contains at least **24 ECI runs**. Use all 167,895 local
rules including the middle dot and the 15 matched continuations.
Charge the opener one, then charge one exactly when the assignment
changes. On a reverse path charge only changes internal to the suffix.
Dropping the possible change between the two pieces is conservative.

The [independent heap search](native_unbounded.py) closes every
forward label of price below 12 and records its outgoing crossings.
It checks that no terminal has been reached. There are 227,914 labels
and 272,253 distinct crossing residuals. The reverse search below 12
gives 1,730,195 labels. No crossing residual occurs among them. If a
complete path cost at most 23, the first position whose forward label
is absent would be a crossing of price at least 12. The remaining
suffix would have price at most 11. That would give a common residual.
The largest queues observed were 12 and 20 respectively. Neither
queue length was imposed as a cap.

## From a bit floor to a grid

For aligned start v at a given level write x = capacity(v − 1) + 1.
The [narrow proof](NATIVE_FAST.md) settles versions 1–9 and rules
out a shifted improvement into them. For v ≥ 10 we have X ≥ x.
For v ≤ 27 even the aligned middle price is at least x. At v = 10
this follows by repricing a hypothetical middle fit at narrow widths.

Let y be a proposed shifted bit count at the destination widths. For
a middle destination put m = y. For a wide destination put m = y − 48.
In both cases M ≤ m because all 24 competing assignment runs require
a segment, each two bits cheaper at middle widths. At middle widths
each declaration and first header cost at least 26 bits together.
For n cells we have

    67 ≤ n ≤ floor((m − 26 × 24)/13).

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

    5m − 2k ≥ 7,055
    27y − 11k ≥ 39,204   for a wide destination.

The [independent inverse test](test_native_records.py) starts with the
capacity of each proposed destination, bounds X from above, subtracts
the unavoidable extra aligned width charges as appropriate and compares
with x. It agrees on all 3,120 smaller destinations and at every
one-bit boundary of the relaxation.

| Proposed move | x | Shifted bits needed at least | Capacity | Miss |
|---|---:|---:|---:|---:|
| 40-L → 25-L | 22,497 | 10,411 | 10,208 | 203 |
| 40-M → 26-M | 17,729 | 8,503 | 8,496 | 7 |
| 37-Q → 25-Q | 10,833 | 5,745 | 5,744 | 1 |
| 37-H → 26-H | 8,433 | 4,785 | 4,768 | 17 |
| 38-H → 27-H | 8,769 | 5,025 | 5,024 | 1 |

Of the 3,120 possible moves, 734 survive these necessary conditions.
For each level maximize 1 − ((17 + 4u)/(17 + 4v))² and v − u over
surviving moves to version u. Both ceilings match the witnesses.
The smallest attainable version is certified for **143 of 160**
starts. Each remaining interval spans one version. Where the version
is proved, compare the shifted floor to the [lead-four minimum](NATIVE_CUT_FOUR.md)
and its [middle counterpart](NATIVE_MIDDLE_FOUR.md). Every aligned
competitor is already included in those minima. Taking the lesser
price gives a valid unrestricted floor. **58 bit minima** are exact
by this test. At 40-L the floor is 10,411 and the witness uses
10,475 bits. All minima here are over eligible inputs with the
specified starting version and correction level.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. Run both
large checks first. The table script applies their two bounds and
independently runs the declaration proof.

    PYTHONPATH=.deps:. python3 -B native_bias.py --target 7055 --left 616 --joins
    PYTHONPATH=.deps:. python3 -B native_bias.py --wide --target 39190 --left 636
    PYTHONPATH=.deps:. python3 -B native_records.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_records

The second command rounds its score up to the next multiple of 27.
For smaller checks see the [threshold audits](NATIVE_BIAS.md) and
[the two-flag variant](NATIVE_FLAG.md).
