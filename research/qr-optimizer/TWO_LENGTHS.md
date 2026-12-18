# Shortest two-version reductions at each correction level

Count Unicode scalars and raw bytes separately. Across all Model 2
versions, the exact minima for saving two or more versions are

| Level | Least scalars | Bytes in that example | Least bytes | Scalars in that example | Versions |
|---|---:|---:|---:|---:|---:|
| L | [51](out/two-lengths/51-L-paired.png) | 103 | [97](out/two-lengths/55-L-paired.png) | 55 | 11 → 9 |
| M | [45](out/two-lengths/45-M-paired.png) | 87 | [87](out/two-lengths/45-M-paired.png) | 45 | 11 → 9 |
| Q | [49](out/two-lengths/49-Q-paired.png) | 103 | [95](out/two-lengths/50-Q-paired.png) | 50 | 15 → 13 |
| H | [53](out/two-lengths/53-H-paired.png) | 106 | [101](out/two-lengths/54-H-paired.png) | 54 | 18 → 16 |

These are separate minima. Within each comparison, preserve
the text and correction level in both readers and every raw byte
in C++. Use the same expanded and declared paired grammars, clean
alphabet and [decoder assumptions](FIRST_TWO.md). No limit is placed
on the excess of bytes over scalars. The examples are synthetic.
[Historical priority](PRIOR.md) remains open.

The [replay](out/replay-two-lengths.txt) checks all fourteen symbols.
For instance, the 53-scalar H example takes 2,265 bits in the
[expanded encoding](out/two-lengths/53-H-previous.png), missing
17-H by one bit. The [paired encoding](out/two-lengths/53-H-paired.png)
takes 2,001 bits in 16-H, saving 1,360 modules before the quiet zone.

## Length and price calculation

The [first two-version theorem](FIRST_TWO.md) covers M. For
L, Q and H test one unit below each claimed minimum. These limits
are all below 60 scalars or 108 bytes, respectively. At a winning
destination the paired price must strictly beat the expanded price
at its widths. The [lead bound](SHORT_LEAD.md) therefore restricts
the lead to one. By the [33-scalar, 63-byte minima](SHORTEST.md)
only one disagreement interval fits.

Take the [normalized product graph](ONE_AREA.md) without a price
cutoff. For a destination v, price the paired interval at the
widths of v and the aligned copy at those of v+1. At a fixed
vertex and exact length keep all undominated pairs (y,x) of
paired and copy prices. A lower y and higher x, with either
equality permitted, are always as useful. Each edge increments
the length by one scalar or the actual word length in bytes.
Update the prices by the two edge costs. Reject a vertex if even
its shortest remaining length is too large.

The [recurrence](two_lengths.cpp) merges paired prices above the
largest queried budget into one overflow value. Positive increments
make a return impossible. The largest x in that bin still counts
towards unconditional bounds. The program runs the two metrics
separately and checks all lengths through the respective limits.

## Early destinations

Write X for the full expanded price at the widths of v+1 and Y
for the full paired price at v. To save two versions we need
X > B(v+1) and Y ≤ B(v), using capacity B at the chosen level.
Start at the [first winning destinations](EARLIEST.md). Where
widths agree, an exterior can contribute at most 12 bits to X−Y
per lost declaration, one per side. By the
[opening argument](FIRST_VERSION.md) such a loss needs a Byte
segment on 15 before the interval or on 26 after it. Neither
assignment admits a native identity. A packed run can move or
omit its declaration. Thus each loss costs at least 20 exterior
bits at narrow widths or 28 at middle widths.

With j losses, maximize x−y under y ≤ B(v) minus those exterior
costs. The two length calculations give the same numbers here.
For Q, applying the longer H limits to this part only enlarges
the search.

| Destination | j = 0 | j = 1 | j = 2 | Maximum after adding 12j | Required X−Y |
|---|---:|---:|---:|---:|---:|
| 8-L | 188 | 176 | 164 | 188 | 305 |
| 12-Q | 178 | 146 | 120 | 178 | 305 |
| 14-H | 120 | 88 | 62 | 120 | 209 |
| 15-H | 240 | 228 | 216 | 240 | 241 |

## Next destinations and all later versions

For each retained interval let r be the unused length. A separate
declared spelling costs at most U = 64 bits per exterior scalar
or 40 per exterior byte, including its header. Alternatively copy
the exterior segments, allowing 12 bits for each possible lost
declaration and w extra bits per unit for header widening, with
w = 8 at 9-L and zero at 13-Q and 16-H. At most one data opening
occurs per unit. No data opening is shared across either join.
Thus for y ≤ B(v),

    X ≤ x + min(Ur, B(v) − y + 12 min(2,r) + wr).

For later destinations with v+1 in the middle band use x + Ur
without a paired cutoff. For wide widths bound the whole input
by U times its length. Every later price ceiling fits B(v+1).

| Limit | Destination | X upper | B(v+1) | Later middle upper | Wide upper |
|---|---|---:|---:|---:|---:|
| 50 scalars | 9-L | 2192 | 2192 | 2240 | 3200 |
| 96 bytes | 9-L | 2174 | 2192 | 2190 | 3840 |
| 48 scalars | 13-Q | 2036 | 2088 | 2082 | 3072 |
| 94 bytes | 13-Q | 2076 | 2088 | 2110 | 3760 |
| 52 scalars | 16-H | 2252 | 2264 | 2396 | 3328 |
| 100 bytes | 16-H | 2264 | 2264 | 2350 | 4000 |

After [setup](README.md), run
`PYTHONPATH=.deps:. python3 -B two_lengths.py` with a C++17 compiler.
The [driver](two_lengths.py) rebuilds the tables and checks every
capacity. For each witness it uses the [independent aligned and
paired checks](earliest.py) before decoding the PNGs.
