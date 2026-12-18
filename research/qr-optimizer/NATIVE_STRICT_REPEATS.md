# The cost of eight repeated native modes

[Six examples and 12 images](out/native-strict-repeats.zip) · [97 length bounds](out/native-strict-repeats.csv) · [Replay log](out/replay-native-strict-repeats.txt)

A repeat is an adjacent pair of cells in the same native mode, Kanji
or Hanzi. In the [strict QR comparison](NATIVE_STRICT_LENGTH.md) with
a lead of at most three completed characters, every version reduction
requires **at least eight repeats**. With exactly eight, a shift takes
at least **317 characters**. The only three-version reductions are the
last three rows below. Each uses the fewest cells and the fewest
competing bits possible for that move with eight repeats. The maximum
grid saving in this class is **13.70%** at 38-L → 35-L.

| Cells | Versions | Aligned bits | Competing bits | Spare bits |
|---:|---|---:|---:|---:|
| 317 | 30-L → 29-L | 13,393 | 12,625 | 423 |
| 321 | 30-L → 29-L | 13,565 | 12,741 | 307 |
| 355 | 32-L → 31-L | 15,027 | 13,903 | 841 |
| 483 | 38-L → 35-L | 20,531 | 18,387 | 61 |
| 509 | 39-L → 36-L | 21,649 | 19,301 | 171 |
| 529 | 40-L → 37-L | 22,509 | 19,993 | 535 |

Fix the Unicode text, prescribed two bytes per cell and correction
level within each pair. Use one Model 2 symbol, explicit character-set
declarations and the 13,976 shared native cells excluding U+00B7.
The aligned plan agrees after every cell. Its competitor may temporarily
lead in zxing-cpp 2.3.0 Plain versus @zxing/library 0.23.0, with full
agreement required at the end. Both readers verified all twelve images.
C++ also checked the bytes. Grid area omits the quiet zone.

## How many repeats are unavoidable?

A shift starts when the readers leave agreement and ends at their first
full return. Each reduction requires at least one shift. A residual holds an unfinished
UTF-8 prefix and the ordered queue of completed characters awaiting JS.
Use the [local rules](native_limit.py), removing every cell or output
involving the middle dot. The forced opener ” on assignment 15 leaves ±
in the queue and fixes the initial mode to Hanzi. There are 167,358
strict rules and 10,403 distinct scalars.

The [cut checker](native_strict_repeats.cpp) searches forward from
the opener and backward from agreement. A forward label adds the last
prefix mode to the residual. A reverse label adds the first suffix
mode. Each direction exhausts mode changes at zero cost before charging
one for another repeat. The first reverse step has no successor and
costs zero. Merging equal labels at their minimum distance preserves
all continuations.

Two restrictions on reachable residuals make the backward search smaller.

* A pending prefix uses one slot of the lead limit. Starting it consumes
  a queued scalar and emits nothing. While pending, a rule cannot grow
  the queue.
* At full lead, some cyclically adjacent pair descends from the two
  outputs of one rule. Indeed, the last step raising the lead to its
  maximum emitted two scalars. While full, each step takes the first
  scalar and appends exactly one, with no unfinished prefix. This
  preserves cyclic order. For each split, compute the independent
  closures of its outputs under one-scalar rules. Accept any adjacent
  pair in their product, even when the descendants took different
  numbers of steps.

Cut at a repeated pair, directly between its two cells. The two mode
labels then agree. If the forward search allows p repeats, cut at
repeat p + 1. The forward search never reaches agreement, excluding
shorter cases. A path of d repeats gives a meeting of total distance
at most d − 1 because the pair at the cut is paid separately.

| Lead | Prefix cap | Suffix cap | Prefix labels | Suffix labels | Meetings |
|---:|---:|---:|---:|---:|---:|
| 4 | 0 | 3 | 456 | 1,727,988 | 0 |
| 3 | 1 | 6 | 3,127,072 | 5,504,158 | 8 |

At lead four this proves d ≥ 5. At lead three all eight meetings
have distances 1 and 6, proving d ≥ 8. Every path attaining eight
uses minimum-distance prefixes and suffixes up to that cut. A cheaper
one would give a meeting at lower total distance. Traversing every
edge tight for those distances recovers 493 forward and 23,404
reverse labels. Forgetting the modes leaves 17,477 residuals.

## Pricing exactly eight repeats

The [driver](native_strict_repeats.py) reconstructs the graph on these
residuals, including the opener, and tracks the previous mode and
assignment. It computes the minimum repeats from each end, retaining
edges whose two distances plus edge charge equal eight. This leaves
37,109 vertices and 57,021 edges. It checks four sharp inequalities
for n cells and wide unpadded competing price Y.

    n ≥ 317
    Y ≥ 12,625
    Y − 34n ≥ 1,827
    Y − 35n ≥ 1,478

The incremental price is 13 per cell, plus a 16-bit Kanji or 20-bit
Hanzi header on a change of assignment or mode and 12 bits on an
assignment change. The first cell pays both. For each linear weight
w the verifier checks a terminal potential of zero and f(i) ≤ w + f(j)
on every edge i → j. Summing proves the bound f at the source.
The first three examples attain all four bounds between them.

A whole reducing input with eight repeats has exactly one shift.
All outside cells alternate modes, including across the joins. Thus
they pay at least 41 wide bits each, preserving these bounds. The
middle price can drop at most 2n from the wide price. Even
32 × 317 + 1,827 exceeds 26-L. Narrow widths cannot hold the payload
alone. Therefore every reduction with eight repeats has a wide
destination.

Let x be one bit over capacity at the version before the aligned
start. With d repeats there are n − d mode runs, and at most one more
Hanzi run than Kanji run. The aligned price at the preceding widths
is at most a n − (a − 13)d + 2, with a = 41 for middle or 43 for wide.
Consequently the wide cases with d = 8 need

    n ≥ max(317, ceil((x + 238)/43)).

Testing the price floors here against the destination capacities
leaves just the three stated possibilities for savings of three
versions or more. Their length floors are 483, 509 and 529.
The respective excesses over 35n + 1,478 are 4, 8 and 0 at these
lengths. To verify minimality, reweight each edge by
w + f(j) − f(i) for w equal to its wide bit cost minus 35.
All weights are nonnegative. At each length retain the least
cumulative weight up to eight per vertex. The terminal costs give
these three exact excesses. A shift starts and ends in Hanzi, so
with eight repeats it has odd length. At the three odd target lengths
any nonempty exterior needs at least two cells and adds at least
12 excess bits. One extra cell in the total length raises the price
floor by 35. Neither alternative improves the prices.

## Extending earlier length minima

For the [97 reductions attained at lead two](NATIVE_STRICT_LENGTH.md),
keep each start and require the same destination or smaller. Eight
repeats miss every destination, by at least **645 bits**. Thus at
lead three each of these moves still requires at least nine repeats.
The aligned-price bound with d = 9 matches the existing lengths in
**64 cases** across 19 L, 20 M, 15 Q and 10 H starts. This proves
those 64 length minima through lead three. A 39-L → 34-L reduction
needs at least 509 cells at lead three and 507 at lead four. The
[535-cell example](NATIVE_STRICT_FIVE.md) at lead four remains
longer than that lower bound. No historical priority is claimed.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay), C++17 and the
[earlier length table](out/native-strict-length.csv). The test
independently maximizes aligned price at each destination budget
and reconstructs both plans from the archived segments.

    PYTHONPATH=.deps:. python3 -B native_strict_repeats.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_repeats
