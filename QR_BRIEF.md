# How small can the QR grid get?

[Interactive chart](out/native-frontier.html) · [Lower bounds](out/native-frontier-bounds.csv) · [659 paired examples](out/native-frontier.zip)

**39-L → 25-L saves 54.26% of grid area**, from 173 to 117 modules
per side before the quiet zone. That is the largest reduction in
this two-reader model. The [grid and bit minima](NATIVE_RECORDS.md)
are proved for all 160 starting versions and correction levels.
Exactly 102 allow a smaller grid.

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
[unrestricted proof](NATIVE_FRONTIER_COUNTS.md) settles 641 of
those prices and 63 of the 102 shortest lengths. The other
lengths are within six characters of the known inputs. At 40-L
the shortest input reaching 26-L is between 507 and 512 characters.

## Scope

Use one Model 2 symbol, explicit character-set declarations and
13,977 eligible native cells. The readers are zxing-cpp 2.3.0
Plain and @zxing/library 0.23.0. Both Java controls change the
middle dot. The [no-dot study](NATIVE_STRICT_TEN.md) covers a
smaller alphabet. General QR text and historical priority remain open.
