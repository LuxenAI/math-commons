# A sharp 575-bit bound for extensions at 10-M

Fix the following **23 Unicode scalars and 42 payload bytes** as prefixes.
The text and raw bytes may both be extended. In each comparison require the
same complete text, concatenated payload and correction level M in the two
[paired QR Model 2 grammars](README.md). Allow all segmentations of both
prefixes and tails, including splits through the displayed rows.

| Text | Raw bytes in hex |
|---|---|
| 中中”北±±”馈±馈ˇ览”ˇ | D6D0 D6D0 A1B1 B1B1 A1C0 A1C0 A1B1 C0A1 A1C0 C0A1 A1A6 C0C0 A1B1 A1A6 |
| ĄĄ§ˇ | A1 A1 A7 B7 |
| ”¨·”” | A1B1 A1A7 A1A4 A1B1 A1B1 |

**If the strict encoding first fits version 10, the least possible expanded
price over these extensions is 575 bits.** The [strict](out/prefix-23/attainment-strict.png)
and [expanded](out/prefix-23/attainment-expanded.png) witnesses use versions
10 and 5. The [554-bit 10-M input](v10_further.py) starts with ط· and
D8 B7 A1 A4. It falls outside this theorem. The general minimum at 10-M
remains open. Historical priority is unverified.

## Attainment and two controls

For a 575-bit plan use the rows above as declared Hanzi on 29, Byte on 4
and shared Hanzi on 30. Append Byte on 22 with these bytes and their exact
CP1251 decoding.

    A7 A1 AA A7 A8 B1 C0 8C C6 C1 D0 8C D6 D1 8D E6 FD F6 A7 B3 D1 D1 D1 9F

The lengths give 28+182, 24+32, 28+65 and 24+192 bits respectively.
The following shorter tail exercises the upper edge of version 10-M.

    C0 88 A7 A7 D0 88 A7 AF A3 CD A3 DD A3 ED A3 FD A3 A7 A3 C2 A0

Let X and Z be the strict bit minima at narrow and middle widths.
Version 10-M requires X ≥ 1,457 and Z ≤ 1,728.

| Input | X | Z | Expanded | Versions |
|---|---:|---:|---:|---|
| First tail, 24 bytes | 1,462 | 1,723 | 575 | 10 → 5 |
| Second tail, 21 bytes | 1,462 | 1,731 | 551 | 11 → 5 |
| Second tail with one initial 中 and D6 D0 removed and a final ! and 21 added | 1,456 | 1,726 | 546 | 9 → 5 |

The 551-bit input misses the middle limit by three bits. The last row
changes the prescribed prefix and lands exactly on version 9 capacity.
The replay checks the minima with the optimizer, independent cuts and
the expanded projection. Both readers check all six symbols.

## The cut after the 23rd scalar

Suppose an expanded spelling costs at most 574 bits at narrow widths.
Every payload byte costs at least 10/3 data bits on average, so all
the copies below fit narrow count fields. Enumerate each scalar's
reversible byte spellings against the known bytes. No matching partial
path can extend beyond the 42 bytes before or at this cut. The only
strict factorization is

    D6D0 D6D0 A1 B1B1 B1 A1C0 A1 C0A1 B1 C0A1 A1 C0C0 A1 A1A6
    C0 C0 A1B1 A1A6 A1 A1A7 B7 A1B1 A1

For the expanded prices keep the least cost by offset, active assignment
and mode. Relax implicit byte guesses. Every prefix scalar is non-ASCII
so no packing phase is needed. These are all surviving records.

| Consumed bytes | Assignment | Mode | Minimum bits |
|---:|---:|---|---:|
| 35 | 15 | Byte | 782 |
| 41 | 15 | Byte | 378 |
| 42 | 29 | Byte | 386 |
| 42 | 29 | Hanzi | 387 |
| 42 | 30 | Hanzi | 359 |

The 41-byte state must emit B1 next. The corresponding strict word
must begin at the A7 of A7 A1 A4. No catalogue pair satisfies both,
including a mode change. A missing UTF-8 identity has equal first
bytes, and ASCII cannot start with either required byte.

All remaining states therefore have an expanded lead

    q = A7 A1 A4 A1 B1 A1 B1.

Write x and y for a strict and expanded word of the same next scalar.
The next residual r satisfies q y = x r in byte concatenation.
Neither ASCII nor shared Hanzi on 30 can start at this q. Use the
359-bit price as a common baseline. Opening the first suffix assignment
costs at least 24, or 28 if the mode is Hanzi. This remains true if the
prefix ended on 29 and the segment continues, because its listed premium
is 27 for Byte or 28 for Hanzi. Changing modes on that page adds a header.
A later assignment change costs at least 24 and any extra mode header at
least 12. Only assignments carrying non-ASCII words need to be counted.
We may ignore extra declarations and count standalone ASCII headers
separately.

## Two strict prices

The first two strict words require page 29, and the third requires page
15. An implicit plan or an initial implicit Byte run cannot supply those
words. Greedily intersect the strict Byte assignment masks, opening a new
run when the common mask becomes empty. Every native word also offers
its page in Byte. Each maximal prefix is a longest possible first run,
so deleting that prefix leaves no more runs than any other first choice.
Induction gives the minimum number of runs. Ignore ASCII in this partition.

The strict prefix has 21 runs and 11 Hanzi-eligible words, no Kanji and
a final mask consisting only of 15. Count the seven pending bytes now,
because total raw lengths must agree. Each continuation consumes exactly
the seven bytes plus the length emitted by the expanded continuation.

* At narrow widths copy the runs as declared Byte, attaching ASCII to
  neighbors. Use one two-cell Hanzi segment for the first two strict
  words. It saves two bits, so the starting charge is
  8·42 + 24·21 − 2 = **838**. As in the [greedy cover](BOUND224.md),
  a leading UTF-8 byte order mark can be attached to its preceding
  UTF-8 scalar or have preceding ASCII attached without adding a run.
* At middle widths each assignment run needs at least a declaration
  and a data segment. Charge 32 plus eight per byte. In a native segment
  of length n the saving is 2+3n for Hanzi and 6+3n for Kanji. Bound
  these by 5n and 9n respectively. The first two words form a separate
  block on 29 followed by the forced switch to 15. Their maximum saving
  is eight, attained by a single two-cell segment. This gives a lower
  starting charge of 8·42 + 32·21 − 5·11 + 2 = **955**.

For the expanded continuation use h native cells, b non-ASCII Byte
scalars, t Byte bytes beyond one per such scalar and a ASCII scalars.
Write j for further successful intersections in the greedy strict cover.
Let V be five per later Hanzi-eligible strict word or nine per later
Kanji-eligible word. For any strict factorization these are necessary
tests, with the middle one applied to a middle optimum.

    X ≤ 838 + 40h + 32b + 8(t+a) − 24j
    Z ≥ 955 + 48h + 40b + 8(t+a) − 32j − V      when a ≤ 2

The ASCII condition in the second line ensures that even neutral strict
segments cost at least eight per character. The first line and the
version 9 threshold require at least 619 further bits of strict copy
charge. Each expanded body bit can contribute at most four. With at
least 24 opening bits this forces j ≤ 6.

## A single assignment after the cut

Any page with only multibyte high words contributes at most 40/13 per
data bit, including native modes, with a lower ratio for ASCII. Even
191 data bits cannot supply 619. On page 20 the inverse closure from
a first return to alignment consists of EF BD, BD EF and EF BD BD EF.
Indeed remove y from the end of x r whenever this leaves a nonempty
predecessor, including one-byte overlaps. All residuals stay high so no
ASCII rotation enters. A negative lead cannot recover. Such a recovery
would require x to be a proper suffix of a two-byte y, ruled out by the
catalogue. The prescribed q is absent.

On any remaining page every expanded word has length one. A negative
lead could never recover, so the lead stays nonnegative. While positive
it contains only high bytes. ASCII is possible only after alignment,
when all further words must be identities. Drop ASCII, keep all high
words, and apply the same mask test after alignment. The [finite
checker](prefix_23.cpp) keeps the maximum V for a common queue, mask and
j at a fixed page and number of words. All continuations from that state
are identical for these tests. There are at most 23 high words under
the ceiling. The checker includes 24 as a control.

| High words b | Possible j through six at alignment | Maximum V |
|---:|---|---:|
| 0–18 | none | — |
| 19 | 5 | 0 |
| 20 | 4, 5, 6 | 0 |
| 21 | 2, 4, 5, 6 | 0 |
| 22–24 | 1 through 6 | 0 |

Only page 22 reaches alignment. For a ASCII characters reserve at least

    min(8a, 14+ceil(10a/3), 13+ceil(11a/2)).

If any Numeric header occurs, the second term is a lower bound even
with other modes. With only Alphanumeric and Byte, the analogous
statement holds for the third term when Alphanumeric occurs. Otherwise
all ASCII is Byte. The narrow test excludes b below 21. At b = 21, 22
or 23 the ASCII allowances are two, one and zero. The narrow test allows
at most two, three and four joins respectively. The middle test then
requires at least 1,731, 1,739 and 1,747 bits. At b = 24 six joins
instead allow 1,723, the attained middle price.

## More than one assignment

Start with 48 opening bits. Charge 13h+8(b+t) plus ceil(10a/3) for data.
The narrow copy test leaves fewer than 60 opening bits in every case.
Thus there are exactly two openings, with no extra header or neutral
mode. Reprice ASCII at eight bits and charge another four for each
Hanzi opening. The only possible counts are below. The last two columns
are the upper limit on j and lower limit on 32j+V.

| h | b | t | a | j limit | Required credit |
|---:|---:|---:|---:|---:|---:|
| 0 | 20 | 0 | 0 | 0 | 27 |
| 1 | 18 | 0 | 1 | 0 | 3 |
| 1 | 18 | 1 | 0 | 0 | 3 |
| 1 | 19 | 0 | 0 | 1 | 35 |
| 2 | 17 | 0 | 0 | 0 | 3 |
| 3 | 16 | 0 | 0 | 0 | 11 |

Only the two-cell row can use Hanzi in place of Kanji.
The native label H there admits either 29 or 30 at each step, which
also covers shared Hanzi returning after another page. In the one-extra-
byte row, Kanji needs page 20 and the Byte group needs both singleton and
multibyte words. This too requires page 20, already excluded above.

The checker considers all one-byte assignments, including halfwidth
words on 20, in both orders with each possible native group. For two
Byte groups it permits one change to any page, even the current page.
At every step it consumes x from the front of q y, preserving the full
remaining bytes. The catalogue rules out a proper suffix x of a longer
y throughout these cases. Since y has length at most two, a negative
lead cannot return. From the empty residual take every possible restart.
A lone ASCII in Byte may rotate a low front byte or preserve alignment.

For the two Byte groups no joins are allowed. With e bytes left, every
additional eligible native strict word shortens the lead by one. The
last shortening has zero native credit by direct catalogue inspection,
and at alignment no further shortening is possible. Thus at most
9 max(0,e−1) more credit remains. Prune below the required 27. The
two-Byte test and all ten mixed tests finish without a qualifying
alignment. This proves the exclusion through 574.

## Replay

After [setup](README.md), run `PYTHONPATH=.deps:. python3 -B prefix_23.py`
in the repository. The [checker](prefix_23.py) regenerates the catalogue,
compiles the queue search with g++ and C++20, checks the complete join
table, and verifies the witnesses. The [transcript](out/replay-prefix-23.txt)
and six images record the results.
