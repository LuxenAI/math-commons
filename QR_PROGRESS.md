# How small can the same QR input get?

[Explore all 160 starts](out/native-prices.html) · [320 PNGs and their inputs](out/native-examples.zip) · [Table](out/native-prices.csv) · [Compare 89 reductions](out/qr-reductions.html)

**The maximum version drop is now proved at three of the four
correction levels, with no bound on reader lead.** It is 14 at L,
12 at Q and 11 at H. At M, 13 is attainable and 14 remains open.

| Fixed input | Aligned → optimized | Bits | Less grid area |
|---|---:|---:|---:|
| [505 cells](out/native-boundary/L-39.txt) | [39-L](out/native-boundary/L-39-aligned.png) → [25-L](out/native-boundary/L-39-best.png) | 21,617 → 10,145 | 54.26% |
| [377 cells](out/native-cut/M-38.txt) | [38-M](out/native-cut/M-38-aligned.png) → [25-M](out/native-cut/M-38-best.png) | 15,941 → 7,839 | 52.07% |
| [277 cells](out/native-short/Q-loop.txt) | [38-Q](out/native-short/Q-loop-aligned.png) → [26-Q](out/native-short/Q-loop-best.png) | 11,409 → 6,029 | 48.74% |
| [228 cells](out/native-short/H-loop.txt) | [39-H](out/native-short/H-loop-aligned.png) → [28-H](out/native-short/H-loop-best.png) | 9,152 → 5,284 | 44.40% |

Two one-bit exclusions matter. [39-M needs at least 8,001 bits](NATIVE_CARRY.md)
to reach 25-M, which holds 8,000. [40-Q needs 6,465 bits](NATIVE_WIDE.md)
to reach 27-Q, which holds 6,464. Only four moves could improve the
area records above. They are 40-M → 26-M, 37-Q → 25-Q, 37-H → 26-H
and 38-H → 27-H.

**When C++ can finish up to four characters ahead of JavaScript**,
the two proofs for [versions 1–27](NATIVE_MIDDLE_FOUR.md) and
[versions 28–40](NATIVE_CUT_FOUR.md) give exact bit minima across
eligible inputs for all 160 starting version and level combinations.
102 admit a smaller grid. The first reductions occur at 12-L, 14-M,
17-Q and 19-H. A [26-L example](out/native-middle/L-26.txt)
shrinks from [10,212 bits](out/native-middle/L-26-aligned.png)
to [5,750 bits at 18-L](out/native-middle/L-26-best.png).
At 40-L, four characters of lead give a minimum of 10,475 bits.
The unlimited-lead minimum lies between 10,273 and 10,475.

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
