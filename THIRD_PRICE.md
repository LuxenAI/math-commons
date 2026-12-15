# A third unit of excess brings the minimum down to 361 bits

Use the [direct-exit family](DIRECT_PRICE.md). In the forward
interval the shared Hanzi middle dot is followed by further shared
Hanzi if desired, then one declared single-byte assignment C to
alignment. Allow ASCII. On C alone count d, the number of excess base
bytes less the eligible two-byte base words. Nothing limits the prefix
d. The comparison fixes text, payload bytes and error correction.

**At d ≤ 3 the exact minimum for a full spelling is 361 bits for
versions 1–9, 381 for 10–26 and 385 for 27–40.** At d ≤ 2 the
corresponding minima are 881, 901 and 905. The two examples have
different payloads. This is a statement about minima over families.

| Level | Previous version capacity | Expanded version | Expanded bits | Optimal base version | Base bits |
|---|---:|---:|---:|---:|---:|
| L | 272 | 3 | 361 | 5 | 776 |
| M | 352 | 4 | 361 | 6 | 776 |
| Q | 272 | 4 | 361 | 8 | 776 |
| H | 288 | 5 | 361 | 9 | 776 |

## Why the last 15 words do not give the cheapest symbol

The [local bound](ROUND_PRICE.md) permits 15 words including ASCII
at this d. The complete optimum uses **22**. Its prefix needs only
94 bits at narrow widths. Proving there is no better combination
requires pricing every affordable way to reach a candidate ending.

First exclude d below three on C by the two-unit result. Only page
22 can have d = 3 by the adjacent-pair check. Reserve the S opening
and the dot, then a C opening. Before S another declared group is
needed. A positive start in S strands AE or B1 and cannot reach
the dot, as checked in [the start classification](NARROW_L.md).
An earlier opening costs at least the cheaper of one Hanzi cell
with its opening and a multibyte Byte word with its opening. The
last column subtracts these minimum charges from the ceiling.

| Versions | Ceiling | Earlier group | S and C openings with dot | Remaining bits |
|---|---:|---:|---:|---:|
| 1–9 | 360 | 40 | 65 | 255 |
| 10–26 | 380 | 43 | 75 | 262 |
| 27–40 | 384 | 45 | 77 | 262 |

## From minimum cost to a complete list of queues

Run the [reverse passes](ROUND_PRICE.md) in bits through 262. Keep
literal low bytes. All bytes in every possible C base word are at
least 64. When working backward, the only ASCII letters are therefore
in 64–127. A rotation of A–Z costs at least five bits even with
Alphanumeric mode and a free header. Other possible ASCII costs eight.
Digits cannot occur. Every non-ASCII C word costs eight. Every complete
pass costs at least eight, so at most 32 heights including zero suffice.

The minimum matrix for each height gives the cost of finishing a
partial derivation with specified endpoints and d. To recover every
feasible output, take each root, height and join state. Try every
replacement and every allocation of the remaining d to its children.
Recurse on the children in order. Reserve the minimum matrix cost
of the remaining children. Keep all resulting pairs U,V of untouched
and rewritten letters, with the least price for each pair. This last
reduction is valid because concatenation and rotation use only U,V,
the fixed automaton endpoints and d. Each call checks that the least
recovered price equals its matrix entry. At height zero try every
permitted single replacement or the untouched letter. Induction
therefore includes every affordable rotated queue.

The check leaves 85 intact and six split queues. The cheapest C
costs are 112 and 176 respectively. The observed intact forms have
one dot pair at the end or one followed by the ASCII byte 7D.
In the latter case charge another eight bits for rotating 7D before
C and place it first among the residual bytes behind the dot's base
word when reversing. Each split queue contains A4 followed by two
shared words. Invert these as in [the two-unit proof](DIRECT_PRICE.md).
The checker asserts these forms for every entry.

## Meeting the prefix searches

Work from both ends of the portion before the dot. Allow free
ASCII rotations here. The forward table includes every positive
start and strict crossing, and the reverse table starts at all
possible queues immediately before the dot. For each such queue
take the largest remaining allowance from the suffix calculation.
Allow unlisted UTF-8 identities in both directions and use the
12-bits-per-pending-byte lower bound.

At a common queue, combine costs. On equal assignments deduct
one declaration. If the mode also agrees deduct its data header.
The tables otherwise charge all headers. The forward table stops
at F bits. At remaining allowance L on the reverse side with next
mode m, stop after checking the join whenever

    L + 12 + header(m) ≤ F.

Indeed any affordable forward part could then cost at most F even
before merging. Otherwise extend in reverse, explicitly checking
the initial word as well. At equal queue and right-hand label,
a greater remaining allowance dominates. This argument permits a
different split point on every path.

| Versions | Affordable C entries | Pre-dot queues | F | Forward states | Reverse states |
|---|---:|---:|---:|---:|---:|
| 1–9 | 86 | 237 | 117 | 38,216 | 1,365,710 |
| 10–26 | 91 | 258 | 129 | 57,280 | 717,133 |
| 27–40 | 91 | 258 | 131 | 57,280 | 706,913 |

No join reaches any ceiling. No search uses a state-count cutoff.

## Equality

Use the same seven characters `”±ˇĄ·‘”` and first three segments
as the [881-bit example](DIRECT_PRICE.md). Append the following
22 bytes on ECI 22, interpreting them as Windows-1251.

    a4a1a1a7a4a1a1c3a1a1d3a1a1e3a1b0a1c0b1c1d19f

The narrow price is 54 + 40 + 67 + 24 + 176 = 361. Direct matching
verifies d = 3 on the final assignment. One full input of 29 Unicode
scalars and 34 bytes works in all four rows. The expanded prices also
meet the independent fixed-input projection. The matched base spelling
certifies the constraint. The table uses the separately optimized
base spelling.

Run `python3 third_price.py` and `python3 third_witness.py` after
the [two-unit checks](DIRECT_PRICE.md). The latter emits the four
pairs of optimized symbols plus the matched spellings in
`out/third` and verifies both readers. This is a derivation for the
paired grammars. Historical priority remains open.
