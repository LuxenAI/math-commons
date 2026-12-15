# The version 10 width change

The original four synthetic pairs in `v10.py` reduce a base version 10 symbol
to version 5 at the same correction level with identical Unicode text
and complete payload bytes. Their sides change from 57 to 37 modules.
This saves 1,880 modules, or 57.86% of the grid excluding the quiet zone.

| Level | v9 capacity | Base at v9 widths | v10 capacity | Base at v10 widths | v4 capacity | Expanded at v5 | v5 capacity |
|---|---:|---:|---:|---:|---:|---:|---:|
| L | 1,856 | 1,872 | 2,192 | 2,153 | 640 | 773 | 864 |
| M | 1,456 | 1,472 | 1,728 | 1,698 | 512 | 643 | 688 |
| Q | 1,056 | 1,068 | 1,232 | 1,230 | 384 | 494 | 496 |
| H | 800 | 808 | 976 | 964 | 288 | 363 | 368 |

All entries are unpadded bits. At all four levels version 5 is also the
smallest possible expanded version across all base-version-10 inputs.
The [header and interval proof](NARROW_L.md) requires at least 641
bits at L, one more than version 4-L holds.
The [two-width proof](PRESSURE.md) requires at least 513 bits at M.
A Q input has narrow base price at least 1,057, so the narrow
[staircase](STAIRCASE.md) forces at least 385 expanded bits. At H a
price of 325 or below would allow a base price at most 800 by the
[short table](BOUND352.md). These lower bounds both exceed version 4
capacity. See [the version table](VERSIONS.md) for the cross-input
results. This witness check alone does not settle every price minimum.

## A 350-bit H example with a Big5 segment

The [new H input](v10_big5.py) has 26 Unicode scalars and 32 prescribed
bytes. The text below is synthetic. The four rows concatenate directly.

| Text | ECI and mode | Payload bytes in hex | Bits including headers |
|---|---|---|---:|
| ط | 26 Byte | D8 B7 | 40 |
| ·‘ | 30 Hanzi | A1 A4 A1 AE | 54 |
| 丑恕‘ | 28 Byte | A4 A1 AE A4 A1 A5 | 72 |
| €Ў„€ЎцЎіЎГЎУЎг°°ААРЏ | 22 Byte | 88 A1 84 88 A1 F6 A1 B3 A1 C3 A1 D3 A1 E3 B0 B0 C0 C0 D0 8F | 184 |

At a narrow width each ECI declaration takes 12 bits and each
Byte header takes 12. Hanzi has a 16-bit header and costs 13 bits per
cell. Thus the total is **40 + 54 + 72 + 184 = 350**. After two scalars
the expanded spelling is ahead by A1 A4. After the next scalar it is
ahead by A4 A1 AE. Three Big5 words leave A4 A1 A5 for the Windows-1251
segment to absorb. The two paths end at the same byte offset.

For this input the base prices at the two widths are **805 and 973**.
The first exceeds the version 9-H capacity of 800 by five bits.
The second fits in version 10-H with three bits to spare.
The middle plan has 20 Byte, two single-cell Hanzi and one Kanji
segment. Repricing at narrow widths and switching each singleton
Hanzi to Byte saves 8 × 20 + 2 × 3 + 2 = 168 bits.

Run `python3 v10_big5.py` to check the factorization, prices, both
readers and the independent 350-bit [projection](PROJECTION.md).
The [cross-input proof](H350.md) also excludes any lower price
across all version 10-H inputs in these grammars. The 354-bit example below uses different text and
bytes. Each comparison keeps the full payload and H correction fixed.

## Earlier inputs reaching the same versions

The first improvements in `v10_shorter.py` used a repeated shift,
reaching 726 bits at L and 608 bits at M. The next family improved all four
levels. It still supplies the L, M and Q [version table](VERSIONS.md) entries.

| Level | Text length | Bytes | Ordinary Hanzi | CP1251 tail | Narrow base | Middle base | Expanded |
|---|---:|---:|---:|---:|---:|---:|---:|
| L | 55 | 83 | 26 | 27 | 1,859 | 2,187 | **687** |
| M | 44 | 63 | 17 | 25 | 1,459 | 1,727 | **554** |
| Q | 32 | 52 | 18 | 12 | 1,058 | 1,231 | **463** |
| H | 24 | 35 | 9 | 13 | 806 | 956 | **354** |

The expanded prefix ط· consumes D8 B7 A1 A4, while the base has used
only D8 B7. A single ordinary Hanzi segment leaves seven bytes pending at L and M.
At L these are EC E4 DD A1 AE C0 A1. At M they are F6 A1 EC A1 AE C0 BC.
The shorter Q and H sequences each leave four bytes, A1 A5 A1 E3
and A1 A6 A1 DC respectively. The Windows-1251 tail resolves the difference. For n ordinary cells
and t tail bytes the price is 40 + 41 + (28 + 13n) + (24 + 8t).
The base uses 36 Byte segments, 13 Hanzi segments including 12
singletons, and one Kanji segment at L. Thus changing widths saves
8×36 + 2×14 + 12 = 328 bits. At M it saves 8×30 + 2×10 + 8 = 268.

At Q it saves 8×19 + 2×8 + 5 = 173. At H it saves 8×17 + 2×5 + 4 = 150.
The H text contains both U+3000 and a final U+00A0. Both are significant.

Run `python3 v10_further.py` for L and M and `python3 v10_qh.py` for Q
and H. The scripts check these equalities, independent
price certificates and both readers. These are different synthetic
inputs from earlier examples. Within each comparison the text, raw
bytes and correction level are fixed. Only the fixed-input minima
are claimed here.

## Why both width tests matter

Write x for the minimum base price at version 9 widths and z for the
minimum at version 10 widths. A version 10 input must have
`C9 < x ≤ z ≤ C10`. In the four middle-width minimizing plans, let B
count Byte segments, H count Hanzi segments and h count one-cell Hanzi
segments. All Hanzi are under declaration 29. Copy the plan at narrow
widths, saving 8 bits per Byte and 2 bits per Hanzi header. For one
cell the 29-bit narrow native segment can use 28 bits as Byte under
the same assignment. Consequently

    8B + 2H + h ≤ z − x < C10 − C9.

The first inequality is tight on all four examples. The respective
triples (B,H,h) are (28,19,19), (23,14,14), (18,8,2) and (18,4,4).
For Q the entire width increase is 162 bits and only two bits remain
at version 10. Reusing the number of Byte segments from the narrow
optimum would miss the effect of changing modes at version 10.

## How the examples were found

A base word x and an expanded word y for a scalar can differ. When
expanded bytes lead by q, a legal step satisfies `q+y=x+r`, leaving
new unmatched bytes r. A search can therefore build a prefix forward
from the first mismatch and a suffix backward from alignment. Both
must reach the same pending bytes when read in the same direction.

* The L and M prefixes reach the one-byte residual E3. For 蜚, the
  expanded Hanzi word is F2 E3 and the base Big5 word is E3 F2. For
  沣 both use E3 E3. Each leaves exactly E3 pending again. Alternating
  these scalars forces frequent base assignment changes while the
  expanded spelling stays in one native segment. The block lengths
  used are 39 and 29.
* For Q and H, start with D8 B7 for ط followed by the shared Hanzi
  A1 A4 for ·. The base prefix has consumed only D8 B7. Continue in
  ordinary Hanzi and close with CP1251. The Q prefix uses 21 ordinary
  cells and reaches E8 A1 A1 C0 A1 EC, with an 11-scalar tail. The H
  prefix uses six and reaches A1 A1 B1 C0 A4, with a 19-scalar tail.
  The full expanded cost is 133 plus 13 per ordinary cell and 8 per
  tail scalar.

After the setup in README.md, run `python3 -B v10.py`. Both symbols
of each pair are rendered and decoded with both pinned readers.
`cuts.proofs` checks base minima at both widths. `projection.floor`
certifies expanded prices for the fixed inputs in the wider reader
model. The constructions and arithmetic are independent of whether
the search that found them explored every possible path.
