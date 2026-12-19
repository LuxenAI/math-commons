# How small can the same QR input get?

[Compare bit savings and grid sizes](out/native-savings.html) · [Proof and replay](NATIVE_MAX_SAVING.md)

The largest saving is **12,708 unpadded bits**. At 40-L a
547-character input drops from 23,647 to 10,939 bits and fits 26-L.
The bit and grid objectives agree at 50 of the 102 starts with a
smaller grid. They conflict at 52. The [last case](NATIVE_SAVING_COVER.md),
38-H, loses exactly four bits of saving on its smallest grid.

[One-page update](QR_BRIEF.md) · [Explore 659 length and price choices](out/native-frontier.html) · [How the two searches agree](NATIVE_FRONTIER.md) · [All 1,318 PNGs and inputs](out/native-frontier.zip)

[Why 40-L needs at least 507 cells](NATIVE_DEFICIT.md) · [Unrestricted lower bounds](NATIVE_FRONTIER_COUNTS.md) · [Download 845 intervals](out/native-frontier-bounds.csv)

[Explore all 160 starts](out/native-prices.html) · [320 PNGs and their inputs](out/native-examples.zip) · [Table](out/native-prices.csv) · [Compare 89 reductions](out/qr-reductions.html)

**All 160 minimum versions and all 160 minimum bit counts are proved**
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

The [sharp saving bound](NATIVE_GAIN.md) gives at most **25n − 1,967
bits** saved at middle widths on a shifted input of n cells. A search
over 561,139,971 labels shows the shortest version savings at L, M,
Q and H take 82, 84, 83 and 84 cells respectively at any reader lead.
A [disk-backed search](NATIVE_DISK.md) raises the cutoff to 2,150. It
[settles 724 of 743 prices](NATIVE_FRONTIER_COUNTS.md) and 88
shortest lengths without a lead restriction. For the stricter alphabet
[77 length minima](NATIVE_STRICT_DEEPER.md) are proved through lead three.

The [exact saving formula](NATIVE_SAVING_PERIOD.md) gives every
middle-width maximum from 83 cells onward, with formal prices
beyond capacity. [All 48 boundary cases](out/native-saving-period.zip)
are real symbols.

For the stricter alphabet, [all four minimum length-plus-repeat
counts](NATIVE_STRICT_LEVELS.md) are exact at every lead. A shift
whose peak lead is exactly four [costs at least 345 extra bits](NATIVE_STRICT_FOUR86.md)
through 86 cells.

The [coverage search](NATIVE_FLAG.md) checked 484,010,715 labels and
closed the final 17 gaps. At 39-L the minimum is **10,124 bits** at
25-L. At 39-M it is **8,206 bits** at 26-M. Requiring the 40-L
aligned price to exceed 39-L by exactly one bit raises the minimum
at 26-L from 10,475 to **10,497 bits**.

[Compare the 102 shortest inputs and cheapest encodings](out/native-open-lengths.html)
or [download the 204 new images and inputs](out/native-open-length.zip).
At a three-character lead the [two independent length searches](NATIVE_OPEN_LENGTH.md)
agree on all 102 reductions. Of these, 96 have shorter examples,
saving 641 characters in total. At 39-L the shortest input uses
498 characters and 10,196 bits. The cheapest input has 504 characters.
Each comparison preserves the exact text, bytes and level within its
pair. Only the choice of example changes.

[Counting ties](NATIVE_TIES.md) gives exact counts at unrestricted
lead for all 102 reductions, including 52 with a unique winner.
The [last case](NATIVE_TIE_DISCOUNT.md) has eight inputs at 13-L.
The two Java builds change the middle dot on [all 233 entries](out/native-ties.zip).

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

The [count through 104](NATIVE_STRICT_LEVELS.md) finds 1,801,702,146
winning inputs. Each saves exactly one version at one correction level.

The [equality census](NATIVE_STRICT_SUM.md) finds exactly 29 minimal
examples that shrink a grid at the sharp bound of 101 characters plus
repeated-mode pairs [at any reader lead](NATIVE_SUM_GLOBAL.md). Each moves from 19-Q to 18-Q. The [additional
price bounds](NATIVE_STRICT_DEEPER.md) hold through twelve repeated
pairs and three completed characters of lead.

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

The [endpoint bound](NATIVE_STRICT_ENDPOINTS.md) proves that a
six-version reduction would require a single shift. At 38-L it
must span 470–558 cells. A [separate lower bound](NATIVE_STRICT_REPEATS.md)
proves that with a three-character lead every strict reduction
needs eight adjacent pairs in the same mode. Exactly eight allow
at most three versions saved. This extends 64 length minima to lead
three.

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
