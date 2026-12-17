# One 84-scalar text fills all four minimum QR versions

Open the [offline comparison](out/qr-comparison.html) in a modern
browser to select a level and a spare bit count.

The same [84-scalar text](out/core-triple-fill/H-0.txt) admits
a one-version reduction at each correction level. All inputs are
168 bytes. **Within each comparison the text, exact bytes and level
are unchanged.** Between rows the byte contents differ. Each input
uses a single isolated ∥ at ECI 20 with a peak lead of three in the
[declared word model](CORE.md).

Switching the sign from Byte to Kanji saves nine bits. Here the
smaller symbol uses all available data bits. Grid area excludes the
quiet zone.

| Level | Byte | Bits | Kanji | Bits | Grid | Area saved |
|---|---|---:|---|---:|---|---:|
| L | [12-L](out/core-triple-fill/L-0-byte.png) | 2,601 | [11-L](out/core-triple-fill/L-0-kanji.png) | 2,592 | 65 → 61 | 11.93% |
| M | [14-M](out/core-triple-fill/M-0-byte.png) | 2,681 | [13-M](out/core-triple-fill/M-0-kanji.png) | 2,672 | 73 → 69 | 10.66% |
| Q | [17-Q](out/core-triple-fill/Q-0-byte.png) | 2,609 | [16-Q](out/core-triple-fill/Q-0-kanji.png) | 2,600 | 85 → 81 | 9.19% |
| H | [19-H](out/core-triple-fill/H-0-byte.png) | 2,513 | [18-H](out/core-triple-fill/H-0-kanji.png) | 2,504 | 93 → 89 | 8.42% |

For a threshold C and a saving of nine bits, a price P fits after
the switch and exceeds capacity before it precisely when
C − 8 ≤ P ≤ C. The [replay](out/replay-core-triple-fill.txt) verifies
all nine positions at every level. There are **36 comparisons on 35
fixed pairs**. A 2,592-bit pair fills 11-L and leaves eight bits at
16-Q. The [length proof](CORE_TRIPLE_CURVE.md) also shows that no
shorter core with these restrictions could fill 18-H or realize all
four minimum versions.

## How to find the examples

Start from the [2,429-bit spelling](core_three_84.txt). Keep the
ordered queue and unfinished C++ prefix at every word boundary.
Keep the first nine words and the last three. Rebuild the possible
readings for each intervening transition. Six positions have seven
possible raw strings and seven positions have three. Every variable
position has a fixed successor. Appending that successor's first
byte to each alternative makes the set prefix-free, as the
[checker](core_triple_fill.py) verifies. The first differing choice
therefore distinguishes two complete raw strings.

The 7⁶ × 3⁷ = 257,298,363 strings can be priced together. For each
raw prefix keep the vector of least costs by last assignment and
mode. A new raw word determines the new vector by minimizing over
its spellings and previous labels. Equal vectors and raw lengths
allow exactly the same future updates. Add their counts and keep
one representative, preferring fewer changed words. There are
46,754,766 payloads of length 168 at 356 different prices on this
fixed route. The [distribution](out/core-triple-fill/distribution.csv)
counts prices under these restrictions. An [independent fixed-text
calculation](CORE_THREE_RAW.md) derives the unique route without
assuming it. The two counts agree at all 356 prices.

## Checking the fixed pairs independently

For one representative per position and level, discard the prescribed
route. Use the [whole-segment reverse calculation](CORE_DOUBLE.md)
with one flag recording whether the sign lies inside any Kanji segment.
The search allows arbitrary segment and declaration boundaries,
and imposes no peak constraint. A clear flag allows every non-Kanji
spelling. Byte attains its minimum in the versions used here.

Use each version's count widths to exclude smaller symbols. Serialize
the two achieving middle-width plans, verify the actual modes, the
isolated declaration, every word and the peak, then test the 72 images.
The direct switch is already available in the opt-in encoder. The
results establish exact thresholds, with no claim of historical priority.

## Replay and reader compatibility

Use the [pinned environment](CORE_ORDER.md#replay) and run

```sh
PYTHONPATH=.deps:. python3 -B core_triple_fill.py
PYTHONPATH=.deps:. python3 -B core_triple_gallery.py
```

Both zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 under Node
24.22.3 return the required text and correction level. C++ also
checks the exact bytes. The [optional tests](out/replay-reader-curve.txt)
cover these 72 images and the 30 length witnesses. All 102 passed
@nuintun/qrcode 5.1.0 and zxing-cpp 2.2.0, 3.0.0 and 3.2.2. Java ZXing
2.3.0 and 3.5.3 read ‖ instead of ∥ in all 102. They also changed
the €¤ pair in the six length witnesses at 81 and 82 scalars. For
those controls, replay both experiments, then run
`python3 -B reader_prior.py fetch` and `python3 -B reader_prior.py curve`.
Clean-image results do not predict camera performance.
