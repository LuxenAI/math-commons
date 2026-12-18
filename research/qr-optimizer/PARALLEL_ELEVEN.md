# Eleven QR versions smaller with the same text and bytes

The [820-byte example](out/parallel-eleven/light-input.txt) shrinks from
[40-L](out/parallel-eleven/light-old.png) to [29-L](out/parallel-eleven/light-new.png).
The grid goes from 177 × 177 to 133 × 133, saving **43.54% of its area**
before the quiet zone. The two readers recover all 674 Unicode scalars
and level L. C++ returns all 820 prescribed bytes. The
[earlier optimizer](prefixed.py) needs 22,585 bits. The [opt-in
encoder](parallel_word.py) needs **13,018 bits**, leaving 30 free.

These are new synthetic inputs for studying the gap between encoders.
Both encoders get identical inputs within each row. The previous
821-byte input still needs 30-L and the 780-byte input still needs 32-L.

| Fixed input | Earlier minimum at 40-L | Special Byte block | Special Kanji block at 29-L | Spare bits |
|---|---:|---:|---:|---:|
| [820 bytes](out/parallel-eleven/light-input.txt) | 22,585 | 13,025 | **13,018** | 30 |
| [818 bytes](out/parallel-eleven/near-input.txt) | 22,504 | 13,041 | 13,034 | 14 |
| [819 bytes](out/parallel-eleven/six-input.txt) | 22,576 | 13,049 | 13,042 | 6 |
| [818 bytes](out/parallel-eleven/five-input.txt) | 22,614 | 13,050 | 13,043 | 5 |
| [807 bytes](out/parallel-eleven/first-input.txt) | 22,531 | 13,052 | 13,045 | 3 |

Prices include all declarations, headers and data before padding.
29-L holds 13,048 bits. The [Byte alternative](out/parallel-eleven/six-byte.png)
for the 819-byte case misses by one bit. The [Kanji version](out/parallel-eleven/six-new.png)
fits. In the 820-byte case both routes fit 29-L. Its best price
is 770 bits above 28-L capacity. The general capacity difference
for a 40-L to 29-L reduction is at least 22,497 − 13,048 = 9,449 bits.
The closest row here saves 9,470 bits.

## How the smaller examples were found

The new search preserves the [49-scalar construction](PARALLEL_TEN.md)
and explores more ways to spell the surrounding text. The raw bytes
contain two spellings of the middle in order. The earlier reading
absorbs the first spelling into the preceding text. The experimental
reading absorbs the second spelling into the following text.

Each prefix step consumes one byte and appends an alternative spelling
of the same scalar. The search grows a tree whose final queue is the
fixed 94-byte middle. A first pass retained up to six ways of producing
a target interval. A second pass recombined their children, keeping
several distinct sets of character encodings available at the boundaries.
This let a locally more expensive choice share headers with its neighbors.
Local rewrites traded spare bits on the earlier path for lower cost
on the new one. The 820-byte witnesses use [505](out/parallel-eleven/light-without.txt)
and [212](out/parallel-eleven/light-kanji.txt) data segments respectively.

The search is heuristic. The [saved constructions](parallel_eleven.json)
and exact checks suffice to reproduce the results without repeating it.

## Why the prices are minimal

The scope is one valid Model 2 symbol using Numeric, Alphanumeric, Byte,
Kanji, subset-1 Hanzi and ECI. Exclude FNC1, structured append, changed
text, normalization, malformed data and image artifacts. The required
readers are zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 under
Node 24.22.3. Their character conversions differ. Under ECI 20 one
isolated 81 61 segment yields ‖ in C++ and ∥ in JavaScript. At the
marked occurrence C++ is already one scalar ahead. The two readers
finish in agreement. A single character substitution on its own fails.

The [forward and reverse checks](out/replay-parallel-eleven.txt) compare
all 45 prices across five inputs, three classes and three count widths.
The three classes are streams without the marked event, streams with
the marked Byte segment and streams with the marked Kanji segment.
The [full proof](PARALLEL_TEN.md) covers other uses of these bytes and
segments cut inside a C++ scalar. Each earlier optimizer price equals
the minimum without the marked event. Each new encoder price equals
the minimum over all three classes. Separate checks exclude the narrower
width bands and actual decoded images establish attainability.

### A shared lower bound for 30 inputs

The [previous table](PARALLEL_COUNTS.md) needed total absolute weight
174 on 25 inputs. Including these five cases raises the minimum to
**184**, even allowing arbitrary real weights. This is a minimum for
the stated character-count proof method. It is independent of the
physical QR bit count.

At an ECI boundary keep only the raw offset and the C++ text position.
For each possible declaration block match C++ exactly. Require the
whole JavaScript output of the block to occur somewhere in the target,
forgetting its position between blocks. Charge each edge its bit price
plus a weight times the difference in each scalar's two occurrence
counts. On a successful path all differences sum to zero. A shortest
path with these charges therefore bounds every successful encoding.

The [31 integer weights](parallel_extended.json) attain all 30 prices.
For example, the 820-byte case gives 12,514 bits with C++ alone,
12,921 with local JS matching and exactly 13,018 after weighting.
For the converse, any weights attaining all prices must raise every
relaxed path to at least its input's verified price. The certificate
supplies 27 such paths and nonnegative integer multipliers. Adding
their inequalities gives a total deficit of 5,520 bits and every
combined coefficient has absolute value at most 30. Thus 5,520 ≤
30 times the sum of absolute weights. The [integer replay](out/replay-parallel-extended.txt)
checks this argument edge by edge. The graph and finite certificates
were derived in this lab. Historical priority remains unverified.

## Replay and compatibility

Use CPython 3.12, Node 24.22.3, npm and a C compiler. The first mapping
check downloads a SHA-256-pinned zxing-cpp source archive.

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 -B -m unittest test_parallel_word
python3 -B parallel_eleven.py
python3 -B parallel_counts.py --extended
python3 -B parallel_word.py out/parallel-eleven/light-input.txt result.png --level L
```

Both required readers passed all 25 generated images. Of eight tested
reader versions, six recovered text and level on all 15 matrices
selected for comparison. Four C++ versions recovered every byte.
Java ZXing 2.3.0 and 3.5.3 returned FormatException throughout.
For the [extra tests](out/replay-reader-eleven.txt) on Linux x86-64 with
a JDK, run `python3 -B reader_prior.py fetch` followed by
`python3 -B reader_prior.py eleven`. Use only with tested readers.
Camera reliability is unmeasured.
