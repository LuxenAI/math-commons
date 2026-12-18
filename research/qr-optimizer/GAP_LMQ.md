# Minimum price at each first two-version reduction

At the [least excess K of bytes over Unicode scalars](GAP_TWO.md)
permitting a two-version drop, the smallest paired prices are as
follows. Use the same fixed text, raw payload and correction level
in each pair, with the declared paired and expanded grammars,
clean alphabet and pinned readers of that proof.

| Level | K | Scalars | Bytes | Expanded → paired | Bits | Spare |
|---|---:|---:|---:|---|---:|---:|
| L | 39 | 60 | 99 | [11](out/gap-lmq/L-previous.png) → [9](out/gap-lmq/L-paired.png) | 2,194 → 1,852 | 4 |
| M | 41 | 46 | 87 | [11](out/gap-lmq/M-previous.png) → [9](out/gap-lmq/M-paired.png) | 1,736 → 1,449 | 7 |
| Q | 42 | 127 | 169 | [15](out/gap-lmq/Q-previous.png) → [13](out/gap-lmq/Q-paired.png) | 2,089 → 1,931 | 21 |
| H | 39 | 499 | 538 | [28](out/gap-h-short/previous.png) → [26](out/gap-h-short/paired.png) | 5,025 → 4,765 | 3 |

Both readers accepted every symbol. The [H price](GAP_H.md)
and its [shortest attaining input](GAP_H_SHORT.md) have separate
checks. Lengths in the other rows give examples. Historical
priority is unverified.

## Candidate versions

Let X be the minimum expanded price with the headers one version
above the paired destination, and Y the paired price at that
destination. By [onset](EARLIEST.md) and the [same-width
maxima](GAP_SAVINGS.md), no earlier destination allows the
required two-version gain at the indicated K. A later destination
cannot yield a smaller Y. Any such plan already fits the stated
destination by capacity, since narrowing counts can only reduce
price and no first count overflow fits that capacity.

At Q, version 14 holds 2,088 bits. At K = 42 the greatest
middle-width gain is 158 bits. Thus Y ≥ 2,089 − 158 = 1,931.

## Retaining near-optimal price pairs

For the 9 to 10 boundary use the [weighted bound](GAP_TWO.md)
on 4X − 5Y. The only interval of disagreement uses h units
of excess. Let x be its middle-width aligned copy price and y
its paired narrow price including the first declaration on 15.
If h = K the exterior contributes at most 60. Otherwise allow
132. The interval maxima through h = 38 and h = 39 are −674
and −523. These exclude h below the following ranges.

| Level | Price to exclude | Required X | h | Least 4x − 5y |
|---|---:|---:|---:|---:|
| L | ≤ 1,851 | ≥ 2,193 | 39 | −543 |
| M | ≤ 1,448 | ≥ 1,729 | 40 | −456 |
| M | ≤ 1,448 | ≥ 1,729 | 41 | −384 |

The [shared checker](gap_frontier.py) builds the one-lead graph
by excess, paired state and normalized aligned cost vector. At
each terminal set the threshold to the appropriate entry above.
Propagate backwards, taking the minimum of the successor threshold
minus the edge score. The verifier checks the resulting inequality
on every edge entering a state with a finite threshold. A prefix
below its threshold cannot finish at the required score.

Now propagate forwards retaining both prices separately at every
vertex, since a continuation adds the same two prices to any
history there. Stop above paired cost 1,851. Every transition
strictly raises paired cost. The graph has 13,556 vertices and
82,358 edges. The replay retains 40,483 labels and 522 terminal
triples (h, x, y), including prices above the M ceiling.

## M needs 1,449 bits

Suppose Y ≤ 1,448 and set z = 1,448 − y. Count b Byte and p
other exterior segments. Without declarations their narrow cost
is at least 20b + 18p. If h = 40, one exterior word needs two
bytes. A native segment costs at least 25, or a Byte segment
needs eight more bits than a singleton. Add at least seven.

For h = 40 allow one extra 12-bit declaration per nonempty side.
For h = 41 the suffix can keep assignment 29 for its initial
ASCII, and only a prefix with Byte data could require a credit.
With packed words alone the declaration moves to the interval.
Let j bound the number of credits accordingly. Then

    X ≤ x + z + 8b + 2p + 12j.

If p = 0, exterior prices are multiples of four, even after
subtracting the opening declaration. Round z down to a multiple
of four. No empty exterior works. The [checker](gap_lmq.py)
finds 49 remaining count tests, all below 1,729.

## L needs 1,852 bits

Suppose Y ≤ 1,851. Then 4X − 5Y ≥ −483. Only one-byte words
occur outside. Reuse of the opening declaration is necessary
since otherwise the exterior contributes at most 12 and the
best interval score is −523. The prefix therefore contains
a Byte segment and ends on 15 after delaying or removing
declarations used only on packed data.

Let b count Byte segments, p packed segments and D exterior
declarations. Include the declaration reused by the interval
in D. Write W for this exterior narrow price, so

    Y = y + W − 12,       X ≤ x + W + 8b + 2p.

Use any cheapest normalized exterior. Remove unnecessary
declarations, carry each declaration on the first Byte that
uses it, and fold packed words into an adjacent Byte when doing
so does not increase narrow price. Among equal prices prefer
fewer segments. Every packed word has its literal ASCII bytes
on every Byte assignment.

The suffix cannot start with a Byte segment on 26 without a
new declaration. If it did, charge at most 12 for that unpaid
Byte and 60 for the prefix. The aligned copy can merge it into
the isolated last 亥 on 29. The 20-bit Byte opening disappears
at a conversion cost of at most five. Even the best total score
would be −523 + 72 − 4 × 15, below −483.

### Counting declarations

We have D ≤ b. Associate each of the b − D missing declarations
with a different intervening stretch of packed data as follows.

* Between successive Byte segments with no change, a nonempty
  packed stretch must separate them. Otherwise they merge.
* If the prefix begins with implicit Byte data, one extra gap
  is needed. Use the gap between its last implicit Byte segment
  and the first declared Byte. Such a declaration exists by
  reuse, and the earlier ASCII could join the later Byte if
  this gap were empty.
* A suffix whose first Byte still uses 26 must have a nonempty
  packed stretch before it, as just proved. Use that gap.

In a stretch with m packed segments, each costs at least 18.
An endpoint next to Byte costs at least 28, since a cheaper
one would fold. Thus for m ≥ 2 the stretch costs at least
28 + 18(m − 1) ≥ 16m + 12. For m = 1 the cost is also at least
28. In a gap between mergeable Byte runs it is at least 34,
since converting n ASCII symbols to Byte also removes a 12-bit
opening there. The checker verifies these cutoffs from the
Numeric and Alphanumeric formulas. Beyond eleven characters
both packed prices already exceed 34 and increase.

Each missing declaration can therefore be paid by its own
stretch, leaving at least 16 per packed segment. Counting
each Byte segment with one byte and a declaration gives

    W ≥ 32b + 16p.

### The four residual tests

Enumerate b ≥ 1 and p ≥ 0. Enforce W ≤ 1,851 − y + 12 and the
copy inequality above. Only four rows survive.

| x | y | b | p | Required W − 32b |
|---:|---:|---:|---:|---:|
| 1,573 | 1,363 | 15 | 0 | 20 |
| 1,573 | 1,363 | 15 | 1 | 18 to 20 |
| 1,581 | 1,371 | 15 | 0 | 12 |
| 1,589 | 1,379 | 15 | 0 | 4 |

With p = 0 the residue must be a multiple of eight, excluding
three rows. With p = 1 no extra Byte payload fits the indicated
range. If D = b the packed segment is a singleton. It folds
into any adjacent Byte. The only other position is an isolated
suffix. Changing the last 亥 to Byte and appending one byte
costs at most 5 + 8, less than the required 20-bit increment.

If D = b − 1 the packed segment costs 30 to 32 bits. Between
mergeable Byte runs that is too little. At the start of the
suffix, before a Byte still on 26, only five Numeric digits
survive the folding test. Copy that Byte on 29, appending it
and the digits to 亥. Beyond its Byte body this costs at most
5 + 40, less than the necessary 20 + 12 + 20 for the required
increment, missing declaration and Byte opening. This excludes
the last row.

## Replay

After [setup](README.md) and [the two-version checks](GAP_TWO.md),
run `python3 -B gap_lmq.py` and `python3 -B gap_h_short.py`.
See the [L, M, Q replay](out/replay-gap-lmq.txt) and [H
replay](out/replay-gap-h-short.txt). The input and full segment
bytes are beside every image, including the [L plan](out/gap-lmq/L-paired.txt).
