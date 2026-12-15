# Three spare bits are the most possible at 26-H

Use the [two-version comparison](GAP_TWO.md) with the same clean
alphabet, declared paired grammar and two pinned readers. At level H
let K = 39, the smallest excess of raw bytes over Unicode scalars
that allows a two-version drop. Then the smallest attainable
paired price in such a reduction is **4,765 unpadded bits**.

The [expanded](out/gap-h/previous.png) and [paired](out/gap-h/paired.png)
images use 5,025 and 4,765 bits. The first misses 27-H by one bit.
The second fits 26-H with three bits left. Both readers returned the
same 503 scalars at H, and the C++ reader also returned the same
542 bytes. The grid drops from 129×129 to 121×121. This improves
the earlier 4,767-bit construction with a different input. Priority
and compatibility with other readers are unverified.

## A bound adapted to the two widths

At K = 39, away from the 26 to 27 boundary, the [maximum saving
at equal widths](GAP_SAVINGS.md) excludes two versions at H.
At the remaining boundary Y is the paired price with middle
headers and X is the minimum expanded price with wide headers.
Necessarily Y ≤ 4,768 and X ≥ 5,025.

For the aligned copy measure 47 times the wide price less 49
times the paired price. The coefficients come from the 94
middle bits used by seventeen Numeric digits followed by one
Alphanumeric letter. Widening the two headers adds four bits
and 47 × 4 = 2 × 94. Hence that pair contributes exactly zero.

There is just one interval of disagreement, with byte excess h
between 30 and 39. The [normalized cost recurrence](gap_savings.py)
also stores the parity of C − Y on this interval. Here C is
the aligned copy price on the exact JavaScript word boundaries.
Adding the difference of the two incremental costs modulo two
preserves all continuation choices. These are the maxima.

| Interior h | Even C − Y | Odd C − Y |
|---|---:|---:|
| 30 through 37 | −1,902 | −2,343 |
| 38 | 94 | −347 |
| 39 | 2,090 | 1,649 |

## A packed stretch contributes at most 56

Copy all aligned exterior segments across the width change.
A Byte segment contributes at most −56, a native segment at
most 40, and an ECI declaration −24. As in [the crossing
proof](GAP_TWO.md), combine adjacent packed modes and absorb
short Numeric segments at middle widths. The price Y can only
fall. Write N for Numeric and A for Alphanumeric.

A lone packed segment contributes at most 54. In a mixed stretch
an A contributes at most 52. A terminal N of at least nine digits
contributes at most 2. An internal N of at least seventeen digits
contributes at most −52.

Three shorter cases remain. Absorb each into A only in the wide
copy. The saved headers are 18 at an end and 35 internally. The
added body costs at most ceil(11n/2) − ceil(10n/3). These savings
can be added even when the merged regions overlap because joining
the A bodies can only reduce the sum of the rounded costs.

| Digits | Charge before absorption | Wide bits saved at least | New charge at most |
|---:|---:|---:|---:|
| 8 at an end | 8 | 1 | −39 |
| 15 inside | −38 | 2 | −132 |
| 16 inside | −46 | 1 | −93 |

Pair each internal N with the next A. At most one A and two end
N segments remain, giving 52 + 2 + 2 = 56. If any of the three
wide-only absorptions is used this bound improves by at least 41.

## Restoring the joins

Allow one packed stretch on either side. Each further stretch
has a separating Byte or native segment. A Byte segment pays for
the next stretch completely. Each native adds at most 40 + 56
and consumes a unit of K − h.

If h < 39, allow two extra declarations and up to nine exterior
native segments. The total is at most

    94 + 2 × 49 × 12 + 112 + 9 × 96 = 2,246.

The required charge is at least 47 × 5,025 − 49 × 4,768 = 2,543.
Hence h = 39 and all exterior words have one byte. Initial suffix
ASCII can move from assignment 26 to 29 as in the [gap
proof](GAP_SAVINGS.md), so no suffix declaration is needed.
If a prefix declaration on 15 already paid for the paired opening,
allow 49 × 12 for its reuse. Such a prefix must contain at least
one actual declaration contributing −24. Without reuse the
allowance can only fall. Consequently

    47X − 49Y ≤ 2,090 + 588 + 112 − 24 = 2,766.

This inequality also holds for the price of the particular aligned
copy used in the bound, including any redundant openings charged
at the joins. It implies Y ≥ 4,764. Even at Y = 4,768 the copy
fits 28-H.

## Excluding the last bit

At Y = 4,764 the required charge is 2,739, leaving 27 units.
A wide-only absorption would save at least 41 units, one bit
of excess in the copy would consume 47 and one bit saved in
middle normalization would consume 49. All three are impossible.
The charged copy must cost exactly 5,025 and the paired price
stays 4,764. All exterior header changes and join credits are
even. Hence the interval difference is odd. The odd row would
have to reach 2,739 − 676 = 2,063. Its verified maximum is
1,649. This proves the lower bound.

## Construction and replay

The attaining interval uses 43 scalars and 82 bytes. Its standalone
copy price is 1,601 at wide widths and its paired price is 1,493
at middle widths. Adding Ą on C0 before it yields 1,641 and 1,521.
An [independent cut calculation](cuts.py) and the [block
verifier](transfer_floor.py) check these prices.

For the exterior take groups of nine zeros, A and nine more zeros.
Separate groups with a lowercase a, which requires Byte mode.
The [generator](gap_h.py) places the groups before and after the
interval, inserting three additional changes of assignment in
the prefix. A separate partition calculation considers every cut
of the six ASCII regions, even allowing a free Byte header at any
edge touching a non-ASCII word. The ASCII prices are 3,264 and
3,124. Three declarations and three single-byte segments add
120 bits in both widths. The unrestricted searches on the complete
input confirm the sums and emit the images for both readers.

After [setup](README.md) and the [gap checks](GAP_TWO.md), run
`python3 -B gap_h.py`. See the [log](out/replay-gap-h.txt) and
the complete [expanded](out/gap-h/previous.txt) and
[paired](out/gap-h/paired.txt) plans.
