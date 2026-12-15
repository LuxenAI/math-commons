# A fourth sharp bound and the 449-bit cutoff

In the [paired QR Model 2 grammars](README.md), keep the same Unicode
text, prescribed bytes and correction level. Let X be the minimum
strict price and Y the price of any expanded plan. Use narrow count
widths with count limits relaxed. Assume a strict spelling exists.
Sum byte length minus one over the expanded Byte-mode scalars to
get t. This theorem concerns **all t ≥ 4**, including plans that
do not minimize Y.

For every integer ceiling C ≥ 401 on Y, put n = floor((C−113)/8).
Then the following maxima hold and can be attained together.

    X ≤ 32n−80
    X−Y ≤ 24n−193

Thus for X > 1072 the price satisfies
**Y ≥ 8 ceil((X+80)/32) + 113**. At X ≥ 1249 this requires 449 bits.
A strict version 8-L input therefore needs at least version 4-L
when t ≥ 4, even with the expanded options. This complements the
[three earlier steps](PERIOD_L.md). Historical priority is unverified.

| Strict X | Expanded Y | t | Smallest symbols at L |
|---:|---:|---:|---|
| 1,072 | 401 | 4 | 6 to 3 |
| 1,200 | 433 | 4 | 7 to 3 |
| 1,232 | 441 | 4 | 7 to 4 |
| [1,264](out/period-four/449-strict.png) | [449](out/period-four/449-expanded.png) | 4 | 8 to 4 |

## Proof

As in [the earlier proof](PERIOD_L.md), copyable plans satisfy
X ≤ 8Y/5 and incompatible implicit plans satisfy 4Y−X ≥ 720.
These suffice already at n=36. In the remaining case take the
[greedy strict Byte cover](BOUND224.md) G, a multiple of eight with
G ≥ X. If either claim fails, G ≥ 32n−72 or G−Y ≥ 24n−192.
With Y ≤ 8n+120 this requires 4Y−G ≤ 552.

Run the [folded interval search](STAIRCASE.md) at ordinary score
through 552. Keep the retained extra count k through 23, since
each extra costs 24. Write p for the retained expanded price
and u for its strict allocation. At a common state including k,
keeping the smallest ordinary score also minimizes f = 4p−u−24k.
Prices are exact below 369 and kept by residue modulo eight above.
Omitted words contribute at least 24(t−k) to the ordinary score,
so f+24 max(k,4) ≤ 552 is necessary.

The [terminal list](out/period-four/paths.txt) has 193 forward
summaries from 25,094,540 visits and none from 37,265,793 reverse
visits. All are aligned. With k=0 the ordinary score is at least
536 even before the four missing extras. All positive k have
Byte endpoints. Exactly the following summaries pass the test.

| k | f | p mod 8 | Maximum p when needed | Summaries |
|---:|---:|---:|---:|---:|
| 1 | 436 | 1 | — | 2 |
| 2 | 436 | 1 | — | 1 |
| 4 | 436 | 1 | — | 2 |
| 5 | 412 | 1 | — | 1 |
| 1 | 448 | 6 | 342 | 9 |
| 2 | 448 | 6 | 358 | 10 |
| 3 | 448 | 6 | 278 | 2 |
| 4 | 448 | 6 | 294 | 1 |

Each row forces t=max(k,4). In particular the k=5 row costs 532
points after including its five extra bytes. Every row has at most
20 points left. No omitted opening (at least 48) or ASCII Byte
(24) fits. Since both endpoints are Byte, only non-ASCII Byte
words can be missing. Thus Y and p have the same residue.

For residue one, Y ≤ 8n+113 and 4Y−G ≥ 532. Substitution gives
both claims. For residue six, at most j=4−k extras are missing.
The first assignment is 26, 28 or 29. Every omitted high word
there uses an extra. At the other end, two or more omitted words
could be copied in one strict Byte run because the boundary is
aligned, saving 24 points. Such an improved cover would still
be a multiple of eight at least X and would exceed the necessary
score limit. This is the [same exterior argument](PERIOD_L.md)
including its UTF-8 boundary rule.

Consequently at most j+1 words totaling at most 2j+1 bytes are
missing. The last four rows imply Y ≤ p+8(2j+1) ≤ 398. Their
score is at least 544, so X ≤ 1048 and X−Y ≤ 650. These suffice
already at n=36.

## Attainment

Prepend U+1F600 and its UTF-8 bytes F0 9F 98 80 to
[cycle](cases.py) at argument n−4 ≥ 32. The first expanded
assignment 26 absorbs four bytes at cost 32. In a strict plan
U+1F600 forces UTF-8, which cannot continue through the following
ط because that would expose A1 A4 at ·. The strict plan therefore
pays 56 including the declaration and header. The same deletion
argument as in [the earlier construction](PERIOD_L.md) proves
minimality. The cycle's prices 32(n−4)−8 and 8(n−4)+113 now give
X=32n−80, Y=8n+113 and t=4. In the unbounded formula widths stay
narrow. A physical version above 9 needs its own pricing.

Run `python3 period_four.py` after [setup](README.md) and the
cited checks. The [replay](out/replay-period-four.txt) checks nine
consecutive steps, verifies the four table rows by independent
packing and projection, and decodes all eight symbols with both
readers. With the archive, `--saved` checks the stored summaries
and reruns the examples without rebuilding the search.
