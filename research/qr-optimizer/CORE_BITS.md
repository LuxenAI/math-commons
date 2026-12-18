# Minimum bit prices for the isolated parallel-sign event

In the [declared clean BMP word model](CORE.md), take a standalone core
with an entire ECI 20 block consisting of `81 61`. Immediately before
that block, C++ has completed one more scalar than JS. JS reads ∥ and
C++ reads ‖. **The exact unpadded minima are 1,517, 1,617 and 1,685
bits** in the three version bands. There is no bound on the completed
lead elsewhere. Other occurrences are allowed.

| Version widths | Through the approach | Isolated block | Remaining suffix | Minimum |
|---|---:|---:|---:|---:|
| 1–9 | 188 | 37 | 1,292 | 1,517 |
| 10–26 | 194 | 39 | 1,384 | 1,617 |
| 27–40 | 200 | 41 | 1,444 | 1,685 |

The [same 49-scalar, 94-byte pair](out/core/input.txt) realizes all
three prices. Both readers verify it at [8-L](out/core/witness.png),
10-L and 27-L and at the minimum version for every correction level.
The checker compares every candidate version with its own width band.

| Smallest symbol | Previous capacity | Attained bits | Capacity |
|---|---:|---:|---:|
| [8-L](out/core-bits/8-L.png) | 1,248 | 1,517 | 1,552 |
| [10-M](out/core-bits/10-M.png) | 1,456 | 1,617 | 1,728 |
| [12-Q](out/core-bits/12-Q.png) | 1,440 | 1,617 | 1,648 |
| [15-H](out/core-bits/15-H.png) | 1,576 | 1,617 | 1,784 |

These standalone results need the specified event. They do not apply
to every occurrence of ∥ or account for possible sharing with data
outside the core. Historical priority is unverified.

## What the search prices

Keep the [ordered queue](CORE_ORDER.md), the unfinished C++ prefix
and its assignment. The [checker](core_bits.py) restores the assignment,
mode and payload charge on each transition. The inverse table identifies
possible predecessors. Replaying each affected word forwards recovers
its possible labels and checks the exact output and residual prefix.

An aligned copy with no unfinished prefix rotates the queue by one.
Include all matching native cells, aligned Byte units, canonical UTF-8
and applicable packing options. A self-loop can be dropped. Its deletion
leaves the queue and prefix intact, and merging the resulting neighbors
does not increase the cost. If a prefix is unfinished the assignment
cannot change. Packed ASCII on 25 is already a changing transition.
On a shifted 20 reading a packed character could only close a prefix
while leaving the inactive character unconsumed. The conserved count
in [CORE.md](CORE.md) excludes that possibility.

A label x is the effective assignment and mode. Write H(x) for its
header including count and any Hanzi subset field. Charge 13 bits for
a native cell, eight per Byte octet, and relax both packing modes to
three bits per character with the cheaper Alphanumeric header. Between
labels x and y charge

    fee(x,y) = 12 [assignment differs] + H(y) [label differs].

A sentinel before the first word requires both charges. The relaxation
may merge compatible neighbors and ignores count overflow. The witness
uses no packing and all its segments fit. The price of a whole sequence
is the same if each header and declaration is charged at the right end
of its run instead. This allows the same update while prepending words
in the reverse search.

At identical queue and unfinished prefix, an arrival with cost d and
label x dominates an arrival with cost D and label y whenever
d + fee(x,y) ≤ D. Indeed fee satisfies the triangle inequality. Even a
different label can lose at most 12 + H(y) in future savings. This
applies on either side of a cut. The search compares full keys and
charges every nonempty step positively.

## Splitting at the marked block

The [endpoint checks](CORE.md) force the initial ” on 15 and the final
three words on 26. Starting with the cost of ”, Dijkstra's algorithm
prices every approach from the singleton ± to the singleton ∥.
The marked block requires a fresh declaration and a fresh segment.
Kanji costs 13 payload bits and beats the Byte spelling at all widths.
Another declaration must follow since ‖ is still pending. Even if the
effective page stays at 20, the required isolated block keeps both
cuts. The suffix therefore starts at ‖ with its own first declaration.

Work backwards from the singleton 豈 or 姣 immediately before the
mandatory last three words. Include their exact standalone cost and
their first label. Search forwards from ‖ with no preceding label.
A meeting requires the entire ordered queue, unfinished prefix and
its page to agree. For each meeting, add the prices and subtract
12 bits for equal adjacent assignments and a header for equal labels.

| Band | Claimed suffix S | Forward budget F | Reverse budget R | Largest isolated word W |
|---|---:|---:|---:|---:|
| 1–9 | 1,292 | 643 | 695 | 48 |
| 10–26 | 1,384 | 693 | 745 | 56 |
| 27–40 | 1,444 | 723 | 775 | 56 |

The largest isolated word includes both opening charges and at most
three Byte octets. To exclude a suffix costing at most S − 1, take
the last prefix costing at most F before the terminal triple. If the
whole bridge fits, the reverse side is just the triple. Otherwise the
next word crosses F. Let its incremental price be d and the split
rebate be r. Their sum is that word's standalone price, so d + r ≤ W.
The prefix already costs at least F + 1 − d. The remaining standalone
price is at most

    (S − 1) − (F + 1 − d) + r ≤ S − 2 + W − F = R.

Thus a cheaper suffix must produce a meeting within the stated budgets.

## Ordered pruning with unequal costs

For every reverse state store every prefix of its queue, ignoring its
unfinished bytes for this filter. Let q be the forward queue. Find the
smallest k such that q after dropping its first k entries is a stored
prefix, allowing the empty suffix. Every route to a reverse state must
first remove at least k entries. Until all original entries have been
removed, survivors remain at the front in order. This argument makes
no assumption about how many entries a bit budget can remove.

For each of the first k entries charge a lower bound on payload cost
for its character. The checker includes copy spellings and checks the
bound against the tables of changed and shifted words. Near the forward
budget it may sharpen the first term by trying all actual next words
with their page and header costs. For each new output absent from the
entire reverse alphabet, charge at least its future removal cost.
These outputs go behind all the original entries. Their removals are
additional to the k already required. Take the least resulting bound
over next words. Prune only if this lower bound exceeds the remaining
budget. The refinement's activation threshold affects speed only.

The [C++ helper](core_bits.cpp) stores queues compactly, takes all
word transitions from Python and compares full queue contents after
hashing. Every candidate at a reverse key is reported before pruning.
Storage limits are checked and cannot silently discard paths. The
[replay](out/replay-core-bits.txt) lists the contacts and prices. No
contact is cheaper than S in any band. More than one cut can represent
the same optimal sequence.

## Replay

From the project root use the [pinned setup](CORE_ORDER.md#replay)
with g++ supporting C++17 on Linux, in addition to the existing C
compiler. The Python script compiles its helper in a temporary folder.

```sh
PYTHONPATH=.deps:. python3 -B core_bits.py
```
