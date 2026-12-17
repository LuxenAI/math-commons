# One 151-byte input saves a version at both L and Q

Fix the [declared clean BMP core model](CORE.md), maximum completed
lead exactly three and a whole ECI 20 block `81 61` at lead one.
The [raw length proof](CORE_TRIPLE_BYTES.md) gives a minimum of
**151 bytes**, reached only at **78 scalars**. One such pair fills
11-L exactly and leaves eight spare bits at 16-Q. In both comparisons,
changing ∥ from Byte to Kanji saves nine bits while preserving the
text, raw bytes and correction level.

| Input | Level | Byte | Kanji | Spare bits after the switch |
|---|---|---|---|---:|
| [A](out/core-triple-151/2592.txt) | L | [12-L, 2,601](out/core-triple-151/2592-L-byte.png) | [11-L, 2,592](out/core-triple-151/2592-L-kanji.png) | 0 |
| [A](out/core-triple-151/2592.txt) | Q | [17-Q, 2,601](out/core-triple-151/2592-Q-byte.png) | [16-Q, 2,592](out/core-triple-151/2592-Q-kanji.png) | 8 |
| [B](out/core-triple-151/2599.txt) | Q | [17-Q, 2,608](out/core-triple-151/2599-Q-byte.png) | [16-Q, 2,599](out/core-triple-151/2599-Q-kanji.png) | 1 |
| [C](out/core-triple-151/2672.txt) | M | [14-M, 2,681](out/core-triple-151/2672-M-byte.png) | [13-M, 2,672](out/core-triple-151/2672-M-kanji.png) | 0 |

The [complete table of bit minima](CORE_TRIPLE_CAPS.md) gives
2,566 bits at the 151-byte limit. This suffices for 11-L, 13-M and
16-Q. For 18-H the byte minimum is 165.

## Complete census at 78 scalars and 151 bytes

There are exactly **162 distinct text and byte pairs**. They use 12
different texts and 128 different byte strings. For 98 byte strings
only one text is possible. Another 28 admit two texts each and the
last two each admit four. Every count below refers to pairs.

| Version | Capacity | Fit with Kanji | Fit with Byte | Save a version | Exact Kanji fills |
|---|---:|---:|---:|---:|---:|
| 11-L | 2,592 | 33 | 15 | 18 | 8 |
| 13-M | 2,672 | 160 | 147 | 13 | 4 |
| 16-Q | 2,600 | 55 | 25 | 30 | 0 |

These are 61 reductions on 53 pairs. Eight pairs save a version at
both L and Q. The [price distribution](out/core-triple-151/prices.csv)
skips 2,600. The nearest fit below 16-Q capacity costs 2,599 bits,
attained by ten pairs.

## Proof and replay

Start with the [60 shortest state paths](CORE_TRIPLE_PRICE.md).
Each edge fixes the JS letter. Take its shortest possible raw spelling
length, including the forced endpoints and the two-byte event. The sums
are 151 for 12 paths and 152 for the other 48. On each 151-byte path
enumerate every combination of shortest raw spellings. A longer spelling
on any edge would exceed the budget. The [checker](core_triple_151.py)
compares full text and byte keys and verifies there are no duplicates.

For each combination minimize the unpadded price separately at the
three count widths, retaining the cheapest prefix per final declaration
and mode. No path uses packed characters, and all counts fit.
The neighboring declarations differ from 20. Therefore the sign
can always switch between Kanji and Byte without affecting any other
word. The price difference is 3, 9 or 7 bits by width band.

For each fixed pair run the independent [reverse parser](CORE_DOUBLE.md)
without imposing the core or lead history. A clear bit permits any
non-Kanji spelling at ∥. All 972 bounds match the serialized plans.
The checker also validates individual JS words, merged JS segments,
whole C++ declaration blocks and the required lead history. The eight
linked images pass both pinned readers with C++ checking all bytes.
The results are reader-specific.

The [census](out/core-triple-151/pairs.tsv) contains one row per pair,
sorted by text and then bytes. Tab-separated fields are the text,
lowercase hexadecimal bytes and three minimum Kanji prices, narrow
through wide. UTF-8 rows end in LF. The price sums are 398,736,
424,044 and 441,792. The exact file SHA-256 is
`8fcd666db8a49d30dc58dd7124081a50ac29bed8d859fac4de1d8c0b62cc04c0`.

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
From the project root run the following command to regenerate the
shortest paths, census, [checks](out/replay-core-triple-151.txt)
and images.

```sh
PYTHONPATH=.deps:. python3 -B core_triple_151.py
```
