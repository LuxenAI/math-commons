# A sharp 9,449-bit saving for an eleven-version QR reduction

The [824-byte example](out/parallel-limit/fill-input.txt) needs **22,497 bits**
with the [earlier encoder](prefixed.py) and **13,048 bits** with the
[opt-in encoder](parallel_word.py). The first is one bit over the 39-L
limit. The second fills 29-L exactly. The grid goes from
[177 × 177](out/parallel-limit/fill-old.png) to
[133 × 133](out/parallel-limit/fill-new.png), saving **43.54%** of the
area before adding the quiet zone.

The lowest price in this batch is **12,805 bits** for a separate
[822-byte input](out/parallel-limit/short-input.txt). That leaves 243
bits in 29-L. This input cannot fit 28-L under the model below.
The 557-bit gap measures the distance to that capacity for this input.
A search for an even smaller example must change the instance or the
model. Each comparison here keeps the exact text, bytes and level L
fixed. All twelve inputs are synthetic. They say nothing about the
compressibility of an arbitrary URL.

## The threshold

For versions 27 through 40 the mode count widths are constant. Let X
be the earlier minimum and Y the new minimum, before padding. If the
first requires 40-L and the second fits 29-L, then X ≥ 22,497 and
Y ≤ 13,048. Subtraction gives X − Y ≥ 9,449. The capacity argument is
elementary. The contribution here is a verified input attaining both
limits, plus an example for every bit price where a seven-bit saving
changes the required version.

| Input | Earlier X | Marked Byte | Marked Kanji Y | Free in 29-L |
|---|---:|---:|---:|---:|
| [822 bytes](out/parallel-limit/short-input.txt) | 22,521 | 12,812 | **12,805** | 243 |
| [821 bytes](out/parallel-limit/light-input.txt) | 22,513 | 12,836 | 12,829 | 219 |
| [819 bytes](out/parallel-limit/earlier-input.txt) | 22,513 | 13,017 | 13,010 | 38 |
| [Same pair with six digits appended](out/parallel-limit/digits-input.txt) | 22,551 | 13,055 | 13,048 | 0 |
| [Both marked routes fit](out/parallel-limit/boundary-input.txt) | 22,497 | 13,048 | 13,041 | 7 |
| [Byte misses by one](out/parallel-limit/window6-input.txt) | 22,497 | 13,049 | 13,042 | 6 |
| [Five spare](out/parallel-limit/window5-input.txt) | 22,497 | 13,050 | 13,043 | 5 |
| [Four spare](out/parallel-limit/window4-input.txt) | 22,497 | 13,051 | 13,044 | 4 |
| [Three spare](out/parallel-limit/window3-input.txt) | 22,497 | 13,052 | 13,045 | 3 |
| [Two spare](out/parallel-limit/window2-input.txt) | 22,497 | 13,053 | 13,046 | 2 |
| [One spare](out/parallel-limit/window1-input.txt) | 22,497 | 13,054 | 13,047 | 1 |
| [Exact fit](out/parallel-limit/fill-input.txt) | **22,497** | 13,055 | **13,048** | **0** |

At these widths a single native Kanji cell takes 16 + 13 bits and a
two-byte Byte segment takes 20 + 16 bits. The same declaration is
needed for each. The first saves seven bits locally. Allowing the
marked spelling also changes the available choices far from the cell.
That accounts for the much larger difference from the earlier encoder.
For the six-digit check, Numeric mode uses 18 header bits plus 20 data bits.

## What the checks prove

Use the [two-reader contract and three exhaustive classes](PARALLEL_TEN.md).
The marked event is a whole ECI 20 block containing a single segment
with raw bytes `81 61`. JavaScript reads ∥ and C++ reads ‖ when C++
is already one scalar ahead. The [49-scalar core proof](CORE.md) is a
separate theorem with a narrower grammar.

The [forward and reverse programs](out/replay-parallel-limit.txt)
agree on all **108** minima for twelve inputs, three event classes and
three count widths. The earlier optimizer attains the minimum without
the marked event on each input. The new optimizer attains the least
of all three classes. Narrower bands also exceed their own capacities.
These checks concern the two pinned readers and ordinary Model 2 mode
streams. They exclude FNC1, structured append and malformed data.

A separate [count-based certificate](out/replay-parallel-extended.txt)
covers all 42 examples in the extended test set. On the 822-byte row,
C++ alone gives 12,399 bits and local JS matching gives 12,720. Adding
the shared weights reaches 12,805. The same [27 paths](parallel_extended.json)
from the [first 30 examples](PARALLEL_ELEVEN.md) force total absolute
weight at least 184. The same 31 integer weights attain every additional
price. Thus the minimum remains 184 for the larger set. This is a
property of the proof method. Historical priority remains unverified.

## Replay

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The mapping check
downloads pinned zxing-cpp sources on first use. From the extracted folder run

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B -m unittest test_parallel_word
python3 -B parallel_limit.py
python3 -B parallel_counts.py --extended
python3 -B core_floor.py
python3 -B parallel_word.py out/parallel-limit/short-input.txt result.png --level L
```

Both required readers passed 60 generated images. Six of eight reader
versions passed all 36 selected comparisons. Java ZXing 2.3.0 and 3.5.3
rejected every selected image, including the earlier ones, with
FormatException. Use only with tested readers. The [additional replay](out/replay-reader-limit.txt)
requires a Linux x86-64 JDK and the pinned packages fetched by
`python3 -B reader_prior.py fetch`. Then run `python3 -B reader_prior.py limit`.
Camera performance has not been measured.
