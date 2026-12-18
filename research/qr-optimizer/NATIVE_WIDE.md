# An unrestricted maximum of 12 versions at Q and 11 at H

The [subsequent unrestricted proof](NATIVE_RECORDS.md) settles all four
area and version-drop records and strengthens the bounds below.

For the 13,977 [declared native cells](NATIVE_EXACT.md), the largest
version drop at Q is **12**. At H it is **11**. The upper bounds apply
even if the C++ reader can get arbitrarily many completed characters
ahead of JavaScript. These savings are attained by existing
[twelve-cell loop examples](NATIVE_SHORT.md).

| Fixed input | Aligned | Competing | Bits | Area saved |
|---|---:|---:|---:|---:|
| [277 cells](out/native-short/Q-loop.txt) | [38-Q](out/native-short/Q-loop-aligned.png) | [26-Q](out/native-short/Q-loop-best.png) | 11,409 → 6,029 | 48.74% |
| [228 cells](out/native-short/H-loop.txt) | [39-H](out/native-short/H-loop-aligned.png) | [28-H](out/native-short/H-loop-best.png) | 9,152 → 5,284 | 44.40% |

These are single QR Model 2 symbols. Each comparison fixes Unicode
text, raw C++ bytes and correction level. Both plans must declare
character sets. The aligned readers agree at each cell boundary,
and the competitor must bring them back into agreement at the end.
The [Java controls](out/replay-hanzi-readers.txt) change · to ・.
Area excludes the quiet zone.

## Why the wide widths matter

Write X and Y for the aligned minimum and the competing price, both
using the headers for versions 27–40. For any plan that leaves
alignment at least once we prove

    27Y − 11X ≥ 35,316.

The [earlier universal inequality](NATIVE_CARRY.md) charges shorter
headers on the competing side. The wide calculation can charge both
extra bits per segment. For aligned version v with a proposed wide
destination u < v, X must exceed the capacity of v − 1. X and Y
have the same parity. For each parity, take the least possible X,
round (35,316 + 11X)/27 up to an integer of that parity, then take
the smaller of the two answers.

| Proposed move | X at least | Y at least | Destination capacity | Miss |
|---|---:|---:|---:|---:|
| 40-Q → 27-Q | 12,657 | 6,465 | 6,464 | 1 bit |
| 39-H → 27-H | 9,137 | 5,031 | 5,024 | 7 bits |
| 40-H → 28-H | 9,777 | 5,292 | 5,288 | 4 bits |

These are the only three additional exclusions needed to settle
the Q and H version drops. The [checker](native_wide.py) also applies
the [middle and narrow bounds](NATIVE_FAST.md) to every possible
destination, including those below version 27. Of the 3,120
same-level proposals with a strictly smaller version, 778 remain.
Only **four** could increase the best observed percentage savings.

| Level | Attained version drop | Drop ceiling | Attained area saving | Area ceiling | Open moves with better area |
|---|---:|---:|---:|---:|---|
| L | 14 | 14 | 54.26% | 54.26% | None |
| M | 13 | 14 | 52.07% | 53.27% | 40 → 26 |
| Q | 12 | 12 | 48.74% | 49.72% | 37 → 25 |
| H | 11 | 11 | 44.40% | 46.22% | 37 → 26 and 38 → 27 |

## Finite proof

Use the [carry proof](NATIVE_CARRY.md) with the
[wide weights](native_carry_wide.txt) and W = 4,671Y − 1,903X.
The coefficient ratio is sharp on a repeatable walk. The forward
price F starts at zero and the reverse price G starts at 29,198.
Both are nondecreasing in their respective search directions.
At any common residual on an actual shift the join inequality gives
F + G ≤ W. The independent check recomputes 1,007,310 queue changes,
9,681 forward inequalities and 18,753 reverse inequalities.

Explore F < 2,727,864 and G < 3,381,804. The forward search visits
72,929,917 labels. Every complete shift must cross out of the
forward table since that table contains no terminal. None of the
89,456,516 distinct crossing fingerprints occurs in the 87,993,249
reverse labels. The largest leads in the two tables are both 13. No limit on lead is used to prune a branch.

If W were below the sum of the thresholds, the first missing
forward label would have a recorded fingerprint and the actual
suffix would cost less than the reverse threshold. This contradicts
disjointness. Thus W ≥ 4,671 × 1,308 = 173 × 35,316. As in the
carry proof, joining the aligned pieces can only decrease X and
the competing endpoints cannot merge across shifts. This extends
the result to complete symbols.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay), C++17 and several GB
of memory. The first two commands reproduce the earlier exclusions.

    PYTHONPATH=.deps:. python3 -B native_carry.py
    PYTHONPATH=.deps:. python3 -B native_fast.py
    PYTHONPATH=.deps:. python3 -B native_wide.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_carry

The [wide replay](out/replay-native-wide.txt) includes a small full-key
Python heap calculation. It agrees with the compiled checker on
6,433 forward labels, 6,654 crossings and 1,772 reverse labels.
Historical priority remains unverified.
