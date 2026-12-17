# Smaller QR codes and a sharp 18-H bound

A **165-byte test input** now fits in **18-H**. Moving the isolated ∥
from Byte to Kanji cuts its unpadded cost from 2,507 to 2,498 bits.
That crosses the 2,504-bit limit. The [93 × 93 grid](out/core-three-raw/least-byte.png)
becomes [89 × 89](out/core-three-raw/least-kanji.png), saving **8.42%**
of grid area. The 84 Unicode characters, all 165 bytes and correction
level H stay fixed.

[Explore 36 other comparisons](out/qr-comparison.html) with the same
text and 168 bytes apiece. Each pair keeps its own raw bytes fixed.
At each correction level the examples include a version reduction
that fills the smaller symbol exactly.

## What the proof covers

In a standalone clean BMP core, require a single-word ECI 20 block
`81 61` while C++ has decoded one more character than JavaScript.
The largest lead must equal three. The two decoders must agree on
the full text. Let B count unpadded data bits at QR Model 2 versions
10–26, r raw bytes and n Unicode scalars. The [new bound](CORE_TRIPLE_WEIGHT.md)
is **B + 12(r − n) ≥ 3,437**. Equality is attained.

The [length search](CORE_TRIPLE_CURVE.md) and the weighted bound
give sharp 18-H minima of **84 scalars and 165 bytes**, attained
together. With at most 164 bytes every candidate needs at least
2,510 bits. The minimum cost with a byte limit of 165, 166, 167,
168–173 or 174 and above is respectively 2,498, 2,471, 2,444, 2,429
or 2,419 bits. These are optima over a family of inputs.

For the specific 84-scalar text, the [direct encoder](CORE_THREE_RAW.md)
covers 257,298,363 raw strings. Exactly 108 of the 165-byte strings
fit 18-H, including 54 exact fills. See the [source review](PRIOR.md)
for related work. Historical priority is unverified.

## Separate large-input result

One [829-byte input](PARALLEL_SEED.md) drops from 40-L to 29-L,
saving **43.54%** of grid area with its exact bytes, text and level
preserved. Its 12,605-bit optimum is 357 bits above 28-L for the
fixed pair and tested model. Further searches have yet to reach 28-L.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
The proof kit includes the images, input files, scripts and logs.

```sh
export PYTHONPATH=.deps:.
python3 -B core_encode.py out/core-triple-weight/165.txt result.png --level H
python3 -B core_three_raw.py
python3 -B core_triple_curve.py
python3 -B core_triple_weight.py
```

The required readers were zxing-cpp 2.3.0 Plain including byte recovery
and @zxing/library 0.23.0 under Node 24.22.3. These tests use clean
digital images. Two Java ZXing releases substituted ‖ for ∥ on the
84-character comparison set and rejected the large pair. The results
depend on the decoder contract and do not imply general scanner support.
