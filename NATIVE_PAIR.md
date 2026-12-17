# A one-bit cutoff that works across eight reader builds

Take five repetitions of [漢汉](out/native-pair/Q-10.txt). The form 漢
uses Kanji bytes `8A BF` and 汉 uses Hanzi bytes `BA BA`. The exact
data occupy 20 bytes. At Q correction, the smallest encoding with a
character-set declaration takes **385 bits**. Version 4-Q holds 384.
The same text and bytes take **270 bits** in automatic mode, fitting
3-Q. The grid drops from [37 × 37](out/native-pair/Q-10-old.png)
to [29 × 29](out/native-pair/Q-10-new.png), a **38.57%** saving.
Both images passed all eight tested reader builds.

## Two different claims

Use the same [Model 2 reader and price contract](HANZI.md).
A *cell* is a Unicode scalar plus its two raw bytes in the common
native table. A single scalar can have both a Kanji and a Hanzi cell.
The bytes choose the cell. Call the 6,872 shared Kanji cells and
the 7,104 shared Hanzi cells also readable by C++ on 29 *strict*.
This definition uses the two pinned readers.

1. Across arbitrary strings of these **13,976 strict cells**, switching
   from the best plan requiring an ECI to allowing automatic decoding
   saves at most seven versions. The area limits below are sharp at
   each correction level. This includes declared competitors with
   different C++ scalar boundaries. Compare only pairs that fit.
2. For **all 13,989 shared cells**, the [direct encoder](native_pair.py)
   computes both exact prices provided the string does not contain
   adjacent ” and ± with a later 亥. The all-Hanzi proof handles that
   case as well for pure Hanzi. A separate [exact recurrence](NATIVE_EXACT.md)
   now covers all remaining inputs, including actual [boundary shifts](CORE_NATIVE_SHIFT.md).

| Level | Cells | Runs | Hanzi runs | Declared bits | Automatic bits | Versions | Area saved |
|---|---:|---:|---:|---:|---:|---|---:|
| L | 325 | 323 | 161 | 13,913 | 9,391 | 31 → 24 | 35.77% |
| M | 237 | 237 | 119 | 10,193 | 6,875 | 30 → 23 | 36.70% |
| Q | 10 | 10 | 5 | 385 | 270 | 5 → 3 | 38.57% |
| H | 142 | 141 | 71 | 6,078 | 4,104 | 31 → 24 | 35.77% |

A separate [302-cell Q input](out/native-pair/Q-302.txt) attains
40-Q to 33-Q. Each row uses its own input. All ten images passed
all eight reader builds.

## Forcing the boundaries

Start with a known automatic stream of native cells. Every competing
declared JS reading must preserve the cell boundaries by the
[16-state suffix proof](CORE_NATIVE_ALIGN.md). This fact allows
arbitrary C++ disagreement at segment boundaries.

The [new checker](native_bound.py) separately enumerates the possible
C++ edges. Use the same reverse comparison as in the [Hanzi proof](HANZI.md).
All raw bytes are at least 40 hexadecimal, so there are no digits
to complete a four-byte Chinese spelling. The target scalars are BMP,
leaving only UTF-8 as a possible three-byte spelling. No singleton
on any effective page can spell a cell's character from its last byte.
Consequently the suffix residual cannot turn negative. Its only possible
departure from zero is 亥, `BA A5` versus `E4 BA A5`.

To return to zero, a singleton must spell the scalar from the **first**
byte of its pair. Here is the complete list. The last column is forced
because an ECI change cannot split a JS cell and the pages are single-byte.

| Cell | C++ page | First output | Next output |
|---|---:|---|---|
| A1 A6 | 21 | ˇ | ¦ |
| A1 AE | 9 | ‘ | ® |
| A1 B1 | 15 | ” | ± |

The first two second outputs never occur in the common native alphabet.
Thus a shift requires ”± followed by 亥. In an automatic stream none
of these three pages is available, so C++ always stays aligned there.
Both automatic readers share its boundaries by [automatic alignment](CORE_AUTO_ALIGN.md).

## Pricing and proving the ceilings

On each aligned Kanji pair only C++ 20 works. It can use native Kanji
or Byte, with Kanji always cheaper. Every Hanzi pair needs native 32
when automatic. Thus an automatic Byte segment cannot bridge two
Kanji runs separated by Hanzi. The common native cells have no second
mode giving the same text and bytes. An aligned declared route must
start with an ECI. It uses 20 for Kanji and 29 or 30 for Hanzi,
with exactly the [Hanzi run prices](HANZI.md) on each Hanzi stretch.
The page sets are disjoint, so the stretch prices add. This proves
claim 2 including impossibility of the declared branch when a cell
admits neither page.

For claim 1, take n strict cells, k alternating runs of native modes
and t Hanzi runs. Let b be 0, 1 or 2 in the three count bands. The
automatic minimum and an upper bound on the declared minimum are

    A = 13n + (12 + 2b)k + 4t
    D ≤ A + 12k − [b = 0] max(0, t − (n − k)).

To obtain the second line declare 20 or 29 at each run, using Byte
for singleton Hanzi runs at narrow widths. At most n − k Hanzi runs
can have more than one cell. This construction still bounds D when a
shifted route is cheaper. Alternating runs of 漢 and 汉 with surplus
cells assigned to distinct Hanzi runs first attain the upper bound
by claim 2. Neither these runs nor any feasible segment in the formulas
can overflow its count field.

Suppose the unrestricted optimum is smaller than the declared one.
It must be automatic, so A fits. For each of the 160 capacities and
each k, t is floor(k/2) or ceil(k/2). Take the largest n allowed by A
since the declared bound is increasing in n at every width. Find its
first declared fit, capped at 40, and maximize over k and t. The
[complete scan](out/native-pair/ceilings.csv) bounds every improvement,
including inputs whose best declared plan uses a shifted reading. The
[replay](out/replay-native-bound.txt) compares exact fractions of squared
grid sides without quiet zones and constructs attaining pairs.

## Reader coverage and replay

With the [pinned setup](CORE_ORDER.md#replay), run

    export PYTHONPATH=.deps:.
    python3 -B native_bound.py
    python3 -B native_pair.py out/native-pair/Q-10.txt small.png --level Q
    python3 -B native_pair.py out/native-pair/Q-10.txt declared.png --level Q --declared
    python3 -B -m unittest test_native_pair

For optional extra readers on CPython 3.12, x86-64 Linux, OpenJDK
21.0.13 and Node 24.22.3, populate the hash-checked cache once.

    python3 -B reader_prior.py fetch
    python3 -B native_readers.py
    python3 -B hanzi_readers.py

The [44-image alphabet control](out/replay-native-readers.txt) tested
native mode in batches, repeated under ECI 20 and 29 on strict cells,
and tested strict Hanzi as Byte on 29. Both Java ZXing versions
(2.3.0 and 3.5.3) differed on the same 14 native words. In isolation,
`81 5C` becomes U+2014 instead of U+2015, `A1 A4` becomes U+30FB
instead of U+00B7, `A1 AA` becomes U+2015 instead of U+2014, and the
remaining eleven give replacement characters. This leaves **13,975**
native pairs in agreement in these controls. The other builds are
@zxing/library 0.23.0, @nuintun/qrcode 5.1.0 and zxing-cpp 2.2.0,
2.3.0, 3.0.0 and 3.2.2. All C++ builds also check raw bytes.

The [individual image control](out/replay-hanzi-readers.txt) records
the selected comparisons. These tests use ideal symbols. They provide
no camera guarantee or historical priority claim.
