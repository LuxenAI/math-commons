# How small can the QR grid get?

[Interactive chart](out/native-frontier.html) · [Lower bounds](out/native-frontier-bounds.csv) · [659 paired examples](out/native-frontier.zip)

[Compare bit savings and grid sizes](out/native-savings.html) · [Proof and replay](NATIVE_MAX_SAVING.md)

The largest saving is **12,708 unpadded bits**. At 40-L a
547-character input drops from 23,647 to 10,939 bits and fits 26-L.
The bit and grid objectives agree at 50 of the 102 starts with a
smaller grid. They conflict at 52. The [last case](NATIVE_SAVING_COVER.md),
38-H, loses exactly four bits of saving on its smallest grid.

**39-L → 25-L saves 54.26% of grid area**, from 173 to 117 modules
per side before the quiet zone. That is the largest reduction in
this two-reader model. The [grid and bit minima](NATIVE_RECORDS.md)
are proved for all 160 starting versions and correction levels.
Exactly 102 allow a smaller grid. The [winner counts](NATIVE_TIES.md)
are complete for all 102. In 52 cases just one input achieves the
lowest price. At 13-L exactly eight inputs reach 12-L at 2,721 bits.

For 39-L → 25-L the shortest input is **498 characters**. Each
entry below is optimal even if one reader gets arbitrarily far
ahead. These can be different inputs. Each comparison preserves
Unicode text, raw C++ bytes and correction level between encodings.

| Character limit | Minimum bits | Spare bits |
|---:|---:|---:|
| 498 | 10,196 | 12 |
| 501 or 502 | 10,157 | 51 |
| 503 | 10,125 | 83 |
| 504 or more | 10,124 | 84 |

## What the new bound proves

For a shifted input of n characters at middle count widths, the
saving is [at most 25n − 1,967 bits](NATIVE_GAIN.md). A verified
89-character example saves exactly 258 bits. The shortest inputs
that save a version are 82 characters at L, 84 at M, 83 at Q and
84 at H. The proof checked 561,139,971 search labels.

Two searches agree on all 743 tested character limits when the
reader lead is at most three completed characters. The
[unrestricted proof](NATIVE_FRONTIER_COUNTS.md) settles 724 of
those prices and 88 of the 102 shortest lengths, using a
[disk-backed search](NATIVE_DISK.md). The other lengths are within
five characters of the known inputs. At 40-L the shortest input
reaching 26-L is between 508 and 512 characters.

A [direct formula](NATIVE_FRONTIER_FORMULA.md) reproduces all 845
lower endpoints. It uses a [bound on Kanji runs](NATIVE_KANJI_CREDIT.md)
that proves 37-Q → 26-Q at 256 characters fills all 6,032 bits.

At each length from 83 onward, the [middle-width saving](NATIVE_SAVING_PERIOD.md)
has a twelve-character pattern. The formal maximum increases by
300 bits every twelve cells. A 275-cell example saves 4,874 bits,
from 10,895 at 26-L to 6,021 at 19-L. [All 48 pairs](out/native-saving-period.zip)
are checked at the last length for their remainder and correction level.

## Without the middle dot

In the smaller alphabet a [sharp length bound](NATIVE_STRICT_SUM.md)
holds [without limiting reader lead](NATIVE_SUM_GLOBAL.md). The number of characters
plus the number of adjacent pairs in the same native mode must be at
least 101 for a shift. Exactly 29 of 447,676,416 texts attaining 101
allow a smaller symbol. All go from 19-Q to 18-Q, saving six bits
and 8.42% of grid area. [Download all 29 pairs](out/native-strict-sum.zip).

The [first grid reductions](NATIVE_STRICT_LEVELS.md) occur at
character-plus-repeat totals of 104 for L, 103 for M, 101 for Q and
103 for H. Through 104 the two counting methods agree on all
1,801,702,146 winning text and byte pairs.

At lead three the [price search](NATIVE_STRICT_DEEPER.md) now proves
77 of 97 shortest lengths. A 230-character example attains two lower
bounds, 7,846 bits at 25-M and 8,290 bits at 32-Q.

## Scope

Use one Model 2 symbol, explicit character-set declarations and
13,977 eligible native cells. The readers are zxing-cpp 2.3.0
Plain and @zxing/library 0.23.0. Both Java controls change the
middle dot. The [no-dot study](NATIVE_STRICT_DEEPER.md) covers a
smaller alphabet. General QR text and historical priority remain open.
