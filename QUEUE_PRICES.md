# Lower bounds for the last Byte segment

The comparison fixes Unicode text, concatenated raw bytes and correction
level within each [QR Model 2 comparison](README.md). Consider a positive
unmatched byte queue q as in [the two-mark proof](PAIR_L.md), with
a single-byte ECI 22 segment remaining in the expanded plan.
Use forward order and take all the bytes of q to be at least 128.
Stop at the first return to alignment. The scalar at each step has base
word x and expanded byte y. The next queue r satisfies

    q + y = x + r.

Here + denotes concatenation. There can be no first ASCII step inside
the interval because its first base byte would have to match a high
byte. All the emitted y are high, so the hypothesis persists. A strict
sign change cannot be repaired while the expanded words are singletons.

Let m count those steps. Each costs eight expanded data bits.
Let k count base words eligible for Kanji and d count excess bytes
outside either native mode as in [PRESSURE.md](PRESSURE.md). For each
word, d is its byte length minus one, less one more for a native
candidate. These counts use the designated base factorization.

## Two ways to charge the same step

For any nonnegative coefficients a,b,c, charge p = a d + b k + c
per step, using the local counts. Assign each byte a possibly negative
integer weight. Write P for the sum of weights over a string. Require

    p′ = p + P(y) − P(x) ≥ 0

on every rule. Let D′(q) be the maximum, over the adjacent pairs
in q including the wrap, of the [two-mark distances](PAIR_L.md)
with these new edge costs. For a one-byte queue use the one-mark
distance. Then any continuation to alignment satisfies

    a d + b k + c m ≥ P(q) + D′(q).

Indeed p′ = p + P(r) − P(q). Summing telescopes to the total
original charge minus P of the starting queue. Every step omitted by
the two-mark relaxation has nonnegative reduced cost. The reduced
charge therefore covers the relaxed distance for each pair, which
proves the bound. Directly adding P and the original mark distance
could count the same expense twice.

The [integer certificates](queue_weights.inc) each give a,b,c and
128 weights in order from 80 to FF in hexadecimal. Use −10,000 for
lower bytes. Linear programming suggested these vectors by maximizing
P(q) minus the allowed charges for sample queues, with the rule
inequalities as constraints. Only the literal integer values and their
verification matter. Neither the search nor the checker needs an LP
solver. This argument uses established ideas from shortest paths.
Historical priority for the QR specialization is unverified.

## Measurements

The Python checker validates all 523 rules on page 22. It recomputes
the distances and checks their local inequalities. It also walks
all 77 positive queues in the final segments of the four ordinary-Hanzi
[version 10 examples](VER10.md), including the 354-bit H input. The last column counts strict
improvements over **both** P alone and the original mark distance,
using the same coefficients. The sample sets overlap.

| a | b | c | Strict improvements out of 77 |
|---:|---:|---:|---:|
| 234 | 0 | 13 | 28 |
| 18 | 8 | 1 | 27 |
| 85 | 0 | 21 | 22 |

For the L example, the queue F4 ED A1 B1 A7 occurs with 15 steps left.
The first certificate gives 728 for the original mark distance and 893
for P. Combining the two correctly gives **1,072**, hence
18d + m ≥ 83. At m ≤ 15 this raises the required d from three to four.
The actual suffix spends five. The C++ search applies this test on
the page-22 suffix of the 80- and 92-bit header classes at L.

## Exact costs for three queues

Free the choice of later scalars, still matching both byte streams
on the specified page. The queue length can never grow. From q, try
every rule with x a prefix of q+y. The resulting graph is finite.
Search by (m,d) and again by (d,m) in lexicographic order, stopping
when the empty queue is settled. Both edge orders are nonnegative,
and every edge strictly increases m. A cheaper path to the same queue
can replace the prefix since further choices depend only on the queue.
The checker reconstructs a path for each endpoint and verifies the
full concatenation. Its output lists the chosen y bytes.

| Example and starting queue | Minimum m | d at that m | Minimum d | m at that d |
|---|---:|---:|---:|---:|
| L, F4 ED A1 B1 A7 | 12 | 5 | 4 | 62 |
| Q, A1 A5 A1 E3 | 10 | 3 | 2 | 24 |
| H, A1 A6 A1 DC | 12 | 3 | 3 | 12 |

Thus the first queue needs at least **96 final data bits**. A cap
of four d units raises that minimum to **496 bits**. For Q, requiring
at most two d units raises 80 to 192 bits. These are exact local
tradeoffs for this relaxation. They do not charge a segment header,
enforce the base version or require the tail text to match the sample.
No change to the size of a sample QR follows from these paths.

Run `python3 queue_prices.py` for the independent checks and
`python3 additional.py` for application to [version 10](ADDITIONAL.md).
