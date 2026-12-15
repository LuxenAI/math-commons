# How fast can the lower bound grow?

Use [the same narrow-width prices and paired encoders](EXCESS_SLOPE.md).
Fix admissible Unicode text, raw payload and error correction.
X is the minimum strict price, Y the price of any expanded spelling
and t its sum of extra bytes beyond one per Byte-mode scalar.
Fix X ≥ 267 and consider all bounds of the form

    Y ≥ 2 ceil(X/8) + 115 + c(t−1).

**The largest integer c is 3.** For real c the best coefficient
lies in **[3, 85/23]**. The upper endpoint holds for every copyable
plan and every undeclared plan. For declared incompatible plans it
holds at t ≤ 8 and t ≥ 15. The remaining range for this coefficient
is 9 through 14. These results concern this particular family of
inequalities. Historical priority is unverified.

The [earlier theorem](EXCESS_SLOPE.md) gives the lower endpoint and
fixes 115 sharply at t=1. For the upper endpoint, encode eight copies
of U+1F600. In both grammars each scalar forces four UTF-8 bytes.
One implicit Byte run costs 12+256=268 bits and t=24. Thus

    268 ≥ 68 + 115 + 23c.

A coefficient of four would demand 275 bits. The replay checks
both minima by independent factorizations, the broader projection
and both readers at L, M, Q and H. For instance both
[the strict](out/slope-ceiling/H-strict.png) and
[the expanded](out/slope-ceiling/H-expanded.png) H symbols fit version 4.

## Copyable plans

For t ≤ 1 the earlier integer result suffices. Write λ=340/23.
For Y ≥ 500 the [group copy](V1.md) gives X ≤ 8Y/5, and t ≤ 3Y/32.
Consequently

    4Y − 8 ceil(X/8) − λt ≥ (4 − 8/5 − 3λ/32)Y − 7 ≥ 460 − λ.

Below 500 use t ≤ 3(Y−12)/32 for t ≥ 2, since there must be a
Byte header. When X ≤ Y direct enumeration gives the claim. In the
implicit Shift JIS case use the [group calculation](EXCESS_SLOPE.md)
with n Shift JIS groups and k Hanzi groups. Only two upper estimates
on X escape. Here r is the spare price above the group minima.

| X upper | Y | t | n | k | r |
|---:|---:|---:|---:|---:|---:|
| 267 | 186 | 2 | 4 | 3 | 3 |
| 273 | 192 | 3 | 4 | 3 | 1 |

In both cases t ≤ n and r < 8. Two double-byte words in one
group cost at least eight extra bits relative to assigning them to
separate groups. Likewise an additional word in a group with a
double-byte word costs at least eight. Hence each of the t pairs
occupies a group by itself. Under the already budgeted explicit
assignment 20, replace the 28-bit Byte segment by a 25-bit Kanji
segment. All 6,872 allowed pairs have this option. Subtracting
3t from each upper estimate establishes the bound.

## Incompatible plans with no declaration

For implicit Shift JIS the following stronger result holds, with
G the greedy strict cover from [the implicit proof](IMPLICIT_PRICES.md).

    4Y − G ≥ 680 + 16t.

Repeat the same cut proof with each extra Byte byte charged eight
points instead of 24. The potentials only depend on the mode and
hit flag, and all bodies remain nonnegative. A violation has score
at most 676. Remove 64 for the initial Hanzi header and multiply
by eight. The resulting limit is 4,896. At the first forward score
above 2,279 the reverse score must therefore be at most 2,616.
The reverse search visits 1,679,514 states and retains 988,910
signatures. The forward search visits 1,243,461 states and tests
5,747,668 bridges. There is no join. Latin-1 has t=0 and implicit
UTF-8 is excluded by [the original reduction](IMPLICIT_GLOBAL.md).

## Declared incompatible plans

Retain a positive interval in either direction as in
[the slope proof](EXCESS_SLOPE.md). Write k for its extra Byte
count. In the score 4Y−G, each omitted extra byte adds at least 24,
more than λ. It suffices to prove the claim with k for this interval.
At k ≤ 8 use the same search with score f reduced by 8k and keep k
in the state. Prune immediately above eight. A counterexample satisfies

    23(f + 8k − 460) < 340(k−1).

Since f is a multiple of four, the greatest possible failing score
over these nine k is 496. At this ceiling the forward search
visits 31,266,043 states. It reports nine terminal scores.
The reverse search visits 67,377,127 states without a terminal.

| k | Reported f | Largest failing f |
|---:|---|---:|
| 1 | 452, 464, 476, 488 | 448 |
| 2 | 468, 480, 492 | 456 |
| 3 | 496 | 464 |
| 5 | 492 | 476 |

The earlier 484-point replay through six has the same results
up to its ceiling. The larger run includes the first possible
retained interval with k=5 under this test.

For t ≥ 15 use the [three required groups](SHORT_LABELS.md).
The declared groups before, at and after the marked Hanzi require
at least 24+28+24 opening bits. The cell itself adds 12 points.
Thus 4Y−G ≥ 316+24t. This exceeds 460+λ(t−1) at 15 and grows faster.

Run `python3 slope_ceiling.py` after [setup](README.md) and the
cited proofs. The [local transcript](out/replay-slope-ceiling.txt)
lists the endpoint examples and search results.
