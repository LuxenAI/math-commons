# Smaller QR codes with the text and bytes fixed

[Compare eight verified reductions offline](out/qr-reductions.html)

On a [153-byte synthetic input](out/core-byte-join/11-L.txt), merging
three Kanji words into adjacent Byte segments cuts **2,625 bits to
2,592**. The QR grid drops from [12-L](out/core-byte-join/11-L-0.png)
to [11-L](out/core-byte-join/11-L-3.png), saving **11.93%** of its area
before the quiet zone. This compares the best plan requiring those
three Kanji choices with the optimum. Across [18,558,309 fixed pairs](CORE_BYTE_JOIN.md),
8,125,386 save a version at one or more correction levels.

## What the bounds prove

The [expanded optimizer](EXTRA_WORDS.md) adds 954 spellings. In a
[declared clean BMP core](CORE.md) where C++ stays at most two
completed characters ahead of JS, look for a character and byte pair
with no aligned spelling. Excluding the pair (∥, `81 61`) from that
test requires at least [79 characters](CORE_SPINE_TWO.md) and **153 bytes**.
If (魲, `EE E3`) also cannot qualify, the [minimum is 154 bytes](CORE_SPINE_BYTES.md).
Both byte bounds hold at any text length. The latter gives
1,712,421 inputs that shrink from [19-Q](out/core-euro/3176-kanji.png)
to [18-Q](out/core-euro/3176-byte.png).

Separately, require an isolated ECI 20 `81 61` block at lead one.
A peak of three requires [151 raw bytes](CORE_TRIPLE_BYTES.md).
With peak four, [19-H first fits](CORE_FOUR_CURVE.md) at 86 characters.
At that length, 170 bytes misses by one bit and 171 fills the grid
exactly. Switching one word shrinks [20-H](out/core-four-curve/171-byte.png)
to [19-H](out/core-four-curve/171-kanji.png).

The [828-byte example](PARALLEL_SEAM.md) drops from the earlier
optimizer’s 40-L to 29-L, saving **43.54%**. Its proven 12,597-bit minimum is 349 above
28-L.

All comparisons preserve the text, C++ bytes and correction level
with zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 on Node 24.22.3.
Other readers can disagree. Camera reliability and [historical priority](PRIOR.md)
remain unverified.

## Replay

With the [pinned setup](CORE_ORDER.md#replay), run these in the core
kit or full archive.

```sh
export PYTHONPATH=.deps:.
python3 -B core_spine_bytes.py
python3 -B core_euro.py
python3 -B core_spine_two.py
python3 -B core_byte_join.py
python3 -B core_encode.py out/core-byte-join/11-L.txt result.png --level L
python3 -B core_four_curve.py
```
