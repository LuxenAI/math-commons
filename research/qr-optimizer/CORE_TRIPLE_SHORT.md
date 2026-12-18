# Exact fills and an encoder for every shortest peak-three core

In the [declared clean BMP model](CORE.md), require a whole ECI 20
block `81 61` at lead one, a peak of exactly three and one core
between consecutive simultaneous alignments. The [shortest possible
length](CORE_TRIPLE_LENGTH.md) is 78 scalars. At that length there are
**60 texts and 2,592 distinct text and raw-byte pairs**.

The [direct encoder](core_encode.py) now accepts every one of these
pairs. It minimizes the price even against arbitrary competing
segment and declaration boundaries under the [reader contract](PROJECTION.md)
for each fixed pair. Replacing the isolated Byte word by Kanji saves
one version on **450 pairs**. Sixteen of those save a version at both
L and Q. Both readers return the same text and level and zxing-cpp
also recovers the same bytes within each comparison.

| Level | Savings | Exact fills | Shortest exact fill in bytes | Byte | Kanji |
|---|---:|---:|---:|---|---|
| L | 104 | 16 | [151](out/core-triple-short/L-0.txt) | [12-L, 2,601](out/core-triple-short/L-0-byte.png) | [11-L, 2,592](out/core-triple-short/L-0-kanji.png) |
| M | 162 | 27 | [151](out/core-triple-short/M-0.txt) | [14-M, 2,681](out/core-triple-short/M-0-byte.png) | [13-M, 2,672](out/core-triple-short/M-0-kanji.png) |
| Q | 200 | 35 | [152](out/core-triple-short/Q-0.txt) | [17-Q, 2,609](out/core-triple-short/Q-0-byte.png) | [16-Q, 2,600](out/core-triple-short/Q-0-kanji.png) |

**The minimum raw sizes for these exact fills hold even if the
scalar count can vary.** The [byte bound](CORE_TRIPLE_BYTES.md)
excludes fewer than 151 bytes and forces 78 scalars at equality.
The [151-byte census](CORE_TRIPLE_151.md) skips 2,600 bits. Among
the shortest cores 29 pairs at 152 bytes and six at 153 bytes
attain 2,600. Level H has no version reductions at 78 scalars.
Its smallest possible version 18-H requires [at least 84 scalars
and 165 bytes](CORE_TRIPLE_CAPS.md).

## All margins from zero through eight

For each capacity the nine-bit reduction changes the version if
the new symbol has zero to eight bits left. All 27 combinations occur.
Each entry gives the fewest bytes achieving that margin **at 78 scalars**.

| Spare bits | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11-L | 151 | 152 | 151 | 151 | 152 | 151 | 152 | 151 | 151 |
| 13-M | 151 | 152 | 154 | 153 | 151 | 152 | 152 | 151 | 152 |
| 16-Q | 152 | 151 | 152 | 152 | 151 | 151 | 152 | 152 | 151 |

Each of the 25 cells at 151 or 152 bytes is also minimal for any
length by the same argument as the exact fills. For 13-M with two
or three bits left this table only minimizes at length 78.

## Proof

1. Restore all word labels on the [60 shortest paths](CORE_TRIPLE_PRICE.md).
   The [path checker](core_triple_151.py) compares every row on
   every path with the [compact table](core_template78.txt). Its
   first section lists 85 word sets. The next five sections specify
   consecutive runs of 21, 13, 3, 5 and 36 words. There are 15
   choices for the second run and four for the fourth. The 60
   combinations have distinct text.
2. Within any row the distinct byte alternatives are prefix-free.
   This makes the byte choices recoverable from left to right given
   the text. Group all labels with identical bytes. An isolated
   variable word is priced using both fixed neighbors. Eight paths
   have two adjacent variable positions. There the encoder minimizes
   over their joint choices, including their shared boundary and
   both outside transitions. No run has three variable positions.
   Every count fits and there are no packed words. Therefore these
   minima compose without interference.
3. The [checker](core_triple_short.py) restores the more expensive
   Byte alternative at the sign. Apply the [whole-block argument](CORE_TRIPLE_ALL.md)
   separately on all 60 graphs. There are 178 distinct effective
   assignment and block combinations and 785 JS segment bitstreams.
   Obsolete ECI 0 projects to 2 for the C++ converter. The JS
   assignment aliases are covered as in the [projection proof](PROJECTION.md).
   There are 69 reachable declaration states per graph and 11,029
   surviving choices overall. Every competing path factors into
   the same table. Conversely every merged table path passes both
   decoder checks. The marker is forced and toggling it saves
   exactly 3, 9 or 7 bits at the respective widths.
4. Serialize all 7,514 Kanji-marked label combinations at each width.
   Group by the complete input and compare the three minima per pair
   to the direct encoder. The [prices](out/core-triple-short/prices.csv)
   range from 2,412 to 2,543, 2,554 to 2,709 and 2,662 to 2,819.
   Each pair uses middle widths at every level. Counts at raw sizes
   151 through 155 are respectively 162, 1,080, 990, 324 and 36.
   The 151-byte subset matches its earlier digest exactly.

The [replay](out/replay-core-triple-short.txt) includes 54 freshly
rendered images verified by zxing-cpp 2.3.0 Plain and @zxing/library
0.23.0 under Node 24.22.3. The same required nine-word prefix gives
the [Java incompatibility](CORE_JAVA.md). Historical priority is
unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and a C++17 compiler.
The last command runs only the table encoder and reader checks.

```sh
export PYTHONPATH=.deps:.
python3 -B core_triple_151.py
python3 -B core_triple_short.py
python3 -B -m unittest test_core_triple
python3 -B core_encode.py out/core-triple-short/Q-0.txt result.png --level Q
```
