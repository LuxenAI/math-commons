# What can follow S with only 24 header bits left?

Use the [same positive interval](NARROW_L.md) around the exceptional
middle dot. At an unmarked state suppose that only an S opening if
needed, and another 24 header bits, remain. After S these bits must
open one declared assignment with a 12-bit data header. In particular
reverse unmarked Latin-1 cannot be the only exit. A preceding declared
group after S would already use all 24 bits. Call any declared
single-byte assignment C.

## Reverse order

**At least five d remain necessary.** In physical order read the
reverse terminal first. This gives a base lead q. On a non-C page
it is one of AF or BD on 20, or 82 on 29. The catalogue also tests
crossings, which give BD. No 26 or 28 terminal is possible. Match
q+x=y+r on that same page until S. The complete sets of reachable
nonempty leads are

| Page | Possible residuals in hexadecimal |
|---|---|
| 20 | AF, BD, EF BD AF, EF BD BD |
| 29 | 82 |

There is no ASCII rotation since each first byte is high. UTF-8
identities missing from the catalogue cannot shorten a queue.
No lead contains A1 A4. By [the reverse pair test](PAIR_L.md),
this contiguous pair is necessary before entering S in physical order.

## Forward order

**At d ≤ 3 the exit must be C.** Every shortening step on a non-C
page spends two d. At entry the unmatched bytes still contain the
dot, or A4 followed by at least one shared pair. Therefore a single
shortening step must remove at least two bytes. Its only possibility
is on page 20 and removes exactly two, aligning from EF BD.
All preceding steps on 20 must preserve length, starting from A1 A4.
Even permitting every such step at zero cost gives only A1 A4, A4 A1,
89 4E and 82 9F. None permits the required ending.

## Crossings on C

At a strict crossing x has three bytes and q+y matches the first
two. Add the shortened rule for those two bytes, retaining its
original d. Even allowing this rule everywhere on its page, the
two-mark relaxation has no path from the dot on either of the two
affected pages, 13 and 16. This holds in both orientations. Thus a
C exit must align. The reverse pair relaxation requires at least
five d. Forward use the [sharp ending bounds](ROUND_PRICE.md).

In particular, with fewer than 87 non-ASCII Byte words left and
at most three d, all three d must go to C. At least ten non-ASCII
words and at least 15 words including ASCII are required. If the
current label is UTF-8, the [known-byte parser](PREFIX_PRICE.md)
may use zero d before and on the dot.

## Checks

Run `python3 last_group.py`, `python3 round_price.py` and
`python3 expanded_prices.py` after the [setup and earlier checks](README.md).
The replay uses the [previous arithmetic](REVERSE_GATE.md) with the
new test in both orientations. Each retained pattern is tested both
ways. At 647-L the old run also excluded every case. At 433-Q only
the last pattern needed this change to finish the replay.

| Price excluded | Profiles | Patterns | GB tests | New floor |
|---|---:|---:|---:|---:|
| 647-L | 2,945 | 208 | 57 | 648 |
| 433-Q | 3,164 | 382 | 14 | 434 |

The last Q pattern has 76 header bits, one native cell, 29 Byte
words, 14 excess Byte bytes, no joins, three d and no ASCII.
The forward run needed 58,032,943 visits. The reverse direction is
excluded immediately. The [best examples](VER10.md) are still
687 bits at L and 463 at Q.

## A final Kanji segment at 535-M

After the dot, move in reverse from S into Byte on a page other
than 20, with exactly 24 bits still to spend. If a native segment
is still necessary it can only be a final Kanji segment. Opening
a different Hanzi assignment costs 28. Staying on 29 and changing
to Hanzi costs 16 and leaves eight unusable bits. Neither a new
declaration nor an unmarked Latin-1 run can cost eight bits.

In physical order the only Kanji terminal leaves AF. No two-byte
Shift JIS word begins with AF. ASCII cannot rotate it. Therefore
**at most one more native cell** can be retained. The last-group
checker verifies these facts directly on the catalogue.

At 535-M this eliminates the expensive branch of a 100-bit
pattern with at least five of seven native cells, 35 Byte words,
eight excess Byte bytes, no ASCII or joins, at most two d and
two Kanji. The reverse run finished in 9,460,275 visits. The
whole exclusion used 3,786 profiles, 324 patterns in both
directions and 70 GB tests. The minimum at M is now at least
536 bits. The best verified example uses 554.

## The next M exclusion

At 536-M the arithmetic leaves 4,310 profiles with at most 1,190
spare score. This remains below the 1,200 needed to omit 24 header
bits. The same tests exclude 407 retained header patterns in each
direction and 86 GB cases. One pattern with 104 header bits, at
least 11 and at most 16 native cells, 28 Byte words with no excess,
three possible saved openings and four d took 604,710,360 forward
visits in the original replay. Thus the version 10-M minimum lies
between **537 and 554 bits**. Run `python3 expanded_prices.py`
and `python3 area.py` to check the exclusion and the example table.

## Two-mark prices on an arbitrary reverse singleton ending

After the last retained header, suppose the active assignment is C
and the queue has only high bytes. Every remaining non-ASCII word
appends one high byte. No first ASCII rotation is possible. Apply
the [pair calculation](PAIR_L.md) to the reversed catalogue of C
with charge 128d + 1 per non-ASCII word and original d costs. This
test starts from every adjacent pair in the current queue, including
the wrapped pair, or its single letter if it has length one.

A strict crossing would use a three-byte reversed x with the second
byte equal to y. Include x truncated to length two as an additional
rule with the original d cost, as in last_group.py. This relaxation
makes a crossing an alignment. The guard QR_REVPAIR therefore needs
no hypothesis on preceding labels. For the reverse R=104 pattern
with 5 to 9 native cells, 35 Byte words, 5 extra bytes, two joins,
two d, seven Kanji and no ASCII, 792,142 visits suffice.

With exactly 12 header bits left and a declared singleton page
active, only unmarked Latin-1 can follow. As in
[the terminal check](TERMINAL_PRICE.md), its only possible
terminal is 83 C3 against C3 in reverse order. No previous
unmarked non-ASCII word can leave 83, and a high queue cannot
rotate ASCII. Add this single rule anywhere on C including as
a terminal, keeping its cost of one d and one word. For the
reverse R=88 pattern with one to three native cells, 27 Byte
words, 12 extra bytes, zero joins, three d, seven Kanji and
no ASCII, visits fall from 88,637,281 to 627,846.

Run `python3 reverse_pairs.py` to regenerate both suffix tables
from the catalogue. The Python distances agree with the C++ test
on all 5,253,120 entries, including impossible states. The second
table is a relaxation for a possible final unmarked label.
