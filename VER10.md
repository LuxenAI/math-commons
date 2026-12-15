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

All entries are unpadded bits. At M, Q and H version 5 is also the
smallest possible expanded version across all base-version-10 inputs.
The [two-width proof](PRESSURE.md) requires at least 513 bits at M.
A Q input has narrow base price at least 1,057, so the narrow
[staircase](STAIRCASE.md) forces at least 385 expanded bits. At H a
price of 325 or below would allow a base price at most 800 by the
[short table](BOUND352.md). These lower bounds both exceed version 4
capacity. See [the version table](VERSIONS.md) for the cross-input
results. This witness check alone does not settle every price minimum.

## Shorter inputs reaching the same versions

The [version table](VERSIONS.md) uses two newer synthetic inputs at L
and M. They keep the repeated shift and change the end of the sequence.
The L case uses 726 expanded bits with base prices of 1,861 at narrow
widths and 2,185 at middle widths. M uses 608 with base prices 1,464
and 1,721. Run `python3 v10_shorter.py` to verify these pairs. The older
and newer examples have different payloads. For each pair, the full
text and bytes are held fixed between base and expanded.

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
