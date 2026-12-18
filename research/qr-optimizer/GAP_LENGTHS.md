# Shortest two-version reductions at the minimum byte gap

For each correction level, first minimize K, the excess of raw
bytes over Unicode scalars, among [two-version drops](GAP_TWO.md).
Then minimize the scalar count. These minima hold across all
Model 2 versions under the clean alphabet and pinned grammars
of that proof. The scalar count and byte count minimize together
because K is fixed.

| Level | K | Minimum scalars | Bytes | Expanded → paired | Unpadded bits |
|---|---:|---:|---:|---|---:|
| L | 39 | 58 | 97 | [11](out/gap-lengths/L-previous.png) → [9](out/gap-lengths/L-paired.png) | 2,194 → 1,856 |
| M | 41 | 46 | 87 | [11](out/gap-lengths/M-previous.png) → [9](out/gap-lengths/M-paired.png) | 1,736 → 1,449 |
| Q | 42 | 53 | 95 | [15](out/gap-lengths/Q-previous.png) → [13](out/gap-lengths/Q-paired.png) | 2,089 → 1,931 |
| H | 39 | 489 | 528 | [28](out/gap-h-length/4768-previous.png) → [26](out/gap-h-length/4768-paired.png) | 5,025 → 4,768 |

Within each row the complete text, raw bytes and correction level
stay fixed. Both readers accepted the images. The rows are separate
inputs. This is a bound for the named reader versions and grammars.
Historical priority remains open.

## Best lengths and prices together

At M and Q these shortest inputs also attain the [minimum
prices](GAP_LMQ.md). The other levels have a tradeoff. Here are
all undominated pairs of scalar count and paired price at their
respective K values.

| Level | Scalars | Bits | Spare |
|---|---:|---:|---:|
| L | [58](out/gap-lengths/L-paired.png) | 1,856 | 0 |
| L | [60](out/gap-lmq/L-paired.png) | 1,852 | 4 |
| H | [489](out/gap-h-length/4768-paired.png) | 4,768 | 0 |
| H | [490](out/gap-h-length/4767-paired.png) | 4,767 | 1 |
| H | [498](out/gap-h-length/4766-paired.png) | 4,766 | 2 |
| H | [499](out/gap-h-short/paired.png) | 4,765 | 3 |

The [H length proof](GAP_H_LENGTH.md) gives the four sharp
limits including the three-bit change. The rest of this proof
covers L, M and Q.

## A scalar costs at most 40 bits plus its extra bytes

By the [gap proof](GAP_SAVINGS.md) any improving plan at these
K values has a single interval of disagreement and a declared
aligned copy of each JavaScript word. A Byte spelling of length
l costs at most 12 + 20 + 8l including a fresh declaration.
Native words have two bytes and even the widest Hanzi header
with declaration and payload costs 45 bits. Packed words are
cheaper than 40 each. Thus a declared copy of m scalars exists
for at most

    40m + 8K.

For any input shorter than the claimed minima, this rules out a
two-version improvement at destination 26. At all destinations
except 9 and 26, use the [equal-width maxima](GAP_SAVINGS.md)
to compare adjacent capacities. At Q the first winning destination
is already above 9. Together these checks leave only 9-L, 9-M
and 13-Q respectively.

Let h, n, x and y denote the disagreement interval's byte excess,
scalar count, aligned copy price and paired price. Use the copy
headers one version above the destination and paired headers at
the destination. With s exterior scalars we have

    X ≤ x + 40s + 8(K − h),

where X is the minimum expanded price at the upper widths. This
inequality pays for every exterior declaration even if one can
be reused. A nonempty exterior costs at least 18 paired bits,
and at least 25 when it contains a word with two bytes.

## Interior enumeration

Apply the [threshold recurrence](gap_frontier.py) of the
[price proof](GAP_LMQ.md). A breadth-first search retains the
shortest visit at each state and price pair. Every edge adds
one scalar and all further prices depend only on the stored state.

At L and M keep both prices through y = 1,856. The [crossing
bound](GAP_TWO.md) gives the required minimum 4x − 5y by
subtracting the exterior allowance from the score needed to
miss the next version.

| Level | h | Required X | Maximum Y | Least 4x − 5y |
|---|---:|---:|---:|---:|
| L | 39 | 2,193 | 1,856 | −568 |
| M | 40 | 1,729 | 1,456 | −496 |
| M | 41 | 1,729 | 1,456 | −424 |

At L, smaller h contribute at most −674 + 132. At M, h ≤ 39
give at most −523 + 132. Neither suffices. The replay uses
259,138 labels and 3,649 terminal triples, including those
that exceed M capacity.

At 13-Q both prices use middle headers. We need X − Y ≥ 137.
The [interval table](out/replay-gap-savings.txt) through h = 40
gives at most 88 + 24 = 112. For h = 41 the interior x − y
must reach 113, and at 42 it must reach 125. The replay keeps
902,183 labels and 5,918 terminal triples through y = 1,952.

The [verifier](gap_lengths.py) uses the scalar inequality at
each triple and adds at least K − h exterior scalars in these
cases, since K − h is zero or one. The resulting minima are
58, 46 and 53. Each has a matching example.

## No spare bit at L through 59 scalars

Suppose a plan uses at most 59 scalars and Y ≤ 1,855. The
required crossing score is −503. Without the reused declaration,
or with an unpaid Byte immediately after 亥, the upper bound is
at most −523 + 12. Thus the [same normalization](GAP_LMQ.md)
applies. Let b count exterior Byte segments, p packed segments
and W their narrow cost with all declarations, including the
reused one. We have

    32b + 16p ≤ W ≤ 1,855 − y + 12,
    2,193 ≤ x + W + 8b + 2p.

If p = 0 then W = 32b + 8(s − b). More generally the first
scalar in a packed segment costs at most 21 middle bits after
moving declarations to Byte segments. Each additional scalar
in any segment adds at most eight. Hence

    2,193 ≤ x + 40b + 21p + 8(s − b − p).

Enumerate 1 ≤ s ≤ 59 − n and all b ≥ 1, p ≥ 0 with b + p ≤ s.
Only two rows survive. Both have x = 1,573, n = 43, s = 16,
b = 15 and p = 1. Their y values are 1,363 and 1,366.
The packed singleton would fold into a neighboring Byte. Its
only other position is an isolated suffix. Append that letter
to 亥 on 29, paying at most five for its conversion and eight
for the letter. Then X ≤ 1,573 + 600 + 13 = 2,186, impossible.
The 60-scalar example already reaches the price floor.

## Replay

After [setup](README.md) and [the price checks](GAP_LMQ.md),
run `python3 -B gap_lengths.py` and `python3 -B gap_h_length.py`.
See the [L, M, Q log](out/replay-gap-lengths-min.txt) and the
[H log](out/replay-gap-h-length.txt). Every plan includes its
text and raw bytes, for example the [53-scalar Q input](out/gap-lengths/Q-paired.txt).
