# What would a 28-Q to 26-Q reduction require?

A prefix improvement from version 28 to 26 at Q is impossible
if the C++ reader never completes more than one character ahead
of JavaScript. Thus **11.258139%** is the sharp Q area reduction
under that restriction using the [prefix option](PREFIX_AREA.md).
A [second exclusion](PREFIX_Q_MULTI.md) shows that any
remaining counterexample must include a greater lead and a
packed capital letter in the same disagreement interval. A
[third exclusion](PREFIX_Q_PACKED.md) requires exactly one interval,
a peak lead of four or more, at least 33 non-Byte segments there
and at least two packed capitals on assignment 25. Use the same
fixed text, bytes, correction level and prices
as in the area result.

## Why count non-Byte segments?

Take a cheapest winning plan in the middle width band, with price
Y and r non-Byte data segments. At wide widths the same plan costs
Y + 2r. The previous declared optimizer can pay 12 more to label
the implicit prefix as Latin-1. A new 26-Q fit with an old 27-Q
miss therefore requires

    Y ≤ 6032,  Y + 2r + 12 ≥ 6465,  r ≥ 211.
    Z = 2Y − 51r ≤ 1303,  S = Y − 24r ≤ 968.

Use the [interval decomposition](EARLIEST.md) wherever the two
readers use differing character boundaries. Each interval starts
on 15 with ” and ends on 26 with 亥. Charge the initial declaration
of 15 to the interval even if it was made earlier. No exterior
native identity is possible on either assignment. Thus no data
opening crosses an interval edge.

## Exterior charges

An exterior is the aligned part before, between or after the
intervals. Before reserving a declaration, b Byte segments give at least
**45b − 11** to Z and **24b − 4** to S. Ignore any remaining
declaration costs. Separate at Byte segments and at changes of
assignment, with the latter separation paid by its declaration
(24 in Z, 12 in S). A declaration of 15 reserved for the next
interval cannot pay. If its group contains only packed data,
postpone the declaration until the interval and leave the packed
data on the preceding page. If that page is 25, placing the
packed data there could change the C++ reading. In that case the
preceding aligned group on 25 is empty since there are no Byte or
native identities there and packed ASCII has no one-byte reading.
Remove such redundant declarations first.

To account for a reserved declaration followed by a Byte segment,
one can instead allow another separation for free. This costs at
most 11 in Z and 4 in S for the prefix, as detailed below.

* Combine adjacent equal packed modes. Absorb up to seven endpoint
  digits or fourteen interior digits into adjacent Alphanumeric
  runs. Savings of 16 or 31 header bits cover the increase in
  packed body. In the remaining mixed stretches each end Numeric
  segment contributes at least 35 in Z and 19 in S, an interior one
  at least 81 and 42. Each adjacent Alphanumeric contributes at
  least −9 and −3. A mixed stretch thus has nonnegative charges.
  The negative pure stretches are one digit, one Alphanumeric
  character and two digits, with Z of −11, −9 and −5.
* Between separators, split again at every Hanzi run and every
  Kanji run of length at least two. Each contributes at least
  11 and 7, enough to pay for another piece. The only remaining
  native runs are singleton Kanji on 20. The checker enumerates
  all 13,989 native options and checks each such Kanji is also
  available in Byte on the very same bytes.
* A singleton Kanji and a neighboring one-character packed run
  on 20 take at least 47 bits. Together in Byte they cost 44.
  Two singleton Kanji separated by two digits cost 77, against
  68 in Byte. Both patterns contradict minimality. In a piece
  with m ≥ 1 singleton Kanji, the only negative packed stretches
  are therefore two digits at either end. Its Z is at least
  3m − 10 and its S at least 3m − 2. Without a Kanji use −11
  and −4.
* A Byte segment costs at least 28 and contributes at least 56
  and 28. It pays for one more piece. All the transformations
  fit the count fields at 26-Q and preserve bytes and text.

In particular, the first exterior contains a mandatory high Latin-1
Byte segment. Otherwise the new route was already available. With
k intervals the k+1 exteriors give a total Z of at least
45 − 11(k+1) when no reserved 15 group uses Byte. For each
reserved 15 group using Byte, add at least 45 − 11 = 34 more.
If an aligned copy needs assignment 26 immediately after the
interval, the first group there also contains a Byte segment,
contributing an additional 45. Packed data alone can stay on
the last assignment of the copy. Thus for one interval the
exterior bound is 23 with no join costs, or at least 57 if
either join costs extra. The analogous S bound is 16.

## Charge inside an interval

Apply the full [one-lead search](earliest_dp.py) at middle
widths. The initial charge is 2 × 43 − 51 = 35. Each further
step of price d opening h non-Byte segments contributes
2d − 51h, always positive. Reverse shortest distances prove a
minimum interval Z of **1,061**. Thus two such intervals need
at least 2 × 1061 + 45 − 33 = 2134. For one interval,
r ≤ floor((12064 − 1061 − 23)/51) = 215.

At each charge carry the row of aligned copy prices, using
**wide** count fields. Normalize by its minimum. For the same
graph state and normalized row retain only improvements in
the difference between that minimum and the wide price of
the original interval. A smaller charge with at least this
difference dominates for every continuation. Use the reverse
distances to discard states that cannot finish under the limit.

| Possible extra declarations | Interval Z limit | Maximum aligned excess | Old wide price at most |
|---|---:|---:|---:|
| None | 1280 | −4 | 6032 + 430 − 4 = 6458 |
| One or two | 1246 | −36 | 6032 + 430 − 36 + 24 = 6450 |

The aligned copy can retain the implicit prefix unaltered.
Charge up to 12 per extra declaration at the two joins as in
[the onset proof](EARLIEST.md). Both rows fit 27-Q, a
contradiction. If every interval reaching a lead of two avoids packed data, the
[other proof](PREFIX_Q_MULTI.md) gives Z ≥ 1,281 in each such
interval. Even one gives a total of at least 1,304. Every extra
interval adds at least 1,061 − 11. The 12-Q example has only
one-lead disagreements because its 92 bytes for 51 scalars give a
gap of 41, below the [lead-two minimum of 45](GAP_MULTI.md).

The [replay](prefix_q.py) and [log](out/replay-prefix-q.txt)
give the computation. Run `PYTHONPATH=.deps:. python3 -B prefix_q.py`.
