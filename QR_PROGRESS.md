# How small can the same QR input get?

[Explore all 160 starts](out/native-prices.html) · [320 PNGs and their inputs](out/native-examples.zip) · [Table](out/native-prices.csv) · [Compare 89 reductions](out/qr-reductions.html)

**All four maximum area savings and version drops are now proved**
in the model below, even when one reader can get arbitrarily far ahead.
The [proof](NATIVE_RECORDS.md) checks 3,120 smaller destinations.

| Fixed input | Aligned → optimized | Bits | Less grid area |
|---|---:|---:|---:|
| [505 cells](out/native-boundary/L-39.txt) | [39-L](out/native-boundary/L-39-aligned.png) → [25-L](out/native-boundary/L-39-best.png) | 21,617 → 10,145 | 54.26% |
| [377 cells](out/native-cut/M-38.txt) | [38-M](out/native-cut/M-38-aligned.png) → [25-M](out/native-cut/M-38-best.png) | 15,941 → 7,839 | 52.07% |
| [277 cells](out/native-short/Q-loop.txt) | [38-Q](out/native-short/Q-loop-aligned.png) → [26-Q](out/native-short/Q-loop-best.png) | 11,409 → 6,029 | 48.74% |
| [228 cells](out/native-short/H-loop.txt) | [39-H](out/native-short/H-loop-aligned.png) → [28-H](out/native-short/H-loop-best.png) | 9,152 → 5,284 | 44.40% |

The last two one-bit exclusions are **37-Q → 25-Q** and **38-H → 27-H**.
The former needs 5,745 bits in a 5,744-bit grid. The latter needs
5,025 in 5,024. At M, moving from 40 to 26 misses by at least seven
bits, so the largest drop is 13 versions.

The [unrestricted table](out/native-records.csv) proves the smallest
version for **143 of 160** starts. Each remaining case spans just
one version. It also proves **58** minimum bit prices. At 40-L,
the best possible price is between 10,411 and 10,475 bits. Both
ends require version 26.

**When C++ can finish up to four characters ahead of JavaScript**,
the two proofs for [versions 1–27](NATIVE_MIDDLE_FOUR.md) and
[versions 28–40](NATIVE_CUT_FOUR.md) give exact bit minima across
eligible inputs for all 160 starting version and level combinations.
102 admit a smaller grid. The first reductions occur at 12-L, 14-M,
17-Q and 19-H. A [26-L example](out/native-middle/L-26.txt)
shrinks from [10,212 bits](out/native-middle/L-26-aligned.png)
to [5,750 bits at 18-L](out/native-middle/L-26-best.png).

The [one-pass solver](NATIVE_SPEED.md) matched all 1,014 reference
plans on 338 inputs. It visited 101,373 states instead of 304,119.
The [small-score study](NATIVE_SCORE.md) includes a 27-L to 19-L
example and two families of repeatable shifts.

The [19-H example](NATIVE_EXAMPLES.md) saves two bits and fills
18-H exactly. A [new encoder shortcut](NATIVE_FAST.md) skipped 150 of 174 full
searches in targeted tests. All 522 width-specific prices matched.
The same [12-cell cycle](NATIVE_NARROW.md) reaches all six formal
rate bounds. Those bounds concern repeated walks before size limits.

## Scope

The records cover 13,977 eligible Kanji and Hanzi cells in one QR
Model 2 symbol. Each pair requires explicit character-set declarations
and preserves the Unicode text, raw C++ bytes and correction level.
The aligned readers agree after each character. The competing readers
must agree at the end. Area omits the quiet zone. The examples are
synthetic. The pinned readers are zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0. Both Java controls change · to ・ on all four
pairs above. The [prior implementation comparison](NATIVE_FAST.md#implementation-comparison)
does not establish historical priority.
