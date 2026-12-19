# Shorter inputs and lower bit counts across 102 QR reductions

[Interactive chart](out/native-frontier.html) · [Price curves](out/native-frontier.csv) · [659 paired examples](out/native-frontier.zip) · [Search log](out/replay-native-frontier.txt)

[Unrestricted lower bounds](NATIVE_FRONTIER_COUNTS.md) · [Download 845 intervals](out/native-frontier-bounds.csv)

In the [declared native model](NATIVE_RECORDS.md), 102 starting
version and correction-level pairs admit a smaller grid. Fix each
pair and its smallest reachable destination. For every character
limit k, what is the least unpadded bit count at that destination
among inputs of length **at most k**?

With a completed lead of at most three, two searches agree on **743
limits, 659 distinct length and price choices, and 84 limits where
the previous price stays optimal**. The table begins at the shortest
possible input for each reduction. Beyond its last limit the
[unrestricted bit minimum](NATIVE_RECORDS.md) has already been
attained, so the answer stays constant.

The [unrestricted B proof](NATIVE_GAIN.md) and [counting argument](NATIVE_FRONTIER_COUNTS.md)
settle 724 of the 743 prices at any lead, with the [2,150 cutoff](NATIVE_DISK.md). The chart shows the
unrestricted interval for each selected limit and has a download
of all 845 bounds. Every listed limit at 39-L is exact.

## One extra character can change the best price

At 39-L the smallest grid is 25-L, whose capacity is 10,208 bits.
The 503-character example gets within one bit of the minimum.

| Limit | Characters used | Best price | Bits to spare |
|---:|---:|---:|---:|
| 498 | 498 | 10,196 | 12 |
| 499 | 499 | 10,183 | 25 |
| 500 | 500 | 10,170 | 38 |
| 501 | 501 | 10,157 | 51 |
| 502 | 501 | 10,157 | 51 |
| 503 | 503 | 10,125 | 83 |
| 504 | 504 | 10,124 | 84 |

The largest one-step decrease is **199 bits** at 21-H → 20-H.
Raising the character limit from 88 to 89 changes the best price
from 3,054 to 2,855. At 40-L → 26-L a 521-character input costs
10,477 bits. The next limit changes nothing, and 523 permits
10,475 bits.

Each point can use a different input. Within a point the aligned
and optimized plans declare their assignments and preserve the same
Unicode text, two C++ bytes per cell and correction level. Use one
QR Model 2 symbol over the 13,977 eligible native cells. Alignment
means agreement at each character. The competing path must agree
by the end. On the [1,318 images](out/replay-native-frontier-readers.txt)
six reader builds matched the text and four C++ builds recovered the
raw bytes. Both Java controls changed the 106,878 occurrences of
U+00B7 to U+30FB. See [strict examples](NATIVE_STRICT_LENGTH.md)
for a separate study excluding that character. Historical priority
is unverified.

## Extending the shortest-input proof

Start at the [first feasible length](NATIVE_OPEN_LENGTH.md) with
its lowest price. Suppose the best price through k − 1 cells is
p. If p is already the unrestricted minimum, increasing the length
cannot help. Otherwise test a maximum price of p − 1 at length
at most k. Any successful path must have exactly k cells by the
induction hypothesis. A failure leaves p optimal. A success gives
a new point after minimizing its price.

The [forward search](native_frontier.py) reuses the same aligned
and competing price increments, state graph and checked integer
bounds as the [initial calculation](native_open_length.py). Once
a prefix at a fixed length and vertex has at least as much aligned
price and no more competing price, it can replace the dominated
prefix under any continuation. The [compiled search](native_open_length.cpp)
tries every nondominated continuation that can still meet the bounds.
The length test and the [5,826-residual certificate](native_length_cut.py)
remain sufficient. Using the transfer inequality on aligned runs,
the largest B ceiling for an improvement is 2,425. This is below
the verified cutoff 2,444. The separate proof below also checks
this with a weaker estimate.

A decrease records a witness. On a plateau the most recent shorter
witness still fits. Each witness was repriced using the independent
encoder at all three width bands and read back from both images.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay), C++17 and the earlier
[shortest inputs](out/native-open-length.zip). The first command
checks all the prices using the stored table. The second also
regenerates the ZIP and all new images.

    PYTHONPATH=.deps:. python3 -B native_frontier.py --search-only
    PYTHONPATH=.deps:. python3 -B native_frontier.py
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --frontier
    PYTHONPATH=.deps:. python3 -B native_frontier_atlas.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_frontier test_native_frontier_atlas

## Reverse verification of all length limits

The [reverse audit](native_frontier_audit.py) builds the graph from
the local reader rules and the 5,826 covered residuals. As in the
[length audit](native_open_length_audit.py), it extends each walk
from right to left, splitting a Hanzi run only on conflicting forced
pages. Its [solver](native_open_length_audit.cpp) tries each exact
length k in increasing order, starting from the elementary payload
and header bound. It receives the two capacity thresholds and the
length of the earlier minimum-bit example. It receives no forward
curve values.

At each exact length the solver retains the cheapest competing
price at each vertex and exact aligned price. Eight weighted bounds
computed for exactly the remaining number of steps reject impossible
continuations. Once there is a feasible price, the next search asks
only for a price strictly below it. An unsuccessful search keeps
the previous price, which proves the plateau for that length limit.

Here is a second bound on the residuals needed after the first
length. Put y equal to the previous minimum minus one and x one bit
above the preceding aligned capacity. The middle aligned price is
at least x when the preceding widths are middle and at least x − 2k
otherwise. A middle competing price is at most y. For a wide target
with s data segments the wide price W satisfies W ≤ 13k + 32s and
W ≤ y. Hence its middle repricing W − 2s is at most
floor((15y + 13k)/16). Substitution in B = 25k + Ymid − Xmid
gives an upper bound of **2,435** across all subsequent trials.
This is below the lead-three cutoff of 2,444. The reverse and
forward solvers share that coverage proof.

All 743 prices agree when expanded by length limit. There are 659
strict improvements including the first attainable point of each
row, and 84 plateaus. The [replay](out/replay-native-frontier-audit.txt)
prints the SHA256 of the expanded 102-row CSV. Each row lists prices
from the shortest feasible length through the earlier example, both
inclusive, in steps of one cell.

    PYTHONPATH=.deps:. python3 -B native_frontier_audit.py --csv reverse.csv
