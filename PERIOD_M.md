# A sharp staircase for 7-M to 3-M

Use the [paired Model 2 grammars](README.md) at narrow count widths.
Fix Unicode text and the complete raw payload. Let X be the minimum
strict price and Y the unpadded price of **any** expanded plan. Sum
length minus one over the Byte-mode scalars of this plan to get t.
Require a strict spelling.

If X > 864 and Y ≤ 352, then

    1 ≤ t ≤ 3
    X + 24t ≤ 920 + 32 floor((Y−342)/8).

Equivalently, **Y ≥ 342 + 8 ceil((X+24t−920)/32)** in this range.
For example X=880 and t=3 require 350 bits even though t=2
can reach 342 for other inputs.

This makes the following strict maxima sharp at every indicated
expanded ceiling. Each linked example also minimizes the expanded
price over all plans of that input. A dash means no qualifying pair.

| Expanded ceiling | Maximum X at t=1 | Maximum X at t=2 | Maximum X at t=3 |
|---|---:|---:|---:|
| Below 342 | — | — | — |
| 342–349 | [896](out/period-m/342-1-strict.png) | [872](out/period-m/342-2-strict.png) | — |
| 350–352 | [928](out/period-m/350-1-strict.png) | [904](out/period-m/350-2-strict.png) | [880](out/period-m/350-3-strict.png) |

At M these thresholds are physical. Version 6 holds 864 bits and
version 7 holds 992. Version 2 holds 224 bits and version 3 holds 352.
Thus the smallest possible Y for 7-M to 3-M is **342 at t=1 or 2**
and **350 at t=3**. Every example shrinks the grid from 45×45 to
29×29, saving 58.47% of the modules before the quiet zone. These are
synthetic examples. Historical priority is unverified.

## Proof

A [copyable plan](V1.md) would give X ≤ 8Y/5 by charging at most
12 bits per group costing at least 20. The [implicit exclusion](ONSET.md)
through 352 leaves a declared plan with a shared Hanzi dot, U+00B7
encoded as A1 A4.

Take a positive interval around the dot in either orientation, as
in [the narrow search](BOUND352.md). Use the [strict Byte cover](BOUND224.md)
G with one opening per greedy run on the retained words and at most
one per omitted non-ASCII scalar. Charge eight bits per expanded
payload byte and 24 per opening. The total payload lengths match,
so G ≥ X and G is a multiple of eight. Here G ≥ 872.

For a retained price p, retained count k and cover allocation u,
the ordinary score 4p−u is nondecreasing. Each omitted expanded
header contributes four times its price. A non-ASCII Byte word of
length n contributes 24(n−1) score units, a native cell contributes
12 and ASCII contributes nonnegatively even in Numeric mode.
Therefore

    4p−u ≤ 4Y−G ≤ 536.

Use the existing compiled search with ordinary prices through 352
and score through 536. Retain k in the state as in [the H proof](PERIOD_H.md).
The trivial bound 352/8 suffices for the count. Two partial paths at
the same p and state have the same k and possible continuations. It
suffices to keep the smaller ordinary score, which also minimizes the
[normalized score](PERIOD_Q.md) f = 4p−u−24k at that state.

The search visits 6,791,063 forward and 10,894,618 reverse states.
All 109 terminal summaries are forward with aligned Byte endpoints.

| Retained k | Summaries | Least f | Additional check on every summary |
|---:|---:|---:|---|
| 1 | 61 | 448 | f ≥ 448 + 4((p−342) mod 8) |
| 2 | 35 | 448 | Same |
| 3 | 11 | 448 | Same |
| 4 | 2 | 436 | p ≡ 1 mod 8 |

Take remainders in 0 through 7. Subtracting 24 per extra Byte byte
leaves all omitted contributions nonnegative. **If Y−p is not a
multiple of eight, an omitted header is compulsory.** Both ends use
Byte, so additional data in those segments costs a multiple of eight.
Any omitted non-Byte segment must pay its own header. Its price is at
least 12 bits, adding at least 48 normalized score units. Thus

    4Y − G − 24t ≥ f + 48·[Y ≢ p mod 8].

At k=4 this forces G ≤ 848 if Y ≡ p, since Y ≤ 345 in that case.
Otherwise G ≤ 4·352−4·24−436−48 = 828. Both contradict G ≥ 872.

At the other counts the 48-unit charge covers any change in the
remainder term, which is at most 28. Hence

    4Y − G − 24t ≥ 448 + 4((Y−342) mod 8).

Rearrangement gives the stated staircase. We have t ≥ k ≥ 1. Even
at 352 the upper bound for t ≥ 4 is 856, below the required X.

## Attainment and replay

Start with [the earlier M examples](frontier_m.py). At t=1 use the
points at 342 and 350 directly. At t=2 prepend U+07FF and its UTF-8
bytes DF BF to the points at 326 and 334. At t=3 prepend U+2603 and
E2 98 83 to the point at 326. Each prefix extends the first UTF-8
segment. The same original point at 326 therefore gives the
[342-bit example](out/period-m/342-2-expanded.png) at t=2 and the
[350-bit example](out/period-m/350-3-expanded.png) at t=3.

Run `python3 period_m.py` after [setup](README.md) and the linked
prerequisites. The [replay](out/replay-period-m.txt) rebuilds the
catalogue and reverse bounds, checks all terminal inequalities and
runs both readers on the ten symbols. Independent [packing](cuts.py)
bounds certify both prices for each example. The [projection](PROJECTION.md)
also certifies the expanded price.
