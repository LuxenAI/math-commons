# Classifying the 108-byte version reductions

Use the [shortest-lead theorem](SHORT_LEAD.md), with identical
text, raw bytes and correction level, and at least two completed
C++ scalars ahead at some JavaScript word end. At the sharp
108-byte threshold the only way to save a Model 2 version is
**13-M → 12-M**. The paired cost can be either **2,314** or
**2,319 bits**. Both cases occur with 62 scalars and peak two.

| Expanded | Paired | Space left in 12-M |
|---|---|---:|
| [2,322 bits](out/short-lead/2314-M-previous.png) | [2,314 bits](out/short-lead/2314-M-paired.png) | 6 bits |
| [2,327 bits](out/short-lead/108-M-previous.png) | [2,319 bits](out/short-lead/108-M-paired.png) | 1 bit |

## Proof

The [108-byte search](SHORT_LEAD.md) excludes a peak of four or
more and covers all smaller peaks reaching at least two. An
interval of 106 or 107 bytes has standalone savings bounded by
−34 or −22 bits at middle widths and still less at the other
widths. Even charging 12 bits per possible exterior join leaves
a negative bound, since each nonempty side uses at least one byte.
A winning interval therefore occupies all 108 bytes. The largest
possible saving is only eight bits, so no winning plan contains
a redundant segment opening or declaration, each costing at
least twelve. The first and last words are fixed as before.

Rebuild the 1,369 recovered edges of the byte search and restore
all actual labels and word lengths. For every state with paired
label, normalized aligned row, prefix, ordered queue and maximum
lead so far, compute the best additional value of C−Y over a
suffix of exactly the remaining byte length. Here C is the
aligned copy price and Y is the paired cost. A terminal value
is zero only with no remaining bytes and peak at least two.
Unreachable suffixes have value minus infinity. Take the maximum
over outgoing steps, each consuming positive length. A reverse
shortest-path check ignoring labels and peak rejects suffixes
that would already take too many bytes.

Walk forward, retaining cumulative price Y and scalar count as
well as this state and the number of bytes spent. Discard a path
if even the best suffix cannot make C−Y positive. At equal
state, price and lengths, keep a largest C−Y. The continuation
increments are identical, so every possible winning price is
preserved. The expanded optimum X satisfies X ≤ C, which may
allow spurious cases in this upper bound. No winning X is lost.

Every surviving state uses **62 scalars and peak two**, even
for fixed-width bit savings. This separates the shortest text
winner from the shortest raw winner. The positive upper bounds
occur only at the prices below.

| Width | Possible Y | Largest C−Y per price |
|---|---|---:|
| Narrow | None | |
| Middle | 2284, 2289, 2293, 2298, 2305, 2310, 2314, 2319 | 8 |
| Wide | 2360, 2363, 2367, 2370, 2385, 2388, 2392, 2395 | 2 |

For each destination version v and level test
Y ≤ capacity(v) < Y + (C−Y) with the corresponding width.
Only the last two middle entries at 12-M pass. The next version
has the same count widths and holds Y + 8, so no larger original
version is possible. Each price is attained by an actual reduction.
This classifies the possible paired costs and version changes.
There may be many texts at either price. Historical priority
is unverified.

## Replay

Run `PYTHONPATH=.deps:. python3 -B short_lead.py` first to
regenerate the transition tables and verify the 2,319-bit case.
Next run `PYTHONPATH=.deps:. python3 -B short_prices.py`. The
[checker](short_prices.py) reproduces the price sets and capacity
comparison and constructs the 2,314-bit case. As in the
[main proof](SHORT_LEAD.md), it checks the unique expanded
factorization, the independent paired window search and both
readers on each PNG. See the [replay](out/replay-short-prices.txt).
