# An unrestricted test for QR versions 1 through 27

Use the [aligned native model](NATIVE_MIDDLE.md) on the 13,977
cells admitting aligned declarations. In each pair the Unicode text,
two raw C++ bytes per cell, correction level and ECI requirement
stay fixed. The competing plan can complete any number of characters
ahead of the other reader. Price the aligned optimum X and competitor
Y at the count widths of versions 10–26. For a single shift set

    D = 43Y − 18X.

The [completed search](NATIVE_FLAG.md#exact-unrestricted-middle-score)
proves that every shift with D < 63,663 stays in the proposed graph
at any lead. The minimum D is **62,129**. Here D denotes the score
called A in the [combined proof](NATIVE_RECORDS.md). The [arithmetic
replay](native_bands.py) checks two strict cutoffs. At **62,823**
it suffices to establish every minimum destination version for the
108 starting version and correction level pairs through version 27.
At **63,663** it suffices to establish all their exact bit minima.

## What a successful coverage test proves

Use the [same 629 proposed residuals](native_cover.txt) as in the
[unrestricted coverage argument](NATIVE_COVER.md). Each stores at most
three completed characters. At middle widths on both sides the
proposed graph has 1,398 priced states and 3,310 edges. Exact shortest
distances from the opener and to the terminal give a minimum D of
62,129. Verify all edge inequalities and count each residual where
the sum of distances and opener price is strictly below the cutoff.

For the unrestricted search, the [integer certificate](native_carry_middle.txt)
uses a = 2,664 and b = 6,364. Thus bY − aX = 148D. The [moving
cut](NATIVE_BIAS.md) uses [8,747 nonzero weights](native_bias_middle.txt)
with divisor 860. Floor after summing and clip the adjustment to
±255b. This change in clip preserves the reverse monotonicity
argument. Use the exact right threshold so the sum of the two
scaled thresholds equals 148 times the cutoff. The
[checker](native_carry.cpp) tracks both reader flags, each side's
boundary label and whether the path left the proposed graph.
It rejects any cheaper overlap that left this graph. There is no
limit on the completed lead in this check.

Consequently every shift below a successful cutoff stays at a
lead of at most three. For either cutoff this also proves the
unrestricted shift floor of 62,129. On aligned intervals the score
is nonnegative. Competing segments cannot merge at the ends of a
shift, and pricing aligned pieces separately can only overestimate X.
Thus any complete improvement below the cutoff requires every
constituent shift to fall below it too. The earlier [three-character
result](NATIVE_MIDDLE.md) covers the entire proposed improvement.

## Version and bit thresholds

The [small-symbol proof](NATIVE_FAST.md) already excludes any
shifted tie or improvement fitting versions 1–9. Equivalently,
repricing a putative narrow improvement at middle widths gives
a score at most 25 × 1,856 + 129 × floor(1,856/25) = 55,946.
Versions 1–9 therefore keep their aligned minima. The four version
10 starts cannot improve their version.

For starts v = 10 through 27 let x equal the capacity of v − 1
at the same correction level plus one. Then X ≥ x. For v = 10
this holds because middle widths cost at least the narrow price,
and for v = 27 the preceding capacity uses middle widths. Let y
denote the [earlier table's price](out/native-middle/prices.csv)
and u its best version. A cheaper proposal must fit some version
no greater than u. For u ≥ 11 a strict version improvement requires
at most t = min(y − 1, capacity(u − 1)) bits. For an improvement
in bits alone at any u ≥ 10 use t = y − 1. All surviving proposals
use middle widths, with score at most 43t − 18x.

| Test | Comparisons | Maximum score | Start |
|---|---:|---:|---|
| Smaller version | 68 | 62,822 | 22-Q |
| Fewer bits | 72 | 63,662 | 13-L |

## Checks and replay

To discover the adjustment, run unadjusted searches at 445 and 535.
Collect the last 35 units on each side and solve the same linear
program as for the [earlier split](NATIVE_BIAS.md). The exact
inequalities suffice for verification. At 500 and 605 the clip
of 255 retains 558,474 reverse labels, down from 719,069 at a clip
of 100. The forward count falls from 2,459,771 to 2,459,710.

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The
[small-cut audit](native_bands_audit.py) checks 1,007,310 actual
queue updates and reproduces both small searches using a Python
heap and complete crossing residuals. At a cutoff of 27,500 it
visits 5,461 forward and 896 reverse labels. The second command
also runs the full coverage code at a small cutoff.

    PYTHONPATH=.deps:. python3 -B native_bands_audit.py
    PYTHONPATH=.deps:. python3 -B native_bands.py --target 42140 --left 445

The [completed run](out/replay-native-coverage-bands.txt) uses
the same thresholds with the [flag-dependent correction](native_flag_middle.txt).
The preceding dot flag allows the adjustment to distinguish adjacent
cells without changing the crossing proof.

    PYTHONPATH=.deps:. python3 -B native_flag.py --both 63663 646

The following alternative tests use the original correction and
need substantially more time and memory.
The second cutoff also suffices for the version result.

    PYTHONPATH=.deps:. python3 -B native_bands.py --target 62823 --left 637
    PYTHONPATH=.deps:. python3 -B native_bands.py --target 63663 --left 646
