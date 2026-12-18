# A sharp 68.56% grid reduction with fixed text and bytes

The [984-byte test](out/core-cycle/L-411.txt) fits **20-L with seven
bits to spare** when the two pinned readers infer the character set.
Requiring at least one explicit ECI declaration takes **39-L**, with
a 21-bit overflow at 38-L. The area saving is 1 − 97²/173² before
the quiet zone. Each row below compares two encodings of one synthetic
input. The four rows use different inputs.

| Level | Scalars | Bytes | With declarations | Automatic | Area saved |
|---|---:|---:|---|---|---:|
| L | 494 | 984 | [39, 21,637 bits](out/core-cycle/L-411-old.png) | [20, 6,881 bits](out/core-cycle/L-411-new.png) | 68.56% |
| M | 368 | 732 | [38, 15,967 bits](out/core-cycle/M-285-old.png) | [20, 5,243 bits](out/core-cycle/M-285-new.png) | 67.06% |
| Q | 254 | 504 | [37, 10,837 bits](out/core-cycle/Q-171-old.png) | [20, 3,761 bits](out/core-cycle/Q-171-new.png) | 65.44% |
| H | 201 | 398 | [37, 8,452 bits](out/core-cycle/H-118-old.png) | [20, 3,072 bits](out/core-cycle/H-118-new.png) | 65.44% |

These percentages measure the effect of permitting automatic detection.
The older optimizer already models some implicit encodings. Use the
[fixed reader contract](PROJECTION.md). Both readers must recover the
same Unicode text, C++ must return the prescribed bytes and each pair
must preserve the correction level. **Portability is limited.** See
the [reader results](CORE_IMPLICIT.md) for failures on other libraries.

## Why a long prefix helps

In the [seed](core_cycle_seed.txt) the first 15 JS characters use Hanzi.
The C++ reading runs ahead. For example, when the next JS character
is ←, C++ has already emitted it. The Hanzi bytes for ← read as ∩
under assignment 30. The cycle

    ← → ∩ → ℃ → ⊥ → ￥ → ＄ → ←

uses assignments 30, 30, 28, 30, 30, 30. A second copy of any cycle
character can be placed just before its outgoing edge, using assignment
29 to return the same character. Doubling each gives twelve Hanzi words
with a fresh assignment at every step. At wide widths the declared
price is 12 × (12 + 20 + 13) = 540 bits. In the automatic reading all
twelve words extend a single Hanzi segment for 156 bits.

[The constructor](core_cycle.py) also inserts copies between adjacent
equal pages of the seed. For n extra scalars set k = floor((n − 4)/10).
Insert k cycles and then n − 6k copies, prioritizing the 4 + 4k
boundaries that need a change. The resulting prefix has 15 + n cells.
All neighboring pages differ. Each input fixes the resulting text and
raw bytes before either price is minimized.

## Independent fixed-input minima

The [price table](out/core-cycle/prices.csv) covers 452 inputs with
4 ≤ n ≤ 455 and all 1,171 level comparisons where the declared symbol
fits. At n = 456 even 40-L fails with declarations. For all 453 values
the [reverse parser](core_double.py) proves the declared costs below
without requiring the specified prefix, lead or segmentation. It
enumerates every C++ block, checks candidate JS segments against the
real parser and carries both text cursors independently. A Latin-1
prefix fails at byte one. There are 141 distinct block queries and
445 segment bitstreams. All data prices include headers and precede
the terminator.

| Count widths | Declared bits | Automatic bits |
|---|---:|---:|
| 1–9 | 2,843 + 41n − (n − 6k) | 1,460 + 13n |
| 10–26 | 3,010 + 43n | 1,538 + 13n |
| 27–40 | 3,142 + 45n | 1,584 + 13n |

At narrow widths a copy on 29 costs one bit less in Byte. If the
automatic Hanzi run exceeds the narrow count limit, that entry is a
relaxed lower bound already above 9-L capacity. The automatic prices
follow from the prefix argument below and the [suffix proof](CORE_IMPLICIT.md).
A separate [JS-only search](js_floor.js) matches the automatic
prices in all three bands on the four displayed inputs. Rendering and
reading the actual PNGs establishes attainment in the chosen versions.

## A lower bound on the remaining area for arbitrary prefixes

Keep any suffix from the [83-scalar layouts](CORE_EURO_SHORT.md).
Replace the first 15 words by **any nonempty sequence of m Hanzi
cells** satisfying these conditions.

* Use the 7,115-letter alphabet rebuilt by [the checker](core_cycle_bound.py).
  Each letter decodes the same in native Hanzi in both readers.
* A declared reading of these cells exists with one JS Hanzi word
  per cell, using assignments below 128. At the cut it has emitted
  the replacement text followed by ｡ on C++, leaving partial byte
  E2 on assignment 20. The JS output is the replacement text.
  This is precisely the seed state needed to resume the prescribed
  suffix. A change of assignment must finish the preceding C++ unit.
* Both versions being compared must exist. Competitors may use any
  segmentation in the pinned contract. No lead limit applies to them.

For an automatic plan, each prefix cell is forced. Its first byte is
high, excluding packed modes. The C++ guesses 3, 20 and 26 cannot
produce the requested scalar from its first one or two bytes. UTF-8
cannot extend past it because the scalar's UTF-8 bytes do not begin
with the cell. A BOM at such a boundary is also excluded. Kanji uses
20 and Hanzi uses 32. This leaves only the matching two-byte Hanzi
cell. Induction fixes the whole prefix. The next scalar ｡ forces
Byte mode, so no segment can absorb the cut. The removed prefix
contributes no bytes to either guess. The [suffix test](CORE_IMPLICIT.md)
thus leaves exactly the same 572,184 eligible seed pairs.

Let n = m − 15, possibly negative. For a price row with automatic
cost p in the band of a proposed version u, any fit requires

    n ≤ floor((capacity(u, level) − p) / 13).

The middle declared cost d of that row grows by at most 2 × 83
when priced at wide widths. There are at most 83 headers and a Byte
header stays unchanged. The old wide prefix costs 547 bits. Each
replacement cell costs at most 45 bits including a fresh declaration
and header. The suffix begins with Byte on 20 and therefore keeps its
original price. This supplies a declared upper bound

    d + 166 − 547 + 45m = d + 166 + 128 + 45n.

The same bound suffices at all narrower widths. Splitting a long
Hanzi run into single cells fits the bound, even when its count
would overflow. If the bound exceeds 40 capacity, use 40 as the
version ceiling by the existence assumption.

For each level and u from 1 to 40 take the maximum declared bound
over all 4,019 price rows with n ≥ −14. Convert that upper bound to
a version ceiling v. The remaining area fraction is at least
(17 + 4u)² / (17 + 4v)². The smallest fractions are **9409/29929**
at L, **9409/28561** at M and **9409/27225** at Q and H.
All four are attained above. This rules out 40-L to 20-L within
these hypotheses. Different suffixes and prefixes using other
modes remain open. [Historical priority](PRIOR.md) remains unverified.

## Replay

Use the [pinned setup](CORE_ORDER.md#replay). The proof reads the
price table produced by the 83-word checker.

    export PYTHONPATH=.deps:.
    python3 -B core_implicit.py
    python3 -B core_cycle.py
    python3 -B core_cycle_bound.py
    python3 -B core_encode.py out/core-cycle/L-411.txt result.png --level L

See the [fixed-input replay](out/replay-core-cycle.txt) and
[area certificate](out/replay-core-cycle-bound.txt).

## Independent encoder control

[Segno 1.6.6](https://pypi.org/project/segno/1.6.6/) reproduced all
four version-20 results when supplied the raw segments and modes. Both
pinned readers accepted the images. Segno's automatic text input
produced the intended text with different bytes. Raw input preserved
the bytes with different text. On the L example those runs produced
28-L and 22-L respectively, so neither is a valid baseline for the
fixed-pair question. The [control](core_cycle_prior.py) and
[transcript](out/replay-core-cycle-prior.txt) distinguish finding a
minimum from rendering a known plan. This comparison leaves the
historical priority of the area bound open.

    python3 -m pip install --only-binary=:all: --no-deps --target .tmp/prior/site segno==1.6.6
    PYTHONPATH=.deps:.:.tmp/prior/site python3 -B core_cycle_prior.py
