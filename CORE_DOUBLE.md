# Two switches save a version at every correction level

A single input can cross two capacity thresholds. For [these 66 scalars
and 131 bytes](out/core-double/66.txt), changing both ∥ signs from
Byte to Kanji saves 18 bits. At M, either switch is enough to save a
version. At H, both are necessary.

| Level | Both Byte, 2,038 bits | One Kanji, 2,029 bits | Both Kanji, 2,020 bits | Capacity at smaller version |
|---|---|---|---|---:|
| M | [12-M](out/core-double/66-M-0.png) | [11-M](out/core-double/66-M-1.png) | [11-M](out/core-double/66-M-3.png) | 2,032 |
| H | [17-H](out/core-double/66-H-0.png) | [17-H](out/core-double/66-H-1.png) | [16-H](out/core-double/66-H-3.png) | 2,024 |

## Seven comparisons on six inputs

These are all the lengths for which switching both signs changes the
minimum version at the first feasible version of the [peak-two
construction](CORE_SCALE.md). The input is fixed within each row.
The area comparison counts the symbol grid without the quiet zone.

| Level | Scalars | Both Byte | Both Kanji | Bits | Grid area saved |
|---|---:|---|---|---:|---:|
| L | [85](out/core-double/85.txt) | [11-L](out/core-double/85-L-0.png) | [10-L](out/core-double/85-L-3.png) | 2,200 → 2,182 | 12.68% |
| L | [86](out/core-double/86.txt) | [11-L](out/core-double/86-L-0.png) | [10-L](out/core-double/86-L-3.png) | 2,204 → 2,186 | 12.68% |
| M | [66](out/core-double/66.txt) | [12-M](out/core-double/66-M-0.png) | [11-M](out/core-double/66-M-3.png) | 2,038 → 2,020 | 11.93% |
| Q | [72](out/core-double/72.txt) | [15-Q](out/core-double/72-Q-0.png) | [14-Q](out/core-double/72-Q-3.png) | 2,092 → 2,074 | 10.12% |
| Q | [73](out/core-double/73.txt) | [15-Q](out/core-double/73-Q-0.png) | [14-Q](out/core-double/73-Q-3.png) | 2,104 → 2,086 | 10.12% |
| H | [65](out/core-double/65.txt) | [17-H](out/core-double/65-H-0.png) | [16-H](out/core-double/65-H-3.png) | 2,028 → 2,010 | 9.19% |
| H | [66](out/core-double/66.txt) | [17-H](out/core-double/66-H-0.png) | [16-H](out/core-double/66-H-3.png) | 2,038 → 2,020 | 9.19% |

The comparison constrains the two ∥ spellings. The opt-in encoder
already allows the Kanji spelling. No improvement over the 12,617-bit
large-input result is implied.

## Exact prices of the six fixed inputs

Retain the [two-reader model](PROJECTION.md). Use ordinary QR Model 2
data modes with standard valid native pair ranges. Exclude FNC1, structured append, BOM conversion or replacement
characters. Both readers must produce the prescribed text and C++ must
also return the prescribed bytes. Do not assume a particular lead,
word segmentation or isolated declaration at either sign.

The [checker](core_double.py) uses the [reverse parser](parallel_reverse.py).
With no ECI declaration the JS implicit check rules out a complete
path. With at least one declaration, an initial undeclared byte would
read as Latin-1 in C++. The first scalar ” differs from that reading
of the first byte. Enumerate every preceding C++ scalar and assignment
from the end of the fixed byte string. Group every possible nonempty
run with one assignment into a candidate declaration block. This
includes short blocks, repeated declarations and the obsolete aliases.

Inside each block try all segment boundaries. Use the installed JS
parser on the actual mode, count and payload bits, including all
representable native cells. A segment must match the target immediately
before the current JS offset. Record which of the two ∥ positions lie
inside a Kanji segment, including multi-cell segments. At a block
boundary keep the byte offset, both text offsets and these two flags.
The remaining prefix depends only on those coordinates. Taking minima
per state independently at all three count widths therefore retains
every optimal price. Every matching path is covered. Allowing extra
invalid native cells could only decrease a lower bound.

The [replay](out/replay-core-double.txt) compares 6 × 4 × 3 = 72 such
prices to explicitly serialized witnesses. All match. Each minimum
version is selected using that version's count widths. All 28 images
passed zxing-cpp 2.3.0 Plain with raw bytes and @zxing/library 0.23.0
for text under Node 24.22.3. A clear bit allows any non-Kanji reading in the search. In the attaining plans,
mask 0 selects Byte at both positions,
1 selects Kanji at the first, 2 at the second and 3 at both.

## Capacity result for the whole construction

Now restrict attention to peak-two cores with two designated isolated
ECI 20 blocks, each the single word `81 61`, the first at lead one.
The [length proof](CORE_SCALE.md) applies since the first block qualifies.
Each Byte occurrence can independently be changed to Kanji, preserving
both reader states and all bytes. The cost drops by exactly 3, 9 or 7
bits at the three widths. Applying the length lower bound after these
changes proves a lower bound with the corresponding surcharge for
each required Byte occurrence. All the optimal constructions have
both blocks, so the reverse changes attain those bounds at every
fitting length.

The [160-row table](out/core-double/capacities.csv) gives maximum
scalar counts for zero, one or two Kanji choices in this class. Of
113 feasible version and level combinations, switching both from Byte
increases the maximum by two scalars in 112 cases. At 11-M it rises
from 65 to 66. All other 47 capacities are too small even at length 64.
The checker serializes a witness for each of the 339 feasible maxima.

## Reader compatibility

The [offline controls](out/replay-reader-peaks.txt) cover 62 PNGs
from the length, two-sign and three-character experiments. In addition
to both pinned readers, all passed @nuintun/qrcode 5.1.0 and zxing-cpp
2.2.0, 3.0.0 and 3.2.2. The three C++ controls also matched the bytes.
Java ZXing 2.3.0 and 3.5.3 consistently read ‖ (U+2016) at every
intended ∥ (U+2225) in both modes. These are clean image tests. They
give no assurance of camera performance or compatibility with arbitrary
scanners. For the optional controls run `python3 -B reader_prior.py fetch`
to obtain the pinned packages, then `python3 -B reader_prior.py peaks`.

## Replay

Use the [pinned dependencies](CORE_ORDER.md#replay) and run

```sh
PYTHONPATH=.deps:. python3 -B core_double.py
```

The function `upgrade(segments)` changes only isolated
`(20, 4, b'\x81a')` segments. Use the two pinned readers to validate
the result. This reader-specific behavior can differ on other scanners.
Historical priority is unverified.
