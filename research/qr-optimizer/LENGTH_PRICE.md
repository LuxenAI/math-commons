# Exact bit prices by length when reader boundaries differ

For [declared paired QR Model 2 plans](QUEUE_MEET.md), require at
least one Unicode scalar to end at different byte offsets in the
two readers. Minimize unpadded price, including all declarations
and headers. Fix **either** the number of raw bytes **or** the
number of Unicode scalars and minimize over inputs of that length.
Keep the two pinned readers, their text agreement, the exact C++
byte requirement and the correction level fixed.

The minimum **falls** from 1,112 bits at 64 bytes to 1,110 at
65 bytes at narrow widths. A different message realizes each
minimum. This result concerns the cost of the boundary difference.
Some inputs have a cheaper aligned solution.

## Formula

Use the constants for the version's count fields.

| Versions | Base price A | Numeric header h |
|---|---:|---:|
| 1–9 | 1,094 | 14 |
| 10–26 | 1,168 | 16 |
| 27–40 | 1,218 | 18 |

Let d be the byte count minus 63, or the scalar count minus 33.
Negative d is impossible. The least price is

| Condition | Unpadded bits |
|---|---:|
| d = 0 | A |
| 65 bytes in the byte problem, or 34 scalars in the scalar problem | A + 16 |
| All other positive d | A + h + ceil(10d/3) |

Compare this with the symbol capacity. If it exceeds capacity
there is no divergent fit. Otherwise the price is attainable,
including the required count widths. Historical priority is
unverified.

### Construction

Start with the [33-scalar, 63-byte plan](boundary_example.py).
Normally append d digits as one Numeric segment under the last
declaration, 26. This contributes exactly h + ceil(10d/3).
The [64-byte example](out/length-price/plus-1.png) appends zero.

For the exception, extend the first Shift JIS Byte segment from
A1 to A1 E1 A1. The latter two bytes encode 癸 and reproduce
the single pending character. This inserts another 癸 without
changing the pending character, declaration or segment count.
It adds exactly 16 bits. See the [65-byte QR](out/length-price/duplicate.png)
and its [segment trace](out/length-price/duplicate.txt).

## Why no other encoding costs less

Use the [queue decomposition](QUEUE_MEET.md). Denote the number of
native Kanji or Hanzi cells by C, Byte scalars by B, Byte bytes
by T and packed characters by P. Thus the two lengths are

    n = 2C + T + P,     m = C + B + P.

The payload D is at least 13C + 8T + 10P/3. From the
[opening theorem](OPENING_FLOOR.md) overhead is at least A − 414.
The [payload theorem](PAYLOAD_FLOOR.md) gives C ≥ 30,
C + 4B ≥ 42 and hence C + B ≥ 33.

### Two or more characters ahead

If any completed C++ lead reaches two, **C + B ≥ 37**.
Charge one per native or Byte word and zero per packed word in
the [audited bidirectional graph](MULTI_LEAD.md). Opening costs
are zero. Give a synthetic copy zero cost whenever a packed
spelling is possible. At total cost at most 36, cut before the
first word exceeding 14, or just before the terminal triple if
it comes first. The remaining cost is at most 22. The two searches
give 78,539 and 82,227 keys. Five keys coincide, none with the
required flag. The search closes all zero-cost steps with the
exact queue, prefix and flag, with no imposed bound on lead.

Since T ≥ B,

    3D − 10n ≥ 19C + 14B ≥ 668,
    3D − 10m ≥ 29C + 14B ≥ 968.

These exceed 3 × 414 minus ten times the corresponding baseline
length by 56, enough to pay 3h even at wide widths. Adding the
overhead and rounding proves the Numeric extension bound here.

### One character ahead

Choose the first divergent interval between successive joint
alignments. By the [one-lead proof](EARLIEST.md), no packed
move occurs inside it. If its excess length over baseline is u,
its payload is at least 414 + 44u/7 in the byte problem. For
scalars it is at least 414 + 8u, since 13C + 8T ≥ 8(C + B) + 150.
In particular either slope exceeds 10/3.

Any nonempty exterior pays for at least one additional data
segment. The first word is Hanzi on 15 and cannot share a run
with an aligned previous cell, since the two bytes give two
characters on 15. The last word is Hanzi on 26. No native Hanzi
there can be an aligned copy, and another divergence would have
to start on 15. Count the first interval's initial declaration
even if it was paid earlier. No exterior declaration is required
by the bound.

A segment carrying k exterior bytes costs at least h + 10k/3.
For Numeric this follows directly. For Alphanumeric, Byte, Kanji
and Hanzi the payload of the first word already compensates for
any cheaper header. More words cost at least 10/3 per byte.
This also suffices per scalar. Thus an exterior of length d − u
pays at least h + 10(d − u)/3, proving the result after rounding.

With no exterior the interval alone pays the Numeric bound
for d ≥ 7 bytes or d ≥ 5 scalars, since

    (44/7 − 10/3) × 7 ≥ 18,    (8 − 10/3) × 5 ≥ 18.

It remains to check the small lengths. Use the
[one-lead graph](earliest_dp.py) at each width with price ceiling
A + 42, above every proposed small price. This retains 259, 125
and 125 edges. At each length and state keep the least cost.
The state includes the assignment, data mode, unfinished prefix
and completed lead. Each edge adds its actual length, payload,
opening and declaration cost. The label and length determine
all future charges, so the recurrence loses no cheaper path.
A dash means no interval through the ceiling.

| Measure and width | d = 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bytes, narrow | 0 | 20 | 16 | 36 | 32 | – | – |
| Bytes, middle or wide | 0 | 28 | 16 | – | 32 | – | – |

| Measure and width | d = 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Scalars, narrow | 0 | 16 | 28 | 36 | – |
| Scalars, middle or wide | 0 | 16 | 32 | – | – |

These are excess bits over A. Taking the cheaper of each entry
and the Numeric extension proves the formula.

## Fixing both lengths at the smallest possible difference

The byte count exceeds the scalar count by C + T − B ≥ 30.
When the difference is exactly 30 we have C = 30 and T = B.
For every d ≥ 1 the simultaneous minimum at 63 + d bytes and
33 + d scalars is A + h + ceil(10d/3). Indeed, the two exceptional
values of d differ, so at least one of the individual bounds forces
this price. The Numeric extension meets both length constraints.

## Exact maxima at all 160 capacities

Of the 160 version and level pairs, 33 fall below A. In each
remaining pair the largest digit count is

    k = floor(3 × (capacity − A − h)/10).

The [checker](length_price.py) verifies that k ≥ 3 and fits
the Numeric count field at each of these 127 capacities.
The exception therefore cannot change either maximum. One
symbol simultaneously attains 33 + k scalars and 63 + k bytes.
Every next length exceeds capacity. Both readers passed every
maximum. The [full table](out/length-price.csv) lists unpadded
prices and unused bits. The final row at each correction level is

| QR | Scalars | Raw bytes | Price | Capacity |
|---|---:|---:|---:|---:|
| [40-L](out/length-price/40-L.png) | 6,756 | 6,786 | 23,646 | 23,648 |
| [40-M](out/length-price/40-M.png) | 5,263 | 5,293 | 18,670 | 18,672 |
| [40-Q](out/length-price/40-Q.png) | 3,660 | 3,690 | 13,326 | 13,328 |
| [40-H](out/length-price/40-H.png) | 2,724 | 2,754 | 10,206 | 10,208 |

After [setup](README.md) and the opening and payload tests,
run `PYTHONPATH=.deps:. python3 -B length_price.py`. See the
[replay](out/replay-length-price.txt) and the independent
[zero-block parity check](ZERO_BLOCKS.md).
