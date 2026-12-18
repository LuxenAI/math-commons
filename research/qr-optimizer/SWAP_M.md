# The two segment orders separate at M

The order achieving [460 bits at Q](HANZI_SWAP.md) needs **at
least 555 bits at M** whenever the optimized base first fits 10-M.
The alternative order UTF-8, shared Hanzi, ordinary Hanzi, single-byte
page reaches [554 bits](554_M.md). Thus the former cannot match the
latter's best example at M. The two inputs may differ. Every comparison
fixes text, all raw bytes, correction level and the reader contract.

Use the [C G S U family](SWAP_PRICE.md) in full, with a middle dot
in S. The four segments use one declared single-byte page, ordinary
Hanzi, shared Hanzi and UTF-8 in that order. ASCII can occur in
the Byte segments and extra ASCII-only segments may occur at the
ends. The claim concerns the price of such a spelling. It gives no
universal 555-bit lower bound and does not claim attainment at 555.

## Arithmetic at the new capacities

Set x=1,457 and z=1,728. Assume the expanded price is at most 554.
Use m C words, n combined Hanzi cells, b UTF-8 bytes and s UTF-8
scalars, counting only non-ASCII. Write N=m+2n+b and T=m+n+s.
The four openings cost 104 bits. The [alignment argument](SWAP_PRICE.md#2-alignment-can-occur-only-on-the-outside)
does not depend on the level. It permits aligned ends and requires
a strict lead over the remaining interior cuts.

**Without ASCII**, there are 776 count profiles after the Byte
copy and rounded width checks. The [bound from the position of
the dot](DOT_REACH.md) removes both profiles with b>24. Hence
the active suffix has b≤24 too. In the ordinary run, count any
deleted end bytes as extra C words. For an implicit Latin-1
discount, reserve one such word by replacing (554,x,z) with
(546,x−20,z−28). This is exactly the [aligned end relaxation](SWAP_PRICE.md#4-aligned-ends-without-ascii).
The second arithmetic run has 574 profiles and b≤24.

The C++ search applies the rounded condition to both runs with
their respective thresholds. To justify this after removing
aligned words, let l be the deleted byte count and I be 0 or 1
according to the discount. Subtract 8l+24g−12I and 8l+32g−12I
from the two original thresholds, with g the number of high
end pieces. Their combined contribution to four times the narrow
threshold minus three times the middle threshold is 8l−12I.
The adjusted counts give the same test by adding l−I fictitious
C words and lowering the thresholds by 20I and 28I. The joins
change the narrow price by multiples of 24, leaving its residue
modulo three unchanged. Each aligned C word is a singleton and
each aligned U word uses its unique UTF-8 assignment. Thus no
deleted word contributes a native pair. Bounding remaining
eligibility by the active excess suffices.

**With ASCII**, let q=554−104−13n−8(m+b). Requiring q≥8 and
8N+24T+q≥x leaves 1,782 count profiles. All have at least
14 C words and at most 24 U bytes. Applying the smaller of the
two [implicit copy bounds](SWAP_PRICE.md#with-ascii) gives at
most 1,215 bits. This rules out an implicit middle optimum.
The first active C word needs no extra opening for ASCII on its
left when the omitted prefix contains only ASCII. In that case
all 14 or more C words remain active. The [width difference
test](SWAP_PRICE.md#5-aligned-ends-with-arbitrary-ascii) therefore
applies unchanged with 554 in place of 459.

## Exhaustion and controls

For each threshold enumerate all UTF-8 suffix counts up to 24
bytes, then S, G and all 19 choices of C. The transitions,
two prices, queue rules, pruning and end accounting are as in
[the Q proof](SWAP_PRICE.md). No beam selection or additional
limit on the lead occurs in these runs. Since each native cell
adds at most one pending byte, b−s+n bounds the queue. The
arithmetic checks the array limits independently. Empty layers
need no further processing.

| Case | Nonempty UTF-8 layers | C state visits | Terminal contacts |
|---|---:|---:|---:|
| 554 without ASCII | 53 | 7,542,144 | 0 |
| 546 after reserving Latin-1 | 47 | 1,121,122 | 0 |
| 554 with ASCII | 47 | 3,828,532 | 0 |

A raw contact would invalidate this exclusion method even if the
final threshold test rejected it. Each run ends with zero.

Run `python3 swap_m.py` after setup. The replay checks the
[dot bound](dot_reach.py), regenerates the word and pair tables,
builds the C++ search and checks the layer and terminal counts.
Use `python3 swap_price.py` for the two positive Q controls in
the same engine, and `python3 v10_554.py` to verify the alternative
M example with both readers. The negative runs appear in
`out/replay-swap-m.txt`.
