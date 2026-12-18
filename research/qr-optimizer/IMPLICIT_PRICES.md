# Repricing the implicit Hanzi cut

Use the assumptions, notation and reduction in [the earlier implicit proof](V10_LOWER.md). The
following calculation is independent of the count-width change. It works
at every length under the stated narrow-price model. It keeps the same
greedy base cover G and any expanded spelling of price Y without a
declaration that contains a Hanzi cell outside the strict table.

    4Y − G ≥ 800.

Since G is a multiple of eight above version 9 capacity for base inputs
requiring version 10, this forces Y ≥ 666, 566, 466 and 402 bits at L, M,
Q and H, respectively, in this branch. No sharpness claim is made.

Scale all costs by eight and reserve 512 for the first Hanzi header.
Use the original unweighted costs on Shift JIS. On Latin-1 take the
costs before the earlier byte adjustment, then add w(x)−w(y), where w is
the sum of the signed integer weights in the script. The driver verifies
nonnegativity of every adjusted step. The new terms cancel over each
aligned interval. No assumption about the method for choosing the
weights enters the proof.

For a forward prefix use its scaled score plus A, for a suffix its
scaled score minus B. Use its mode next to the cut and a flag telling
whether that side contains any non-strict Hanzi. The empty side gets
zero.

| Mode | A without a hit | A with a hit | B without a hit | B with a hit |
|---|---:|---:|---:|---:|
| Hanzi | 0 | 0 | 0 | 0 |
| Kanji | 512 | −144 | −144 | 512 |
| Byte | 512 | −384 | −384 | 512 |

Write c(m,n) for a switch from m to n in forward order. It costs zero
when the modes agree, otherwise 512 when entering Hanzi or 384 when
entering Kanji or Byte. Three finite inequalities justify the table.

1. Extending a forward prefix from m to n, the fall in A never exceeds
   c(m,n).
2. Extending a backward suffix by prepending n before m, the rise in B
   never exceeds c(n,m).
3. At a cut separating m and n, A−B never exceeds c(m,n) if either
   side has a hit. With empty suffix the prefix has a hit and A ≤ 0.

The driver checks all combinations. In the first two, a step changing
the flag must enter a Hanzi in traversal order. At the first step
A starts at zero for forward Hanzi and B is nonpositive on an unmarked
terminal, zero if marked. Hence the two adjusted costs are nondecreasing
as each side is extended. By the third inequality their sum at the cut
is at most the scaled score after the first header. Extra greedy savings
across the seam can be dropped, as in [the earlier implicit proof](V10_LOWER.md).

Since 4Y−G is a multiple of four, any counterexample leaves at most
8 × (796−64) = 5856 after reserving the first header. Stop at the first
forward adjusted score exceeding 2679. The reverse adjusted score at
this cut must be at most 3176. The suffix table includes every such
residual and the empty suffix. An excursion never exceeding 2679 would
give a marked alignment in the forward search. Cache replacement and
collision arguments are unchanged, since the potential depends only
on an exact key and the membership test is conservative.

Run `python3 -B implicit_prices.py` in the [replay environment](README.md).

| Guess | Reverse visits | Reverse signatures | Forward visits | Bridge tests |
|---|---:|---:|---:|---:|
| Shift JIS | 728,293 | 386,801 | 2,332,530 | 15,129,264 |
| Latin-1 | 60,801,055 | 30,520,830 | 62,771,803 | 295,510,479 |

These counts describe the local run. Both searches reported no join.

This applies only to the stated encoder grammars. Priority remains unverified.
