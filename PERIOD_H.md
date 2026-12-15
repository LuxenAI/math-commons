# Sharp prices for a 7-H to 4-H reduction

**270 bits is the minimum expanded price over t ≥ 5.**
The bound also holds whenever the expanded price is at most 47 bits
above the [periodic minimum](PERIOD.md). At 48 bits above that
minimum the smaller symbol can cost **262 bits**.

Use the [paired Model 2 grammars](README.md) at H. Require the strict
minimum version to be 7 and the expanded minimum version to be 4.
The text and raw bytes are fixed within each comparison. Choose a
minimum-price expanded plan. Count t by summing length minus one
over its Byte-mode scalars. Any minimizer in a tie qualifies.
The minimum is taken against all expanded plans of the same input,
including plans with another t. Write X and Y for the minimum
strict and expanded prices before padding. Every expanded minimizer
contains an incompatible Hanzi cell. A [copyable plan](V1.md)
would give X ≤ 8Y/5, since the added price per assignment group is
at most 12 on a cost of at least 20. Thus X ≤ 460, within the
version 6-H capacity of 480.

| t | Minimum Y | X of example | Periodic P(t) | Minimum Y−P(t) |
|---:|---:|---:|---:|---:|
| 0 | 276 | 496 | — | — |
| 1 | 246 | 512 | 182 | 64 |
| 2 | 254 | 520 | 198 | 56 |
| 3 | 257 | 493 | 206 | 51 |
| 4 | 262 | 501 | 214 | 48 |
| 5 | 270 | 509 | 230 | 40 |
| 6 | 270 | 485 | 238 | 32 |
| 7 | 273 | 485 | 246 | 27 |
| 8 | 281 | 493 | 262 | 19 |

No t above eight is possible. Consequently for t ≥ 1 the exact least
Y under an upper limit on Y−P(t) is as follows.

| Allowed excess | Below 19 | 19–26 | 27–31 | 32–47 | 48–50 | 51–55 | 56–63 | At least 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Least Y | No pair | 281 | 273 | 270 | 262 | 257 | 254 | 246 |

Dropping the excess condition entirely restores
[the 246-bit floor](SHORT_VERSIONS.md). The grid changes from
45×45 to 33×33 in every row, saving 46.22% of modules excluding
the quiet zone. The examples are synthetic. Historical priority
has not been verified.

## Two small searches

At narrow count widths the capacity conditions are 480 < X ≤ 528
and 208 < Y ≤ 288. [ONSET](ONSET.md) excludes implicit incompatible
plans here. Thus a marked plan must use the exceptional dot on 30.
Choose its [positive interval](BOUND224.md). Let G be the cost of
the strict all-Byte cover, with one opening per greedy run inside
this interval and at most one per non-ASCII word outside. Charge
the payload as eight times the expanded byte length. The total is
a multiple of eight with G ≥ X, so **G ≥ 488**.

Use the [compiled traversal](BOUND352.md), including its reverse
distance table, in both directions. At a retained price p with
strict allocation u, the score f = 4p−u is monotone and at most
4Y−G. Missing material has nonnegative score, including each ASCII
scalar. Free ASCII rotations are therefore safe. Track the retained
Byte excess k in the state and in each terminal summary. At equal
price and state keep the smallest score. The competing continuations
have identical k and cannot raise the cost of any retained suffix.
For the zero-count search also track whether the second retained
label differs from the first. The first step costs 41 in that
search, so the flag is decided precisely at that price. Both flags
are included in equality before applying dominance.

| k allowed | Y ceiling | f ceiling | Forward states | Reverse states | Terminal summaries |
|---:|---:|---:|---:|---:|---:|
| 0 | 275 | 612 | 107,211 | 0 | 3 |
| 0–8 | 269 | 588 | 2,417,466 | 626,824 | 173 |

## No extra Byte bytes

The three summaries have (p,u) = (255,424), (263,456), (271,488).
All are forward. They open in Hanzi, immediately change label
and terminate in Byte. Each has score 596. Only 16 score units
remain, too little for any omitted mode header, which alone would
cost at least 4 × 12. The [one-cell adjustment](UNIT_FLOOR.md)
forces a preceding Hanzi cell in the same opening. Otherwise
converting that isolated first cell to Byte on 29 saves one bit.

This omitted cell costs 13 and adds at most 40 to the cover.
Only the first summary can afford it. At price 268 it has at
most seven bits left. With no new segment allowed and no further
native cell or Byte word affordable, the cover costs at most
424 + 40 = 464. This rules out Y ≤ 275 at t = 0.

## Positive counts through six

Every surviving summary in the second run has Byte endpoints and
p ≥ 182. For an omitted block use these lower prices i, maximum
allocations v and extra counts j, adding them over all blocks.

| Block | i | v | j |
|---|---:|---:|---:|
| Non-ASCII Byte word of length b | 8b | 24+8b | b−1 |
| Byte ASCII scalar | 8 | 8 | 0 |
| Native segment of n cells | 12+13n | 40n | 0 |
| Numeric segment of n digits | 14+ceil(10n/3) | 8n | 0 |
| Alphanumeric segment of n scalars | 13+ceil(11n/2) | 8n | 0 |

Both endpoints use Byte, so omitted native segments must have their
own headers. At each i keep the largest v for each j and whether
any block other than a non-ASCII Byte word occurred. Use t = k+j
and test one bit below each claimed minimum. The budget limits
the omitted material to 87 bits. Among the states within budget,
only six would give u+v above 480.

Every one of these six is forward with both boundaries aligned.
All the omitted material consists of non-ASCII Byte words with
fewer than eight bits spare. No additional opening can fit.
Copy those exterior bytes directly in the strict grammar on the
two endpoint assignments, at most one run each. The first can
only be 26, 28 or 29, all of which require more than one byte
per non-ASCII word. Therefore when j = 0 only the last run is
needed. The improved charge is i + 24(1 + [j > 0]). The strict
cover on each resulting candidate costs at most 480. This proves
the first six positive-count rows.

## Larger counts

For t = 7 or 8 use [the 27-bit result](PERIOD_BUDGET.md) through
272 or 280 bits respectively. The strict price is at most 460
or 444. At t = 9 and 10 the same result through 288 gives 428
and 386. At t = 11 the periodic minimum is already 294 and
continues increasing.

## Replay

After [setup](README.md) and the linked bound checks run
`python3 period_h.py`. The checker rebuilds the reverse tables
and compiles `sweep.cpp` with `QR_H7` set to each count cap. It
checks the exterior arithmetic and the large counts, verifies each
input by [whole-segment cuts](cuts.py) and [projection](PROJECTION.md),
and renders and decodes all 18 symbols. See the
[replay log](out/replay-period-h.txt) and the
[262-bit example](out/period-h/4-expanded.png).
