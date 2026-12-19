# Lower bounds for QR prices under a character limit

[Bounds for 845 questions](out/native-frontier-bounds.csv) · [Forward calculation](out/replay-native-frontier-counts.txt) · [Examples](out/native-frontier.zip)

With **no limit on reader lead**, the integer tests below prove
**724 of 743** minimum bit counts and **88 of 102** shortest lengths.
In 92 reductions every price at the listed limits is exact. 86 of
these also have a proved first feasible length. These counts use the
[B cutoff of 2,150](NATIVE_DISK.md). The earlier cutoff of 2,074 gave
652, 64, 68 and 60. For example, reaching
28-H from 39-H takes at least 227 characters. At that limit it costs
at least 5,287 bits. Allowing 228 characters lowers the exact minimum
to 5,284.

Each row uses the [two-reader model](NATIVE_RECORDS.md) with explicit
ECI on one QR Model 2 symbol and 13,977 eligible native cells. Each
example holds Unicode, C++ bytes and correction level fixed between
plans. The input can change across limits. A bit row minimizes the
unpadded size over all inputs up to its limit. A length row asks for
the fewest cells that reach the minimum destination.

| Reduction | Cell limit | Lower bound in bits | Attained bits |
|---|---:|---:|---:|
| 12-L → 11-L | 82 | 2,574 | 2,574 |
| 34-L → 23-L | 379 | 8,509 | 8,745 |
| 39-L → 25-L | 498 | 10,196 | 10,196 |
| 39-L → 25-L | 503 | 10,125 | 10,125 |
| 39-L → 25-L | 504 | 10,124 | 10,124 |

The attained values come from the [lead-three frontier](NATIVE_FRONTIER.md).
A gap leaves an open question. In particular, the 236-bit gap at
34-L is an upper bound on any further saving at that limit. Historical
priority for this derivation is unverified.

## Necessary inequalities for an improvement

Fix a start v, destination u and correction level. Set x one bit
above the capacity at v − 1. For a shorter input take N one below
the exhibited length and y the capacity at u. To test a price take
N the specified limit and y one below the exhibited bit count.
There are no narrow destinations in these 102 rows. Use the
[normalization and repricing rules](NATIVE_TRANSFER.md) at middle
and wide widths, allowing formal repricing beyond capacity.

An improvement must have a shift leaving lead three. Otherwise
the two [frontier searches](NATIVE_FRONTIER.md) already rule it
out. A shift runs from the first disagreement to the first complete
return. Use P and Z for the aligned middle and wide costs, M and W
for the competing costs. The [three unrestricted searches](NATIVE_FLAG.md)
confine all shifts below any of the following thresholds to a set
of 629 residuals, all within lead three. Thus the offending shift
must satisfy all three inequalities

    D =  5M −  2Z ≥  7,482
    A = 43M − 18P ≥ 63,663
    E = 27W − 11Z ≥ 42,113.

These also hold for the entire plan. Aligned pieces can merge at
joins. Competing declarations cannot merge at the endpoints of a
shift. Consequently the scores are superadditive. Each score is
nonnegative on a shift by the same coverage and the positive minima
inside the covered graph. On aligned pieces use M ≥ P, W ≥ Z and
Z = P + 2r with P ≥ 39r for r aligned segments.

For n cells require 67 ≤ n ≤ N by the [minimum shift length](NATIVE_MINIMUM.md).
Use r aligned segments with k Kanji runs, s competing segments with
k + a Kanji segments and s − h declarations. Then

    Z = 13n + 32r − 4k                 P = Z − 2r
    M = 13n + 30s − 4k − 4(a + 3h)     W = M + 2s.

Require P ≥ x for v ≤ 27, Z ≥ x otherwise. Require M ≤ y for
u ≤ 26, W ≤ y otherwise. In addition,

    3 ≤ r ≤ n − 2,    k ≥ 1,    r ≥ 2k − 1,    32 ≤ s ≤ n
    30(n − r) + 4k ≥ 270
    1 ≤ h ≤ min(2k, s − 31)
    0 ≤ a ≤ min(n − r, s − k − max(2,k − 1))
    M ≥ max(2,200, 13n + 828, 13n + 14s + 380, 13n + 32k + 354)
    M + 8Z ≥ 373r + 18 + 1,355.

The [deficit proof](NATIVE_DEFICIT.md) requires at least two aligned
merges and P ≤ 43n − 270. Equivalently r ≥ ceil((Z + 270 − 43n)/2).
Since 45n − Z is divisible by four, Z ≤ 45n − 276 follows as well.
These constraints raise 92 length floors before the B test and eight after it. The [replay](out/replay-native-frontier-counts.txt)
reruns the calculation with both switched off for comparison.

The [forced ending](NATIVE_RUN_FLOOR.md) contains 比亥 on assignment
26. This switches from Kanji to Hanzi without a new declaration.
The shift opener and closer are Hanzi. At least two Hanzi segments
are necessary and adjacent Kanji runs need a Hanzi separator.
Each unchanged assignment at a segment boundary requires a mode
switch. There are at most 2k such switches. Each extra Kanji split
uses a boundary merged by alignment. The shift also needs at least
31 declarations and 32 segments. These facts give the header bounds
using 14 bits per Kanji and 18 per Hanzi segment. The other two
ingredients are the [absolute minimum](NATIVE_ABSOLUTE.md) and the
[overhead inequality](NATIVE_TRANSFER.md) for arbitrary endpoints.

## Solving the relaxation

The [forward checker](native_frontier_counts.py) maximizes the score
B = 25n + M − P under these necessary conditions. A value of −1 in
the table denotes an empty feasible set. Every actual improvement
has positive B, since 5B = D + 86(n − r) + 12k. For a wide destination
the upper bound on M is min(y − 64, floor((15y + 13n)/16)) from
W ≤ 13n + 32s and M = W − 2s. Round down to the parity of n.

For fixed n, r, k, s let H be the upper budget on M. Put
g = ceil((13n + 30s − 4k − H)/4). We need 3h + a ≥ g. Choose the
smallest allowed h with 3h + a_max ≥ g, then a = max(0, g − 3h).
This minimizes max(3h,g) and so maximizes M. All remaining tests
are lower bounds on M at these counts. The loops stop when even
an upper bound cannot improve the incumbent. Decreasing n reduces
25n + M − x plus the possible 2n width correction. Decreasing k
raises Z and P. Increasing s weakens the competing budget and raises
the minimum header bill.

The [Kanji run bound](NATIVE_KANJI_CREDIT.md) gives one additional
test on both sweeps. Every limit here is below 888, so

    25n + M − P − 14k = 12n + M − 30r − 10k ≥ 1,473.

The left side increases with M. In the forward sweep this gives an
upper bound on k and a final check at the largest feasible M. The
inverse sweep substitutes 4k = 13n + 32r − Z and gets the run ceiling
220r ≤ 2M + 5Z − 41n − 2,946. This ceiling grows by at most one
when Z increases by four. Both sweeps apply the inequality with or
without the B coverage cutoff.

The feasible set can only grow with N or y. Binary search therefore
gives a lower bound by taking the first surviving budget or the
attained value, whichever comes first. The last price in each row
already has an [unrestricted proof](NATIVE_RECORDS.md) and is a valid
starting lower bound. A surviving integer tuple need not be readable.

The [unrestricted B search](NATIVE_GAIN.md) proved every shift below
2,074 stays within lead three. The [disk-backed search](NATIVE_DISK.md)
raises that cutoff to 2,150. By superadditivity of B, a strict
improvement needs B ≥ 2,150 for the whole plan. This gives the
reported bounds. At 39-L the exact prices from 498 through 504 cells
are 10,196, 10,183, 10,170, 10,157, 10,157, 10,125 and 10,124 bits.
At 40-L the interval for 512 cells is 10,848–10,888 bits.

The [baseline](out/replay-native-frontier-baseline.txt) uses only D,
A and E for coverage. It proves 269 prices and six lengths. Adding
B at 2,074 reduces the sum of the 743 interval widths from 52,493 to
4,543 bits. The 2,150 cutoff reduces it to 841 bits. Each interval is a separate optimization. The sum measures
remaining uncertainty across the table.

With the [pinned dependencies](CORE_ORDER.md#replay) run

    PYTHONPATH=.deps:. python3 -B native_frontier_counts.py
    PYTHONPATH=.deps:. python3 -B native_frontier_counts.py --gain 2074
    PYTHONPATH=.deps:. python3 -B native_frontier_counts.py --gain 0

## Independent inverse sweep

The [inverse checker](native_frontier_counts_audit.py) fixes n and
enumerates the **wide aligned price** Z in the residue class of n
modulo four. It bounds Z from above using D and E and the maximum
possible segment count. For each Z the run bounds follow from
4k = 13n + 32r − Z, 1 ≤ k ≤ (r+1)/2, the A cutoff, the price
threshold and the overhead bound. Raising Z by four raises the
largest permitted r by at most two. Thus the upper bound on
25n + M − Z + 2r cannot increase once it falls to the incumbent.

For fixed n, Z and r try exact middle competing prices M in decreasing
order, matching the parity of n. If the destination is wide, its
budget also constrains M + 2s. At a candidate M, only one parity
of s permits an integral value

    g = (13n + 30s − 4k − M)/4 = 3h + a.

Take the largest h permitted by 2k, s − 31 and floor(g/3). This
minimizes a while keeping it nonnegative. If h is below one or a
exceeds its limit, no other h can work at these prices. This reverses
the forward check, which picks a small h at a fixed segment count.

The [tests](test_native_frontier_counts_audit.py) compare the two
integer maxima on all 845 proposals, including prices one bit below
an unrestricted optimum. They also check every lower bound on both
sides of its boundary for both cutoff scenarios and compare the
segment elimination against direct enumeration on small cases.
The [replay](out/replay-native-frontier-counts-audit.txt) includes
a digest of the maxima in table order, writing −1 for empty cases.

    PYTHONPATH=.deps:. python3 -B native_frontier_counts_audit.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_frontier_counts_audit
