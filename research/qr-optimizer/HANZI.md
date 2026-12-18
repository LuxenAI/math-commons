# Exact QR prices over 7,117 Hanzi characters

Take any nonempty text T over the [shared native Hanzi table](mappings.py).
Fix the raw bytes R to the concatenation of its two-byte cells. Fix
L, M, Q or H. The [reader contract](PROJECTION.md) requires exact text in
zxing-cpp 2.3.0 Plain and @zxing/library 0.23.0 under Node 24.22.3,
plus the exact raw payload in C++. Use one valid Model 2 symbol with
ordinary QR modes, subset-1 Hanzi and optional ECI. Exclude malformed
data, structured append, FNC1, normalization and detector effects.

We compare the minimum with at least one explicit character-set
declaration (ECI) to the unrestricted minimum. The latter is attained
without ECI. The same text and raw data are required on both sides.
Prices count every header before termination, padding and parity.

## Result

Let n be the number of characters. For the declared branch assign each
cell one of its compatible pages, listed below. Remove the flexible
cells and count runs of equal pages in what remains. Let K be this
count or one, whichever is larger. Restore the flexible cells using
the placement rule below and let s count the singleton runs on page 29.

| Version | Minimum allowing automatic | Minimum requiring ECI |
|---|---:|---:|
| 1–9 | 13n + 16 | 13n + 28K − s |
| 10–26 | 13n + 18 | 13n + 30K |
| 27–40 | 13n + 20 | 13n + 32K |

An impossible assignment means the declared branch is infeasible.
An over-capacity formula excludes a fit. No calculated fit can overflow
a count field in its band. See the [direct encoder](hanzi.py) and
[independent short-input tests](test_hanzi.py). The formulas produce
one plan per band in linear time before rendering.

| Effective C++ pages for the exact pair | Cells | Example |
|---|---:|---|
| 29 only | 6,991 | 汉 |
| 30 only | 1 | · |
| 29 or 30 | 113 | 、 |
| Neither, with no other assignment | 12 | —, ⅰ through ⅹ and € |

## Why a competitor cannot move a byte boundary

The [checker](hanzi_bound.py) builds the automatic table from the actual
JS unpacker and pinned C++ converter. Every byte is A1–FE hexadecimal.
Relax the C++ decoding to an independent choice of any accepted effective
page per scalar, plus native 32 and all automatic guesses. This includes
the Latin-1 prefix of an explicit route. Packed ASCII is impossible.
The [source conversion model](PROJECTION.md) is stateless, keeps the
BOM, and cannot substitute U+FFFD in this text. Enumerate high-byte
singletons, pairs on 20, 25, 26, 28, 29, 30 and 32, and canonical UTF-8
triples. Four-byte UTF-16BE or UTF-8 needs supplementary text. Four-byte
GB18030 needs digits. Neither occurs.

Read equal text suffixes from the right. Let p be the extra prefix of
the competing bytes for the suffix already processed. For the next
character let x denote its canonical pair and y any competitor spelling.
The new residual r must satisfy `y p = r x`. The only way to cross to
an excess on the other side is for y to be a one-byte suffix of x with
p empty. Enumeration finds none. Starting with the empty residual ε
and omitting unchanged words there, closure gives exactly four edges.

| p | Character | x | y | r |
|---|---|---|---|---|
| ε | 亥 | BA A5 | E4 BA A5 | E4 |
| E4 | 滗 | E4 E4 | E4 E4 | E4 |
| E4 | 桎 | E8 E4 | D1 E8 | D1 |
| D1 | 蜒 | D1 D1 | D1 D1 | D1 |

No nonempty residual can return to ε. The full bytes are equal, so all
C++ boundaries coincide. This argument allows arbitrary intermediate
disagreement with JS.

## Pricing the two routes

For each aligned pair only native 32 among the automatic C++ readings
can spell its character. A single Hanzi segment attains the lower bound.
Once any ECI occurs, every C++ byte before it reads as Latin-1. Thus the
first cell requires an initial declaration. The full effective page
enumeration gives exactly the table above.

JS has no Kanji spelling on these same pairs. Native Hanzi always works.
On 30 JS rejects Byte. On 29 every high byte here is a GB lead and a
valid trail, with no digit bytes. An odd Byte length would leave an
unmatched lead. On a whole pair JS Byte 29 gives exactly its target.
These statements are also covered by the [mixed alignment check](CORE_NATIVE_ALIGN.md).
A run of k cells can therefore take a single native header and 13k
payload bits. Byte costs 16k plus its header. Only a single cell on 29
at narrow widths saves one bit by using Byte. Splitting a run cannot
help since extra headers cost more than this discount.

An extra declaration cannot pay. Delete any run containing only
flexible cells by extending an adjacent run, coalescing equal neighbors.
This saves at least 28 header bits while removing at most three singleton
discounts. Repeat until all runs contain a forced cell, or only one
run remains. Between identical forced pages or at an outer edge,
place the flexible cells on the adjacent page. Between different
pages, put all on 30. This protects every possible page-29 singleton.
For wholly flexible text choose 29. These placements attain K and
maximize s among minimum-run assignments.

## Sharp area and version limits

For k alternating runs there are at least floor(k/2) runs on 29.
Each of n − k surplus cells can spoil at most one singleton. Thus
the narrow price is at most 13n + 28k − max(0, floor(k/2) − (n − k)).
It increases with k. The three simultaneous worst prices are
41n − floor(n/2), 43n and 45n. Alternating · and 汉 starting with ·
attains each. Unknown count overflow at an infeasible width has no
effect on the first version that fits.

For every length fitting the automatic price, scan all 40 capacities
at that correction level. Use the worst declared first fit, capped at
40 if that construction fails. This bounds any declared competitor
that fits anywhere. The [complete table](out/hanzi/ceilings.csv)
uses exact fractions of squared side lengths, excluding the quiet zone.

| Level | Sharp length range | Declared → automatic | Grid remaining | Lengths giving 40 → 20 by alternation |
|---|---:|---|---:|---:|
| L | 261–262 | 28 → 13 | 529/1849 | 500–525 |
| M | 201–204 | 28 → 13 | 529/1849 | 394–410 |
| Q | 144–148 | 28 → 13 | 529/1849 | 282–296 |
| H | 204–208 | 39 → 19 | 8649/29929 | 218–226 |

The largest drop is 20 versions at each level. The [equality table](out/hanzi/equality.csv)
gives the exact K threshold and number of attaining strings for each
length. Extend a prefix by one of 113 flexible choices without changing
its last forced page, by one of 6,991 page-29 choices or by the lone
page-30 choice. A new forced page increments K when it differs from
the last forced page, including the first. At length 261, level L
requires 261 runs. There are exactly 6991^130 × 6992 such inputs.
Their 11,745 declared bits exceed 27-L by one. The automatic 3,411
bits fit 13-L.

## Reproduce or use

With the [pinned setup](CORE_ORDER.md#replay), run from the lab root.

    export PYTHONPATH=.deps:.
    python3 -B hanzi.py '一路平安' wish.png --level H
    python3 -B hanzi.py '达·芬奇' name.png --level H --hex b4efa1a4b7d2c6e6
    python3 -B hanzi.py '达·芬奇' declared.png --level H --declared
    python3 -B hanzi_bound.py
    python3 -B -m unittest test_hanzi

The [replay](out/replay-hanzi.txt) includes 22 real images. The
[extra readers](out/replay-hanzi-readers.txt) agree on 一路平安.
Both Java ZXing releases read · as ・ on all 20 images containing it.
This difference applies to both encodings. Use the [mixed native cases](NATIVE_PAIR.md)
for larger reductions with eight-reader agreement.

The existing optimizer already matches all eleven automatic prices.
[Segno 1.6.6](PRIOR.md) reproduces every minimum when given the Hanzi
segment. Its default text input changes bytes and its raw input changes
text in these controls. See the [recorded results](out/replay-hanzi-prior.txt).
With Segno installed as in the prior-work note, run
`PYTHONPATH=.deps:.tmp/prior/site python3 -B hanzi_prior.py`.
The contribution here is the lower bound and its sharpness under the
specified reader contract. Historical priority remains unverified.
