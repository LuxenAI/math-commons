# Sharp 7-Q to 4-Q prices at every count

Compare [the paired Model 2 grammars](README.md) with identical text,
concatenated bytes and level Q. Require the least strict version to
be 7 and the least expanded version 4. Let X and Y be the two minimum
bit prices before padding. Pick any minimum-price expanded plan, even
in a tie, and sum length minus one over its Byte-mode scalars to get t.
Minimization for that input includes competing plans of **all** counts.

The table gives the least possible Y for every possible t. Every row
shrinks 45×45 to 33×33, a 46.22% reduction excluding the quiet zone.

| t | Least Y | Strict X of example | Y minus [P(t)](PERIOD.md) |
|---:|---:|---:|---:|
| 0 | 308 | 624 | — |
| 1 | 278 | 616 | 96 |
| 2 | 278 | 616 | 80 |
| 3 | 286 | 624 | 80 |
| 4 | 294 | 632 | 80 |
| 5 | 302 | 616 | 72 |
| 6 | 305 | 616 | 67 |
| 7 | 305 | 616 | 59 |
| 8 | 321 | 632 | 59 |
| 9 | 326 | 616 | 56 |
| 10 | 329 | 613 | 51 |
| 11 | [345](out/period-q12/11-expanded.png) | 632 | 51 |
| 12 | [350](out/period-q12/12-expanded.png) | 616 | 48 |
| 13 | 353 | 613 | 43 |
| 14 | 369 | 629 | 43 |
| 15 | 374 | 613 | 40 |
| 16 | 377 | 613 | 35 |

Counts nine and ten differ by three bits in Y and five in the excess.
The [326-bit example](out/period-q/9-expanded.png) uses UTF-8,
two shared Hanzi cells, GB2312 Byte and Windows-1251. Moving
the quotation mark A1 B1 out of the shared segment into GB2312
would add three bits and increase t by one. The resulting plan
is no longer a minimizer for that input. The actual
[329-bit example](out/period-q/10-expanded.png) instead uses UTF-8
on both sides of its single shared Hanzi cell.

These synthetic examples are conditional on the stated grammars.
Priority has not been verified. The proof below covers t through 10.
The remaining arguments cover [11 and 12](PERIOD_Q12.md),
[13 and 14](PERIOD_Q14.md) and [15 and above](PERIOD_Q15.md).
The last argument excludes t ≥ 17.

## How the excess limit changes the minimum

Require t positive and allow at most d bits above P(t). Each
fixed-count minimum in the table is feasible exactly when its
last column is at most d. If that test fails, all higher prices
at the same count also fail. Taking the least remaining price
gives these sharp lower bounds.

| d | <35 | 35–39 | 40–42 | 43–47 | 48–50 | 51–55 | 56–58 | 59–71 | 72–79 | ≥80 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Least Y | None | 377 | 374 | 353 | 350 | 329 | 326 | 305 | 302 | 278 |
| One attaining t | — | 16 | 15 | 13 | 12 | 10 | 9 | 7 | 5 | 2 |

Run `python3 period_q_all.py` after the four component proofs.
It checks the [combined table](out/replay-period-q-all.txt), including
all whole-segment factorizations at both prices for each example.
The independent projection agrees with all 17 expanded minima.

## Necessary scores

The capacities require 608 < X ≤ 704 and 272 < Y ≤ 384.
Every expanded minimizer contains an incompatible Hanzi cell.
Otherwise [the copying argument](V1.md) adds at most 12 bits
per alternating Shift JIS and ordinary Hanzi group. Sixteen
groups cost at least 8·(20+29) = 392 bits, so X ≤ 384+12·15 = 564.
The [overall 278-bit floor](SHORT_VERSIONS.md) proves the first
two positive-count rows. All the other exclusions stop by Y=328,
where [the implicit search](ONSET.md) requires a declared plan.
Its incompatible dot is A1 A4 in shared Hanzi on assignment 30,
called S below. A forward start in S leaves AE or B1,
neither of which permits a further S step or a rotation. A reverse
start in S is impossible. Thus the S segment containing the dot
has an earlier opening in scan order.

Retain the [positive interval](BOUND224.md) around such a dot in
either orientation, ignoring ASCII at first. As in
[the H proof](PERIOD_H.md), charge a strict Byte cover G at eight
bits per expanded payload byte and 24 per greedy run on strict word
masks. Outside the retained portion permit a new run per non-ASCII
scalar. Every declaration supports ASCII. Total payload lengths
agree, including at a crossing, so G ≥ X and G ≥ 616.

Let p and u be the retained price and cover charge, k the retained
count. Subtract 8k from **both** p and u, making each non-ASCII
Byte word cost eight bits. Write r = p−8k. With J retained opening
bits, h native cells and j greedy joins,

    f = 4r − (u−8k) = 4J + 12h + 24j.

Both r and f are nondecreasing. Omitted material also contributes
nonnegatively, since even a Numeric scalar costs at least three bits.
Thus r ≤ Y−8t and f ≤ 4Y−616−24t. In each group take the maximum
of Y−8t one bit below the claimed prices, and bound the score by
four times that maximum, minus 616, plus eight times the largest t.

| t | Ceiling on r | Ceiling on f |
|---|---:|---:|
| 0 | 307 | 612 |
| 3–5 | 261 | 468 |
| 6–8 | 256 | 472 |
| 9–10 | 253 | 476 |

Use [the compiled traversal](BOUND352.md), retaining k in the
state as in the H proof. At fixed r and state the smallest score
dominates. The continuation sees the same queue, mode and assignment,
greedy mask, marked status, first mode, crossing status, k and rewrite
flag. The recorded gain u−p equals 3r−f. The reverse distance tables
are rebuilt with the new word cost, including supplementary UTF-8
rotations. The minima after the dot remain 80 and 96 bits.

## Completion of the proof

At zero use the H search without repricing. Seven forward summaries
start in Hanzi and leave that label immediately. They have p from
255 to 303 by eights and f=596. The remaining 16 score units
exclude even a 12-bit header. [One preceding Hanzi cell](UNIT_FLOOR.md)
is necessary, since the isolated first one would otherwise save
a bit in Byte. It spends 12 more score units and adds 40 to the
cover. No further native cell is possible. The remaining Byte words
give at most 32 floor((307−p−13)/8) additional bits. The largest
total is 592. The two other summaries have (p,u) = (293,560),
(301,592). At most one word fits in 14 bits and none in six.

For positive t the remaining summaries all have aligned Byte
endpoints in forward order. Complete them with
[the omitted-block recurrence](PERIOD_H.md), keeping the largest
cover at each cost, count and flag for anything besides non-ASCII
Byte words. Both endpoints are Byte, so a new native segment must
pay its own header.

For every completion still above 608 the omitted material consists
entirely of non-ASCII Byte words with fewer than eight spare bits.
No new opening or ASCII can intervene. Apply two checks.

* Inside the interval record any complete interior Byte run on 29
  of length at least two consisting entirely of ordinary Hanzi
  pairs. The traversal tracks one, two or more eligible words, or a
  completed run. Do not count a run touching an endpoint. Converting
  it to ordinary Hanzi on 29 adds four header bits but saves at least
  six in the body. This contradicts minimality. The catalogue checks
  the eligible lead-byte ranges A1–A4 and B0–FA.
* The remaining exterior words copy directly, charging 24 bits per
  occupied side plus payload. The first assignment must be 26, 28
  or 29 by the positive starts. It has no non-ASCII singletons.
  The last is a singleton assignment. With e extra exterior bytes
  and n words, the prefix is occupied exactly when e > 0. It
  requires at least ceil(e/3) words, so the suffix is possible only
  when n exceeds that number. This last test rules out charging two
  declarations for two exterior words with four or more extra bytes.

The resulting strict costs are at most 608, excluding every smaller Y.

## Speedups for the positive-count searches

The following tests use only necessary conditions and do not affect
the zero-count search.

**Declarations.** In score units a new declared label costs at
least 96. Before the dot reserve 12 for its body, 112 for its opening
unless already on S, and 96 for at least one later declaration.
An unmarked reverse Latin-1 end cannot close immediately from S.
Thus when adding 96 more would exceed the score budget, only the
current page, S, one final assignment and an optional reverse Latin-1
end are possible. Same-page mode changes are allowed. There cannot
be two extra declared labels surrounding the mark, since even the
initial 96 plus 112+12+96 and two more 96s exceeds every score cap.

**One final assignment.** Use [the direct exit proof](ONE_ASSIGNMENT.md).
Forward multibyte endings are excluded through 390 original bits,
above all prices here. On a final singleton page take its lower
charge W including ASCII and add the cost of any S cells and rotations
between the dot and the page. As in [the 283-bit proof](SHORTEST_EXIT.md)
the inverse pass through W=112 has 6,419 entries. Undo the additional
words and the dot. Of those with total remaining charge at most 112
there are 19,140 pre-dot queues, minimum charge 80. Invert any number
of earlier S words, then any words on one previous page. A predecessor
is found by removing y from the end of x+q. Allow free ASCII
rotations and charge eight bits per Byte word, waiving mode headers.
At the same queue and phase keep the least cost. This gives a lookup
when at most 112 bits remain after the mandatory openings and dot.
It also proves the lower charge 80 for larger allowances.

In reverse, a single final declared singleton page costs at least
136 body bits, or 112 plus a 12-bit header when an unmarked last
word is allowed, by the same direct exit proof. A multibyte page
cannot close alone. With the final unmarked header and word it
would have to reach the residual 83 within 103 normalized bits to
beat 124. The checker inverts all such paths at eight bits per
non-ASCII word and finds none containing A4 A1. Hence reserve 124
beyond the last declaration and its Byte header.

**UTF-8 before S.** On 26, inserting another declared group before S
requires at least 32+41+24+80 = 177 normalized bits forward or
32+41+24+124 = 221 reverse. If affordable, allow this option freely
unless the forward lookup applies and no further UTF-8 word can fit
before that group. Otherwise parse the known queue by UTF-8 then S
through a dot. Minimize the required remaining count. Stop on a dot,
on exhaustion of the known bytes, or at a partially matched last
word. Discard the appended bytes and permit arbitrary UTF-8 identities
of lengths two to four. This can only reduce the required count.

**Last pages.** For each fixed singleton page, [two marked
bytes](PAIR_L.md) give a necessary test at every adjacent pair,
including the wrap. Include all terminal seeds and crossings, free
ASCII identities and the optional reverse seed 83. For a short
completion on one assignment also invert through ten words, charging
one per non-ASCII step including native cells. No unlisted UTF-8
identity can enter the inverse calculation. The only seed on 26 is
the optional reversed 83, and no reversed UTF-8 word ends with it.
Ten words suffice through 87 normalized bits. At 64 or less the
existing reverse table also checks the price. With more room use
limited forward lookahead on the active assignment, always accepting
on expiry. When a single further declaration could fit, try completing
on the current page or reserve 24 bits and 96 score units. In the
latter test try the final declaration immediately via the ten-word
table or consume another current-page word first, respecting the count
and score. Accept unresolved rotations and remaining UTF-8 options.
The actual traversal still checks every accepted continuation.

## Replay

The last group visits 6,528,273 forward states and 1,700,145
reverse states. The 79 forward summaries leave four exterior
copies to check. There are no reverse summaries. The greatest
surviving upper price at both t=9 and t=10 is exactly 608,
which still fits version 6-Q.

After [setup](README.md) and the linked prerequisites run
`python3 period_q.py`. It regenerates the tables, compiles
`sweep.cpp` with the indicated count limits, checks all lower
bounds and decodes 22 symbols using both readers. Each example also
has an independent [packing bound](cuts.py) for X and
[projection](PROJECTION.md) for Y. See the
[replay](out/replay-period-q.txt).
