# A common 457-bit threshold for counts five and six

Take the [paired Model 2 grammars](README.md) with the same Unicode
text, concatenated payload bytes and level L. At narrow count widths
let X be the least strict price and Y the unpadded price of an
expanded plan. Sum length minus one over its Byte-mode scalars to
get t. Assume a strict spelling.

For **either t=5 or t=6**, the least Y with X > 1,248 is **457 bits**.
At every ceiling from 457 to 461 the sharp maximum X is 1,272,
separately for each count. The lower bounds allow any expanded
plan. Both examples also minimize Y over all plans of their input,
including ones with other counts.

| t | Strict | Expanded | Expanded assignments |
|---:|---:|---:|---|
| 5 | [1,272](out/period-56/5-strict.png) | [457](out/period-56/5-expanded.png) | 26, 30, 6, 22 |
| 6 | [1,272](out/period-56/6-strict.png) | [457](out/period-56/6-expanded.png) | 29, 4, 30, 22 |

Version 7-L holds 1,248 bits and 8-L holds 1,552. Version 3-L
holds 440 and 4-L holds 640. Thus both examples shrink the grid
from version 8 to version 4. The threshold is 17 bits past
[the version-3 limit](PERIOD_L.md). These inputs are synthetic.
Historical priority is unverified.

## Two constructions

For t=5 start with [cycle(37)](cases.py). Insert a UTF-8 middle
dot immediately after ط, retaining the existing middle dot in
shared Hanzi. Prepend U+1F600 with its four UTF-8 bytes. The first
segment now contains three scalars with lengths 4, 2 and 2.

For t=6 a trace retaining the highest strict cover led to
”Б坎Пē妤 on assignment 29. These six double-byte words account
for the entire count. Follow with šĄęĄšˇźĄąˇĽ§ on 4, the shared
middle dot and a final segment on 22. At 449 bits the input costs
1,240 strict bits. Appending № in that last segment adds eight
expanded bits and 32 strict bits. The exact text and bytes are
in `period_56.example(t)`.

## Proof

Suppose either Y ≤ 456 with X > 1,248 or Y ≤ 461 with X > 1,272.
The [copyable bound](V1.md) gives X ≤ 8Y/5 in its branch and
[implicit incompatible Hanzi](V10_LOWER.md) gives 4Y−X ≥ 720
in its branch. Both exclude a violation. For the remaining case choose a
[positive interval](BOUND224.md) around the exceptional shared
Hanzi dot. Use the strict Byte cover G with a 24-bit opening per
greedy strict run in the interval and at most one per non-ASCII
scalar outside it.

The total payload lengths match, so G ≥ X is a multiple of eight.
In the first case G ≥ 1,256 and in the second G ≥ 1,280.
Consequently 4Y−G ≤ 568 in either case.

Let p, u and k be a retained prefix's price, strict allocation
and count. Write f=4p−u. Each extra Byte byte contributes eight
price bits and 24 score units. At least h=max(0,5−k) more extra
bytes are necessary. All omitted score contributions are
nonnegative. Therefore the [compiled search](BOUND352.md) uses

    k ≤ 6,     p + 8h ≤ 461,     f + 24h ≤ 568.

Keep k in the state and retain the smallest f at a common price
and state. At each step reserve 24h separately from any opening
cost. The reservation need not say whether the extra bytes will
appear inside or outside the interval.

Use two [earlier Q tests](PERIOD_Q.md). Before the dot, inserting
another declaration before shared Hanzi S requires at least 316
score units, comprising 96 for that change, 112 for S, 12 for
the dot and 96 for the mandatory later change. This also applies
to leaving S and returning before the dot. When that much cannot
fit, permit only the current page and S before the dot. On UTF-8
or S parse the known queue with the remaining count allowance,
stopping on the dot, queue exhaustion or a partial final word.
Allow arbitrary UTF-8 identities and free ASCII rotations. Starting
on S gives the parser zero UTF-8 allowance. After the dot, if
another 96 points cannot fit, apply the adjacent-pair test on
the final page. Both the tests and actual traversal permit an
optional final unmarked Latin-1 prefix in reverse.

The traversal visits 12,714,131 forward and 24,253,663 reverse
states. All 52 terminal summaries are forward, aligned at both
ends and begin and end in Byte. Adjust the score by subtracting
24 per counted byte up to the first five. The checker finds only
the following two possibilities.

| s = f − 24 min(k,5) | p modulo eight | Largest Y through 456 | Largest Y through 461 |
|---:|---:|---:|---:|
| 436 | 1 | 449 | 457 |
| 448 | 6 | 454 | 454 |

Indeed f+24h=s+120, leaving at most 12 score units. A new header
costs at least 48. Both endpoints are Byte, so all omitted words
must also be Byte and Y ≡ p modulo eight. Now

    X ≤ G ≤ 4Y − 120 − s.

Through 456 the two rows give at most 1,240 and 1,248. Through
461 they give at most 1,272 and 1,248. This excludes both cases.

## Bound at each individual price

For either count, at any 240 ≤ Y ≤ 461,

    X ≤ 4Y − 556.

More precisely, if 4Y−X < 572, either Y ≡ 1 modulo eight with
4Y−X ≥ 556, or Y ≡ 6 modulo eight with t=5 and 4Y−X ≥ 568.
Indeed the copying and implicit bounds give at least 572.
For a declared plan 4Y−G is divisible by four, so 4Y−X < 572
puts the score within the same limit of 568. The two rows of the
table apply. At t=6 any k ≤ 5 would require another 24 score
units beyond the reserve and violate that limit. The two k=6
summaries both have adjusted score 436.

Removing the last scalar and last payload byte from each example
attains X=1,240 at Y=449, also with 4Y−X=556. This gives two
additional [7-L](out/period-56/5-449-strict.png) to
[4-L](out/period-56/5-449-expanded.png) examples. Run
`python3 period_56_points.py` to [check both](out/replay-period-56-points.txt).

## Replay

Run `python3 period_56.py` after [setup](README.md) and the linked
prerequisites. The [replay](out/replay-period-56.txt) rebuilds
the catalogue and both reverse tables, checks all terminal
inequalities and verifies all four symbols in both readers.
Independent [packing bounds](cuts.py) certify both optima and
the [projection bound](PROJECTION.md) also certifies Y.
