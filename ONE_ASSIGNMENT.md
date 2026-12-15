# A sharp bound in both directions after shared Hanzi

Fix the [paired Model 2 grammars and decoder contract](README.md).
The comparison preserves Unicode text, raw bytes and correction level.
Pick an exceptional U+00B7 in explicit shared Hanzi S. Scan in the
direction that makes the expanded bytes lead on both sides of this
dot, using the [positive interval](ONSET.md) up to its first
alignment or crossing. After the dot allow further S, then **one
declared assignment of any kind**. That assignment can use all its
permitted modes. In reverse allow a further unmarked Latin-1 ending
at the physical start of the symbol. ASCII rotations are allowed.
There is no restriction on earlier labels or on excess base bytes.

The minimum **complete expanded price** in unpadded bits is

| Scan direction | Versions 1–9 | Versions 10–26 | Versions 27–40 |
|---|---:|---:|---:|
| Forward | **283** | **315** | **317** |
| Reverse | **309** | **343** | **345** |
| Either | **283** | **315** | **317** |

These are minima over inputs with the stated encoding pattern.
Each upper bound also holds for a fixed input whose optimum is
certified independently. The [182-bit example](ONSET.md) illustrates
the additional possibilities with further assignment changes.

## Attainment

The [three forward examples](SHORTEST_EXIT.md) suffice. In reverse
the same 19 characters and 25 bytes work at every width. Here they
are in physical order. The first Byte segment precedes any ECI.

| Text | Assignment | Mode | Payload in hex | Narrow bits |
|---|---|---|---|---:|
| Ã | implicit Latin-1 | Byte | C3 | 20 |
| ѓуг§Ф§Р¤§А¤§§ | 22 | Byte | 83F3E3A7D4A7D0A4A7C0A4A7A7 | 128 |
| · | 30 | Hanzi | A1A4 | 41 |
| §Хд | 29 | Byte | A1ECA7B7A7D5 | 72 |
| 亥 | 26 | Byte | E4BAA5 | 48 |

At the transition from S to 22 in reverse, the pending bytes in
scan order are A7 EC A1 A4 A1. The last reverse step consumes the
pending 83 with base C3 83 and expanded C3 in physical order. The
reader tests include the implicit character-set guess.

The optimized base price is 512 bits at narrow widths. At L and M
the version drops from 4 to 3. At Q it drops from 6 to 4 and at H
from 7 to 5. All three expanded prices match the optimizer and the
independent [projection bound](PROJECTION.md). The packing bound
gives 309, 338 and 342, so it proves equality only in the first band.

## Single-byte pages in reverse

The [last-group check](LAST_GROUP.md) excludes strict crossings on a
single-byte page C in both directions. In forward order the
[uncapped proof](SHORTEST_EXIT.md) now applies directly. In reverse
the dot A4 A1 remains intact. No reversed S base word can consume
the A4 with A1 following it. At entry to C we therefore need an
arbitrary prefix, A4 A1 and then zero or more complete reversed S
words or ASCII bytes. The checker recognizes this language with six
states, remembering a possible first byte of the original S word
while reading the pair backward.

If an unmarked word ends the interval, its reverse base and expanded
words must be 83 C3 and C3. There is no earlier unmarked step back
from 83 because that byte is unavailable as Latin-1 under the scalar
restrictions. Nor can 83 alone contain A4 A1. In the relaxed calculation
allow this extra rule throughout C and charge its additional opening
once. The adjacent-pair filter then leaves only pages 7, 21, 22 and 23.

Reverse the bytes in every C base word and run the [same passes](ROUND_PRICE.md)
with the [lower charge W](SHORTEST_EXIT.md). Every root is high.
Every replacement of a high byte contains a high byte, possibly
after a low one, so a complete pass still costs at least eight bits.
The minimum W through 210 bits is 136 on page 22 and 208 on page
7, with no other result. With the extra rule it becomes 112 on 22
and stays 208 on 7. These are necessary prices for relaxed exits.

For each ceiling subtract the C opening and 136, or the C and
unmarked openings and 112, using the larger remaining allowance.
Enumerate the [prefix states](shortest_exit.py) in scan order with
that allowance. Reverse each UTF-8 identity before matching it.
The least prefix found in each band is enough to show that even
with a single opening no more than 210 bits could be spent on C.
Thus the pass cutoff omits no case. Intersect the affordable entry
queues at each prefix price with the suffix calculation using exact
prefix trees. None closes.

| Ceiling | Prefix cap | Least prefix | States | Queues | Tree tests |
|---:|---:|---:|---:|---:|---:|
| 308 | 160 | 121 | 53,254 | 94 | 11 |
| 342 | 178 | 139 | 93,446 | 662 | 18 |
| 344 | 180 | 141 | 91,110 | 642 | 17 |

## Assignments supporting multibyte words

Use x for a base word and y for its expanded counterpart, in scan
order. From a nonempty residual q after the step, the previous
residual must be x followed by q with a suffix y removed. Try
every such match, including overlap with x. Allow free ASCII
rotations. Keep the lowest cost for each residual on the fixed
assignment. Unknown UTF-8 identities cannot start from any of the
terminal queues on 26.

In forward order even allowing crossings the terminal queues are
EF BD and EF on 20, E4 on 29 and none on 26 or 28. Pay eight bits
for the last word and at least the smaller of 13 and eight times
the byte length for each preceding word. Reserve at least 76 bits
for three openings and at least 12 per byte of positive lag for
the earlier data. Also reserve at least 105 altogether before
the final data by the [first-group argument](THIRD_PRICE.md).
Take the larger of these two bounds. Through 390 bits this leaves
40,183 queues on 20 and two on 29. None has even the necessary
intact or split form following S.

In reverse without the unmarked word, [the finite closure](LAST_GROUP.md)
already rules out every multibyte assignment. With that word,
begin from 83. Subtract the least prefix, both openings and the
eight data bits of the unmarked word. At the three proposed ceilings
this leaves at most 143 bits in each band. The same inverse search
visits 1,473 queues on 20 and just 83 itself on each other page.
None contains A4 A1. This completes both directions.

## Replay

After the [earlier checks](README.md), run `python3 one_assignment.py`
and `python3 reverse_witness.py`. Run `python3 shortest_witness.py`
for the forward examples. Images are in `out/reverse` and
`out/shortest`. The proof uses integer prices and finite exhaustive
searches. [Historical priority](PRIOR.md) remains unverified.
