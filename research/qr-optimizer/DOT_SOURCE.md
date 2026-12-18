# Supplying B7 before the shared Hanzi dot

In the forward [positive interval](NARROW_L.md), suppose that all
pending expanded bytes are high (at least 128), **none is B7**, and
the first exceptional middle dot has yet to appear. Allow the rest
of a Byte segment D on any one declared single-byte page or Shift
JIS halfwidth. Continue in shared Hanzi S containing the dot, then
finish on one declared singleton page C. There are no more multibyte
Byte words. Count from the given queue to the first alignment or
strict crossing.

Write m for the remaining non-ASCII Byte words, h for the remaining
S cells and d for base bytes beyond one per scalar with one unit
discounted per eligible native pair. The minimum of **m + 2d is 20**.
Adding either d ≤ 4 or h ≤ 2 raises it to **21**. The units are a
local integer score. The symbol prices below are in actual QR bits.

## Sharpness and measured complete inputs

The two rows have different text. Each comparison preserves that
row's complete text, raw payload and level L under the
[paired-reader contract](README.md). Start the local comparison
inside ECI 4. Its first remaining step sends A1 to B7.

| Queue | m | d | h | Score | Prescribed expanded | Minimum base | Minimum expanded |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1 A8 | 10 | 5 | 3 | 20 | 315 | 464 | 315 |
| A1 A7 A7 | 13 | 4 | 1 | 21 | 385 | 456 | 361 |

Both shrink from **4-L to 3-L**, or 33×33 to 29×29 modules.
For A1 A8 the next three steps in S send A8 to A1 A7, B7 to
A1 A4 and A1 to A1 B1. This leaves A7 A1 A4 A1 B1. For A1 A7 A7,
two A7 identities on 4 rotate B7 to the front. The dot leaves
A7 A7 A1 A4. These are the nine-word and ten-word ECI 22 endings
of [ROUND_PRICE.md](ROUND_PRICE.md).

## The cheap endings

All possible non-ASCII output bytes are high. There can be no
first ASCII rotation. By [LAST_GROUP.md](LAST_GROUP.md) C must
align. The [pass and two-mark bounds](ROUND_PRICE.md) exclude
d below three in C when m is below 87. At three, four, and five
or more d the corresponding word minima are 15, 10 and 9.
Thus C alone costs at least 18 in m + 2d. A larger word count
of 87 or more already proves our claim.

Only C prices 18 and 19 need closer inspection. Through five d
only pages 7 and 22 are possible. The replay enumerates every
high entrance with the [pass reconstruction](THIRD_PRICE.md).
All are on 22.

* At four d and at most ten or eleven words, respectively seven
  or thirteen entrances survive. Each has a unique A4 and ends
  in A1 A4. The prefix before that pair contains at least two
  bytes and its last pair is not an S output.
* At five d and nine words there is one entrance, A7 A1 A4 A1 B1.

The dot leaves A1 A4. Until C it can only stay intact or split
with A4 first. No S rule can consume both or start with A4.
The listed forms are intact, so the bytes after this unique dot
are complete S outputs.

## What must precede C

On a high queue the dot uses B7 or C2 B7 in the base. In both
cases it consumes a B7. At least one step must first create a B7.
Such a D step costs at least one. The only S steps that can first
create it use A2 B6, E3 80 8B or EF BC 97. They cost two, four
and four respectively, and all create B7 as the **second** byte.
The first of their two output bytes survives the step and is not
C2. At least one intervening S cell is required to consume it before
the dot. Thus an S source requires h ≥ 3.

Consider the B7 actually consumed by the dot. After that consumption,
all earlier bytes are gone. The bytes before A1 A4 are exactly
those emitted after that B7 and before the dot. For the four-d
entrances above, there can be no intervening S output since the
last pair of that prefix is not an S pair. At least two D words
follow the creation of that B7. This leaves at least 20 units
**after the first creation** including C.

The five-d entrance already costs 19. With h ≤ 2 there must be
one S cell after the dot and no S cell before it. Some D word
must follow the creation of B7. Otherwise the dot leaves just
A1 A4 and a single subsequent S cell cannot yield five bytes.
The case d ≤ 4 excludes this entrance directly.

Consequently the rest after first creation costs at least 19,
or 20 with either added restriction. Charging one for creation
proves the stated minima.

## A price depending on the actual queue

The guard QR_DOT_SOURCE refines that single unit. For a first B7
created in S the requisite strict word lies wholly inside the
queue entering S. Its final one or two bytes cannot be the first
one or two bytes of any S pair. This also rules out borrowing the
first byte of the source's own output. If already in S, test the
three literal substrings and their prices.

While in D, compute the minimum price of a relaxed requirement.
Seed the first byte or first internal pair of each strict word x
that can first create B7. Charge 1 + 2d for a D source, or 2d for
an S source when h ≥ 3. The requirement can be any one seed.
Trace it back through D with q + y = x + r. Here y is one byte.
The following are all possibilities with positive r.

* A letter or internal pair unaffected by the step stays required.
* A required single y supplied by a step implies the first byte or
  first internal pair of its x before the step.
* An internal pair a,y ending in the newly appended y implies
  the wrapped pair a,x[0] from the last byte to the first.
* A wrapped pair y,b implies the internal pair x[last],b.

Charge 1 + 2d on each supplying step. Ignore all other costs.
Shortest paths in this finite graph give lower prices for each
possible letter, internal pair and wrapped pair of the current
queue. Take the minimum over the requirements actually present
and add the applicable 19 or 20. The integer sentinel 30,000
can only lower the price.

## Scope of the C++ guard

Require forward order, no mark yet, an all-high queue lacking B7,
no spare Byte excess and at most 86 remaining Byte words. The
remaining openings must be exactly 52 bits on D or 24 bits in S.
These permit only S if needed and one final group with a 12-bit
data header and a declaration. A final K cannot terminate. Below
20 remaining d, the [Shift JIS theorem](SHIFT_EXIT.md) excludes
the one multibyte assignment that can cross. Thus C is necessary.
No assumption is made on the assignment history before the
current state or on omitted counts outside the interval.

For the same reason the pre-dot branch of [the phase
test](PHASE_PRICES.md) at 104 retained bits can use fewer than
20 **remaining** d. Its charge inequalities are unchanged. The
post-dot branch keeps its original cap.

## Replay

Run `python3 dot_source.py` after the [setup](README.md).
The checker reconstructs 1,315,840 C++ prices, tests eleven guard
cases and verifies all three S sources with actual three-cell
paths. It checks the narrow optima independently by
[disjoint cuts](cuts.py), and the expanded optima also by
[projection](projection.py). Both readers check the rendered
prescribed expanded paths and the four optimized symbols.
The [log](out/replay-dot-source.txt) includes the complete inputs.
Images are written to `out/dot-source/`. This is an original
derivation with no verified historical priority.

For a search benchmark use `python3 expanded_prices.py --case L 659 --tight --rows 150 151`
with and without `-DQR_DOT_SOURCE`, keeping QR_HKS32 enabled.
The two patterns both have 104 opening bits, 18–23 native cells,
32 words, zero Byte excess and no ASCII. They permit respectively
one or zero joins, six or five d, and 22 or 29 eligible base Kanji.
Forward visits fell from 976,739 to 782,196 and from 16,867 to
14,156. The reverse direction has zero visits in either build.
