# How small can the same QR input get?

[Explore all 160 starts](out/native-prices.html) · [320 PNGs and their inputs](out/native-examples.zip) · [Table](out/native-prices.csv) · [Compare 89 reductions](out/qr-reductions.html)

**All 160 minimum versions and 143 minimum bit counts are proved**
in the model below, even when one reader can get arbitrarily far ahead.
The [proof](NATIVE_RECORDS.md) checks 3,120 smaller destinations.

| Fixed input | Aligned → optimized | Bits | Less grid area |
|---|---:|---:|---:|
| [505 cells](out/native-boundary/L-39.txt) | [39-L](out/native-boundary/L-39-aligned.png) → [25-L](out/native-boundary/L-39-best.png) | 21,617 → 10,145 | 54.26% |
| [377 cells](out/native-cut/M-38.txt) | [38-M](out/native-cut/M-38-aligned.png) → [25-M](out/native-cut/M-38-best.png) | 15,941 → 7,839 | 52.07% |
| [277 cells](out/native-short/Q-loop.txt) | [38-Q](out/native-short/Q-loop-aligned.png) → [26-Q](out/native-short/Q-loop-best.png) | 11,409 → 6,029 | 48.74% |
| [228 cells](out/native-short/H-loop.txt) | [39-H](out/native-short/H-loop-aligned.png) → [28-H](out/native-short/H-loop-best.png) | 9,152 → 5,284 | 44.40% |

The [middle-width proof](NATIVE_BANDS.md) settles all 108 starting
cases through version 27. The [combined proof](NATIVE_RECORDS.md)
settles every higher grid too. Exactly 102 of the 160 starts allow
a smaller grid. A 40-L start can reach 26-L and the lowest possible
price there is **10,475 bits**.

The [unrestricted table](out/native-records.csv) leaves 17 price
gaps, all between 1 and 13 bits. At 39-L the table has a different
504-cell example reaching 25-L in 10,124 bits. The lower bound is
10,123. The 505-cell example above shows the same grid reduction.
The [explorer](out/native-prices.html) marks open prices in violet.

At 39-M the [new floor](NATIVE_TRANSFER_COUNTS.md) is **8,205 bits**,
one bit short of the example. [Counting ties](NATIVE_TIES.md) proves
exactly how many inputs win in 79 of the 102 reductions without a
lead limit. At 35-Q and 35-H the shortest winner saves two characters
at the same minimum price. [Get all 233 entries](out/native-ties.zip)
including 23 cases with a lead limit. At 40-M only one input reaches 8,774 bits
at 27-M. It contains 179 middle dots. At 40-H the unique winner
contains 90. Both Java controls replace every one of these dots.
[Download all eight winning inputs](out/native-winners.zip).

A [separate proof](NATIVE_ABSOLUTE.md) gives the cheapest possible
shift at all three count widths. The first actual fit needs **2,200
bits**, eight more than 10-L holds. A [68-cell example](out/native-absolute/68-L.png)
fits 11-L. Staying aligned on that input is cheaper.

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
18-H exactly. A [new encoder shortcut](NATIVE_FAST.md) cut full searches
from 314 to 171 on 565 inputs. All 1,695 declared plans matched.
The same [12-cell cycle](NATIVE_NARROW.md) reaches all six formal
rate bounds. Those bounds concern repeated walks before size limits.

## Without the middle dot

[39-L](out/native-strict-five/L-39-aligned.png) →
[34-L](out/native-strict-five/L-39-best.png) cuts **21,624 bits to
17,424** on the same 544 characters and 1,088 bytes. That saves
**21.78% of the grid**. The readers can temporarily differ by four
completed characters. A [second input](out/native-strict-five/L-39-short.txt)
makes the same move in 535 characters. The [lower bound](NATIVE_STRICT_NEARBY.md)
proves 535 is the minimum in the specified graph. Each input has an
exact price under the full strict model. All 24 images in the
[twelve new pairs](NATIVE_STRICT_FIVE.md) passed eight reader builds.

[Download the 12 pairs](out/native-strict-five.zip) · [Explore the strict results](out/native-strict-prices.html) · [Download
the examples](out/native-strict-peak.zip) · [Lower bound](NATIVE_STRICT_GRID.md)

All **320 strict images passed eight reader builds**, including both
Java builds. All four C++ builds also recovered the prescribed bytes.
With up to two characters of lead, **97 of 160** starts admit a
smaller symbol. A 236-cell input achieves 29-M → 25-M at 7,742 bits.
It uses 89 fewer bits than a different earlier example of that move.
Within each pair the text and bytes are fixed.

[Compare the shortest and cheapest examples](out/native-lengths.html)
for each of the 97 reductions. At lead two a five-version drop
[requires 536 characters](NATIVE_STRICT_LENGTH.md). The 40-L → 35-L
example uses 48 fewer characters than the minimum-bit example and
has eight bits to spare. All [194 new images](out/native-strict-length.zip)
passed eight reader builds.

At unrestricted lead a [stronger lower bound](NATIVE_STRICT_MOVE.md)
rules out six-version savings at Q and H. At 40-Q the 34-Q capacity
is 9,848 bits and the floor is **9,849**. Only eight six-version
candidates remain, all at L or M. The strict table proves 74 minimum
versions and 58 prices without limiting the lead.

## Scope

The larger alphabet covers 13,977 eligible Kanji and Hanzi cells in one QR
Model 2 symbol. Each pair requires explicit character-set declarations
and preserves the Unicode text, raw C++ bytes and correction level.
The aligned readers agree after each character. The competing readers
must agree at the end. Area omits the quiet zone. The examples are
synthetic. The pinned readers are zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0. Both Java controls change · to ・ on all four
pairs above. The [prior implementation comparison](NATIVE_FAST.md#implementation-comparison)
does not establish historical priority.
