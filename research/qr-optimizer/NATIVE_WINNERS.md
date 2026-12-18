# Exactly eight winning inputs across four QR starting cases

[Download the eight inputs, 16 segment lists and 16 PNGs](out/native-winners.zip) · [Counts](out/native-winners.csv) · [All 160 prices](out/native-prices.html)

Among all the eligible inputs requiring **40-M** when aligned, only
**one** text and prescribed byte string achieves the optimum of
8,774 bits at 27-M. It has 418 characters and contains exactly 179
middle dots. The same uniqueness holds for 40-H, with 90 dots.

| Start | Best version | Aligned bits | Minimum bits | Winning inputs | Cells in each | Dots in each |
|---|---:|---:|---:|---:|---:|---:|
| 40-M | 27-M | 17,730 | 8,774 | 1 | 418 | 179 |
| 39-Q | 27-Q | 12,026 | 6,454 | 4 | 290 | 114 |
| 38-H | 28-H | 8,771 | 5,127 | 2 | 219 | 78 |
| 40-H | 29-H | 9,780 | 5,528 | 1 | 240 | 90 |

These are exact counts of pairs of Unicode text and C++ raw bytes
under the [declared native comparison](NATIVE_RECORDS.md). Each
QR Model 2 symbol encodes a sequence from the 13,977 eligible cells.
The readings have the same correction level and text
and the C++ reader must return the same prescribed bytes. Both plans
require explicit character-set declarations. Reader lead is unlimited.
Different masks, encoders and equivalent assignment spellings can
give multiple images for one input. The counts concern inputs.

## Why the search is exhaustive

Use unpadded prices X for the best aligned spelling and W for the
competing spelling, both at wide count widths. The preceding versions
of every start and the achieved destinations in this table use these
widths. The [price proof](NATIVE_RECORDS.md) first establishes each
minimum version and bit count. Any input attaining the minimum needs
a shift. Work with canonical assignments and native modes. A cheaper
normalization of any winning spelling would contradict optimality.

At a start v and fixed correction level, X ≥ x = capacity(v − 1) + 1.
Both prices are congruent to the number of cells modulo four. Raise
x to the first integer congruent to W. The resulting ceilings on
E = 27W − 11X are 41,868, 42,060, 41,948 and 41,676 in table order.
Each is less than the strict [coverage cutoff](NATIVE_FLAG.md)
of 42,113.

Any shift contributes at least 41,360. Scores add as lower bounds,
since adjoining aligned pieces may merge while the competing shift
cannot merge at either endpoint. Thus there is exactly one shift.
A nonempty aligned stretch contributes at least 16 times its aligned
price. One cell costs 41 or 45 bits. Two cells cost at least 54 bits,
so even two adjacent cells would contribute at least 864, more than
the largest remaining budget of 700. Two separate stretches cost
more still. Test a single extra cell by subtracting either 41 or 45
from both the required aligned threshold and the desired competing
price. This safely allows either side and ignores any aligned merge.
Neither option gives a matching walk.

Every remaining shift stays inside the 629 covered residuals. Form
the [priced graph](NATIVE_RESIDUE.md) of 1,398 states and 3,310
labelled edges. The opener costs 45 on each side. For a prefix of
prices p and q ending at i, let h(i) bound below the remaining
score to the terminal. At each edge with increments a and b check

    h(i) ≤ 27b − 11a + h(j).

The terminal has h = 0. Consequently 27q − 11p + h(i) never
decreases. The [forward search](native_winners.py) discards a
prefix if this bound reaches 42,113 or either price exceeds
the applicable ceiling of 23,648 aligned or 8,774 competing bits.
Every step costs at least 13 bits. Of 264,098 visited prefixes,
13,293 complete walks qualify before filtering for the four rows.
The eight matches have eight distinct input pairs.

The [reverse check](native_winners_audit.py) starts at the terminal
and accumulates multiplicities by prices, graph state, length and
number of middle dots. It uses lower bounds from the other direction
and merges equal suffix states. It tests every price at or below
each optimum. Its 67,630 states give exactly the same total walk
count and all four input counts. See the [forward](out/replay-native-winners.txt)
and [reverse](out/replay-native-winners-audit.txt) logs.

## Reader checks and scope

The verifier independently optimizes the eight fixed inputs with
and without alignment, checks the attained versions and lead, and
renders both images. All 16 pass zxing-cpp 2.3.0 Plain and
@zxing/library 0.23.0. The [additional controls](out/replay-native-winners-readers.txt)
found that both Java builds replaced every middle dot U+00B7 by
U+30FB, for 1,762 replacements per build. The other four controls
preserved the text. The C++ builds also matched the bytes.
Excluding the middle dot therefore rules out these minimum bit
counts at their stated destinations. For that alphabet see the
[strict results](NATIVE_STRICT_GRID.md). Historical priority is open.

Three other wide minima have score ceilings of 42,132 at 40-Q,
42,156 at 37-H and 42,128 at 39-H. Coverage rules out strictly
cheaper prices there but leaves some possible ties unclassified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). The first command is
the large unrestricted coverage test. The last two commands add
the optional [reader controls](NATIVE_STRICT_PEAK.md#additional-reader-checks).

    PYTHONPATH=.deps:. python3 -B native_flag.py --wide 42113 672
    PYTHONPATH=.deps:. python3 -B native_winners.py
    PYTHONPATH=.deps:. python3 -B native_winners_audit.py
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_winners
    PYTHONPATH=.deps:. python3 -B reader_prior.py fetch
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py
