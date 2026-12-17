# Exact QR bit minima under raw byte limits at peak three

**Version 18-H needs at least 165 raw bytes** in this model. One
[84-scalar example](out/core-triple-weight/165.txt) fits with six
bits left. An [exact fill at the same byte count](out/core-three-raw/fill-kanji.png)
uses every bit. For a marked Byte word instead of Kanji the minimum
is 166 raw bytes.

Use a standalone [clean BMP core](CORE.md) with an isolated ECI 20
block consisting of `81 61` while C++ has completed one more scalar
than JS. The peak completed lead must be exactly three. Allow any
length and any text satisfying these conditions. Write B for the
unpadded bit count at **version 10–26 widths**, r for the raw byte
count and n for the scalar count. Then

**B + 12(r − n) ≥ 3,437.**

The constant is sharp. The [84-scalar witness](core_three_84.txt)
uses 168 bytes and costs 2,429 bits. This inequality uses middle
widths. It does not apply to arbitrary QR text, other count widths
or higher peaks.

## The full tradeoff for 18-H

For each **upper limit** on bytes, minimize over all admissible
texts and raw spellings within it. Different rows can use different
inputs. An 18-H symbol holds 2,504 data bits.

| Raw byte limit | Minimum B | Bytes used | Spare bits | Witness |
|---|---:|---:|---:|---|
| 164 or less | ≥ 2,510 | — | at least 6 short | Excluded |
| 165 | 2,498 | 165 | 6 | [18-H](out/core-triple-weight/165.png) |
| 166 | 2,471 | 166 | 33 | [18-H](out/core-triple-weight/166.png) |
| 167 | 2,444 | 167 | 60 | [18-H](out/core-triple-weight/167.png) |
| 168–173 | 2,429 | 168 | 75 | [18-H](out/core-triple-weight/168.png) |
| 174 or more | 2,419 | 174 | 85 | [18-H](out/core-triple-weight/174.png) |

Allowing a 166th byte saves 27 bits, and a 167th saves another 27.
The next byte saves 15 bits. No additional improvement is possible
until the limit reaches 174. The [extended calculation](CORE_TRIPLE_CAPS.md)
sharpens the 164-byte row to exactly 2,549 bits. The [unrestricted price proof](CORE_THREE.md) supplies the
2,419-bit floor and also excludes 17-H.

Switching an isolated marked Byte word to Kanji preserves the text,
bytes, lead history and assignment boundaries while reducing B by
exactly nine. Hence an 18-H fit with that word constrained to Byte
at r ≤ 165 would imply a Kanji fit at B ≤ 2,495. The table rules it
out. The [166-byte Byte example](out/core-three-raw/byte-fit-byte.png)
costs 2,480, so the bound is attained.

## Certifying the weighted inequality

Use the [two-sided word search](CORE_THREE.md) with the same flags,
cut rebate and label dominance. Add 12 for each raw byte of a word
after its first. Every JS word contributes exactly one scalar.
Consequently the surcharge over the whole path is exactly 12(r − n).
The payload charges for a one-, two- or three-octet Byte word become
8, 28 and 48. Each two-byte native cell costs 25. The packed-mode
relaxation still costs three per scalar. It uses one raw byte per
scalar. Header and declaration charges are unchanged. The largest
isolated word costs W = 12 + 20 + 48 = 80.

The [endpoint routine](core_triple_weight.cpp) includes the surcharge
for the opening and the three closing words. At both boundaries of
the isolated block a fresh declaration is necessary. The marked
Kanji word costs 12 + 14 + 25 = 51 in the weighted calculation.
Use a lead cap of three. A flag threshold of one imposes no extra
restriction because each half starts with a singleton.

| Part | Flag threshold | Strict search limit T | Forward | Reverse | Best join |
|---|---:|---:|---:|---:|---:|
| Approach including opening | 1 | 291 | 175 | 194 | 290 |
| Suffix including ending | 1 | 1,817 | 905 | 990 | 1,816 |
| Approach including opening | 3 | 1,570 | 738 | 910 | No contact |
| Suffix including ending | 3 | 3,097 | 1,552 | 1,623 | 3,096 |

Each pair of limits adds to T + W − 2. Thus any cheaper path has
a cut inside the two limits. Nonnegative word surcharges preserve
all dominance arguments. When the approach reaches three the sum
is at least 1,570 + 51 + 1,816. Otherwise the suffix must reach three
and the sum is at least 290 + 51 + 3,096. Both equal 3,437.

## Reducing infinitely many lengths to five

At n ≤ 83 the [length proof](CORE_TRIPLE_CURVE.md) gives B ≥ 2,510.
At n ≥ 89 and r ≤ R, the new inequality gives
B ≥ 3,437 − 12(R − 89). Even at R = 173 this gives 2,429 bits.
At larger limits use the absolute 2,419-bit floor.

Only lengths 84 through 88 remain. The same 24 + 22 search rules
out an approach reaching three, since even at 88 scalars the approach
has at most 88 − 5 − 37 = 46 steps. Therefore its length is at most
17 and the bridge has at most 76 steps. Extend the layered calculation
to a 39 + 37 split. There are 659 compatible cuts. At every layer
retain the raw count alongside each decoder state and label. Every
transition increments that count by the actual word length. A lower
cost at equal state, label, layer and raw count dominates regardless
of the remaining budget. Combine every split and take the minimum
through each cap. The [replay](out/replay-core-triple-weight.txt)
prints all 55 bounds for the five lengths and eleven byte limits.

The [checker](core_triple_weight.py) reconstructs attaining words
for every claimed exact minimum, serializes them, checks both readers'
word and block behavior and verifies the 18-H images. The two required
readers are zxing-cpp 2.3.0 Plain including bytes and @zxing/library
0.23.0 under Node 24.22.3. See the [compatibility controls](CORE_TRIPLE_FILL.md)
for limitations with other readers. Historical priority is unverified.

## Replay

Use the [pinned environment](CORE_ORDER.md#replay) and a C++17 compiler.
The two extended scalar distance tables allocate 1,152 MiB. The searches
also need memory for decoder tables, transition caches and visit lists.

```sh
PYTHONPATH=.deps:. python3 -B core_three_middle.py
PYTHONPATH=.deps:. python3 -B core_three_outer.py
PYTHONPATH=.deps:. python3 -B core_three_example.py
PYTHONPATH=.deps:. python3 -B core_triple_curve.py
PYTHONPATH=.deps:. python3 -B core_triple_weight.py
PYTHONPATH=.deps:. python3 -B core_three_raw.py
```
