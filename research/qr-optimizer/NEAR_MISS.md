# A sharp one-bit miss at version 9-L

With the fixed prefix below and **any one single-byte page** for the
last Byte segment, the least four-segment price reaching a version
10-L base is **692 bits**. At up to 25 ending bytes the largest narrow
base price compatible with a 10-L fit is **1,856 bits**, exactly the
9-L capacity. The threshold for needing version 10 is 1,857.

| Ending bytes | Base narrow X | Base middle Z | Expanded narrow Y | Minimum versions at L |
|---:|---:|---:|---:|---|
| 25 | 1,856 | 2,184 | 684 | 9 → 5 |
| 26 | 1,864 | 2,192 | 692 | 10 → 5 |

Each row is a different input. Within a row, both encoders preserve
the entire Unicode text and raw payload under the [reader contract](README.md).
The table gives exact prices in the two grammars. The bound across inputs
concerns only the specified four segments. Other prefixes and orders
remain open to improvements.

## Family and residual bytes

Start with UTF-8 Byte `ط` (ECI 26), shared Hanzi `·` (30), and ordinary
Hanzi `‘ぁ恕ˇ恕’恕‘罟　殉埂×彻”×章”‘琳隆薄挨章§“¤` (29). Append m ≥ 1
clean, reversible characters in one Byte segment C using any of the
19 single-byte pages in [pair_l.py](pair_l.py). ASCII is allowed.
Including declarations, the narrow price is 40 + 41 + 379 + 24 + 8m.
Both examples use C22 and end in U+00A0. [near_miss.py](near_miss.py)
specifies all bytes in hex.

All base word choices for the first 29 scalars can be checked before
knowing C. No candidate word reaches past the 58 fixed bytes. Both
undeclared guesses fail. The sole base factorization begins with ECI 24
and consumes 50 bytes, costing at least 1,019 narrow or 1,171 middle
bits by [disjoint cuts](cuts.py). Both minima are attained. The last
two words require ECI 29 and then Byte A4 on a different assignment.
Every possible last assignment can replace the minimizing one for free.

The expanded plan leads by `D5 C2 A1 EC A1 B0 A1 E8`. While the lead q
is positive, a base word x and a C byte y leave a residual s satisfying
`q y = x s` by concatenation. The lead cannot cross zero because C adds
only one byte per scalar. Equality is required by the end. Every byte
in q stays high since ASCII would require an ASCII first byte in x.
After alignment x = y is forced at every step.

## A circular reduction

Count H base words eligible for strict Hanzi and K eligible for Kanji
in the ending, whether or not those modes are used. Direct enumeration
of the reversible tables gives one to three bytes per high word x. Only
two-byte words can score. Every ECI 20 option forces a Kanji-eligible
word whose sole possible assignment is 20. A final alignment `x = q y`
always has a one-byte q and zero score. Aligned steps also score zero.

Before that last step x fits entirely in q. Permit a free rotation and
replace any consecutive x by y on the circle. This relaxation contains
every actual step. A reduction to one byte builds a tree of contiguous
blocks of the initial circle. Cutting before the first child of the
final contraction gives a linear parse of some rotation of the starting
bytes. For each substring and output byte, maximize the score over
binary and ternary splits, then close the zero-score one-byte rules.
Try all eight rotations and accept only roots allowing final alignment.

Only page 22 survives. Separate maximizations give **H ≤ 2 and K ≤ 1**
for any length. As a control, [reverse passes](ROUND_PRICE.md) through
27 steps on the original queue find no path with `8 − H − K ≤ 4`.
With a cap of 5 the first path takes 23 steps. Both examples replay the
literal queue and attain both native counts.

## Two prices constrain one assignment sequence

Fix a minimizing middle base plan. Count r changes of assignment on
entering successive non-ASCII ending words, starting at the A4 assignment
and ignoring ASCII. Each change requires a declaration and a new segment.
The ending contributes m + 8 base bytes.

For the narrow upper bound, use the minimizing prefix with the same
A4 assignment. Copy the r changes, using Byte except for ECI 20, which
packs entire runs as Kanji and saves three bits per word. ASCII can
attach to the preceding Byte run because the alignment word and all
later words are outside ECI 20. Thus

    X ≤ 1083 + 8m + 24r − 3K.

Through m = 27, reaching X ≥ 1,856 forces r ≥ 24 and at most three
ASCII characters. At middle widths any Numeric or Alphanumeric segment
that short costs at least eight bits per character with its header.
For each of the r changes charge 12 bits plus a 20-bit Byte opening.
A Hanzi opening can save two header bits and a Kanji opening six.
Either native mode saves three payload bits per eligible word. A Byte
segment spanning the prefix boundary pays its opening on the left.
This gives

    Z ≥ 1235 + 8m + 32r − 5H − 9K.

Using Z ≤ 2,192 and H ≤ 2 gives m + 4r ≤ 120 when K = 0 and ≤ 122
when K = 1. Since m ≥ r ≥ 24, the only possibilities reaching 1,856
are r = 24, K = 1 and m = 25 or 26. The narrow upper bounds are then
1,856 and 1,864, both attained. At 27 bytes even 1,856 is impossible.

Run `PYTHONPATH=.deps:. python3 -B near_miss.py`. The verifier compares
both width bands with the cuts bounds, checks the independent
[projection floor](PROJECTION.md) for each expanded price and decodes
both PNGs per input with the pinned readers. Outputs go to
`out/near_miss/`. The 25-byte input is also replayed at 10-L.
