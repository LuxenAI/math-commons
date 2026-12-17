# A one-bit overflow, two ways to save space

[Compare 39 pairs offline](out/qr-reductions.html) · [Hanzi proof](HANZI.md) · [Mixed native proof](NATIVE_PAIR.md)

Each comparison keeps the same text, raw bytes and correction level.
The larger symbol requires an explicit character-set declaration.
The smaller one allows automatic decoding. Grid areas exclude quiet zones.

| Input | Level | Bits | Grid side | Area saved |
|---|---|---:|---:|---:|
| [261 alternating · and 汉](out/hanzi/L-261.txt) | L | 11,745 → 3,411 | 129 → 69 | **71.39%** |
| 达·芬奇 | H | 135 → 68 | 29 → 21 | 47.56% |
| [Five repetitions of 漢汉](out/native-pair/Q-10.txt) | Q | 385 → 270 | 37 → 29 | **38.57%** |
| 一路平安 | H | 80 → 68 | 25 → 21 | 29.44% |

In both synthetic cases the declared price misses the preceding version
by one bit. The first saving is sharp across the shared Hanzi alphabet
at L. The third is sharp across strict native Kanji and Hanzi at Q.

All eight reader builds passed the last two pairs. Both Java ZXing
versions changed · to ・ in both encodings of the first two. The two
pinned readers passed every pair and C++ recovered the exact bytes.

The [existing solver](optimize.py) already found the smaller Hanzi
plans. The new results are exact lower bounds and direct encoders.
Historical priority remains unverified.
