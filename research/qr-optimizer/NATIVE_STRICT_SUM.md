# Cell count plus mode repeats is at least 101

[All 29 winning inputs and 58 images](out/native-strict-sum.zip) · [Prices and counts](out/native-strict-sum.csv) · [Replay](out/replay-native-strict-sum.txt)

Count *n* two-byte cells and *d* adjacent pairs in the same native mode.
Under the [strict reader contract](NATIVE_STRICT_LENGTH.md), every
first-return shift satisfies

    n + d ≥ 101.

For **every d from 9 through 34**, the exact minimum is **101 − d cells**.
A [separate check](NATIVE_SUM_GLOBAL.md) excludes every shift at this
price reaching a lead of five. The proof below covers leads through
four. All equality paths stay within lead two. Together these checks
give the bound at any reader lead. The bound also applies to any input containing a shift.
An exterior cell increases the sum by at least one.

Exactly **447,676,416 distinct Unicode texts** attain equality.
Only **29** allow a smaller symbol. Each has 87 cells and 14 repeats.
At level Q the aligned plan needs 3,177 bits. Version 18 holds 3,176.
The competing plan needs 3,171. Each pair therefore moves from 19-Q to
18-Q, or 93×93 to 89×89, saving **8.42%** of the grid before the quiet zone.
Both images retain the same text and prescribed bytes. This result uses
one Model 2 symbol, declared assignments and the 13,976 strict native cells
without U+00B7. Historical priority remains unverified.

## Proof of the bound

The [cut checker](native_strict_sum.cpp) charges one for the forced
Hanzi opener and one per further cell, plus one if its mode repeats.
Use the [strict residual transitions](NATIVE_STRICT_REPEATS.md), including
the necessary cyclic sibling test at full lead. Starting with the empty
markers, admit each input prefix and consumed scalar once the output
prefix and all emitted scalars have been admitted. Induction backward
from agreement retains every completable path.

Keep the last prefix mode or first suffix mode with each residual.
Search in order of total charge. A reverse search starts at agreement
and charges one for the first cell. Cut at the first prefix costing at
least *a*. Its cost is at most *a + 1*. Every path costing at most 101
has suffix cost at most *101 − a* there. The forward search verifies that
no shorter prefix reaches agreement. Join identical residuals, adding
one for equal incident modes. Replacing either side by its cheapest
label preserves the join. The minimum is 101 in both runs.

| Lead cap | a | Forward labels | Reverse labels | Optimal meetings |
|---:|---:|---:|---:|---:|
| 3 | 38 | 1,187,829 | 997,539 | 4 |
| 4 | 42 | 25,733,002 | 36,563,681 | 14 |

Every equality path uses minimum-cost labels on both sides. Following
all edges attaining those distances recovers the same 159 residuals
in each run. None contains more than two completed scalars.

## Counting and pricing equality

The [driver](native_strict_sum.py) restores the previous assignment
and mode, recomputes distances and keeps edges on paths of cost 101.
All edge costs are positive. The resulting acyclic graph has 225 states
and 291 edges. Counting by length gives the exact polynomial

    Σ count(n) x^(n−67) = (1+x)^16 (1+2x)^3 (19+93x²+110x⁴+31x⁶).

Every length from 67 to 92 occurs. The replay checks each coefficient
by counting paths, then distinct texts, then distinct byte strings.
For either projection it groups outgoing edges by the next letter
and tracks the set of possible successor states. Thus a projected word
is counted only once. The three counts agree at every length.

Each shift starts and ends in Hanzi. The [run prices](NATIVE_STRICT_LENGTH.md)
give aligned middle and wide costs of 41n − 28d + 2 and 43n − 30d + 2.
For the competing plan charge 13 per cell, a header on mode or assignment
change, and a declaration on assignment change, opening both on the first
cell. Versions one through nine cannot fit a competing plan even allowing
two bits off each middle header and one more per cell for singleton Hanzi
in Byte mode. No proper subshift is possible at equality, so checking
the graph covers every opportunity to depart from alignment.

Only 18-Q has capacity at least the competing minimum and below the
aligned price. Of the 2,543,074 texts at 87 cells, 29 cost 3,171 bits
and the next competing price is 3,183. The driver reconstructs all 29,
reruns exact segmentation and decodes all 58 images with zxing-cpp 2.3.0
Plain and @zxing/library 0.23.0. C++ also checks the bytes.

## Replay

With the [pinned dependencies](CORE_ORDER.md#replay) and C++17, run

    PYTHONPATH=.deps:. python3 -B native_sum_global.py
    PYTHONPATH=.deps:. python3 -B native_strict_sum.py

Use `--lead 3` for a shorter replay restricted to the smaller cap.

The [six additional reader builds](out/replay-native-strict-sum-readers.txt)
also recover the text on all 58 images. All four C++ versions including
the pinned reader recover the exact bytes.

    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --equality
