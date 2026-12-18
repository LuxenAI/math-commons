# How many declarations and segments are forced by a scalar offset?

Use any divergent [paired declared plan](paired.py) under the
[queue cost assumptions](QUEUE_MEET.md). Count E declarations and N
data segments, including all five modes. Even with free payload bodies,

    N ≥ 28,    E + N ≥ 51,    2 E + N ≥ 74.

The sharp minimum overhead of data headers and declarations is
**680, 754 or 804 bits** at narrow, middle or wide count widths.
The [33-character input](boundary_example.py) attains all six
bounds with 23 declarations, 17 Hanzi segments, eight Kanji
segments and three Byte segments. At narrow widths the overhead
is 23 × 12 + 17 × 16 + 11 × 12 = 680. Its 30 native cells and
three single bytes bring the total to 1,094. Historical priority
is unverified.

Run `PYTHONPATH=.deps:. python3 -B opening_floor.py` after the
[queue checks](QUEUE_MEET.md). See the [script](opening_floor.py)
and [recorded output](out/replay-opening-full.txt).

## One completed scalar ahead

If C++ never leads by more than one completed scalar inside the
excursion, use the [full one-lead graph](EARLIEST.md), retaining
all reachable states including the last assignment and mode.
Start at (E,N) = (1,1). Add (1,1) on an assignment change, (0,1)
on any other mode change and (0,0) otherwise. A pair no greater
in either coordinate than a second pair on the same state can
replace it for every continuation. No cycle need occur on a minimal
path, since costs never decrease. This also justifies termination
of the queue processing zero-cost steps. There are 11,531 states
and a single nondominated pair (23,28) at the end. Thus in this
case the minima of the two counts are attained simultaneously.
To charge different header widths, run Dijkstra on the same graph
with initial cost 12 plus a Hanzi header. On an edge pay 12 for
a changed assignment and the actual header for a new segment.
The terminal minima are 680, 754 and 804.

## Two or more completed scalars ahead

Use the same clipped excursion and state (assignment, mode, pending
prefix p, queue q) as the bit search. For each count bound
charge zero, one or two per declaration and one per segment.
For the header bounds charge actual opening widths. All six
calculations make the data body free. Assignment changes open
a new segment. Numeric and Alphanumeric can use a common packed label.
The initial ” on assignment 15 pays one declaration and a Hanzi
header. The terminal triple on 26 pays one declaration, a Kanji
header and one or two Hanzi headers starting at 豈 or 姣 respectively.

Use the two [verified directions](queue_audit.py) of the transition
enumerator. Preserve the actual order of q in both directions. At empty p a copy rotates q
one position left going forwards, one position right going backwards.
The [audited list](MULTI_LEAD.md)
includes all native identities and checks them against the C++
converter. Byte and packed identities on a singleton can be omitted.
Deleting them cannot increase
the number of runs of either assignments or data labels.

For an aligned packed or Byte copy, retain the current assignment
and use the common label 4. When entering the copy mode use the
lesser of the packed and Byte headers. Use the Alphanumeric header
for a retained packed word, since Numeric costs one more bit. This is a relaxation in either direction.
To see why, consider each contiguous stretch of those copies.

* The assignment need only change between consecutive retained words
  with different assignments. This is charged at most once.
* A retained packed word must be on 25. On 20 a shifted packed word
  could not close a pair while preserving the inactive count. Every
  packed word on 25 changes the reading, since no zero byte is present.
  Thus a boundary between this retained packed word and the copies
  has a paid change of assignment or data mode.
* A retained native word and an adjacent copy have different modes.
  A retained Byte word and an adjacent copy can be treated as a
  single run of label 4. Suppress the opening at such a junction
  even when the assignments differ.

Consequently the projected segment count never exceeds the original.
The search charges all remaining openings in the traversal direction.
The [ordered search](multi_lead.cpp) closes zero-cost steps to
exhaustion. It uses [label dominance](MULTI_LEAD.md) checked
on all 1,259,712 triples at each of the six prices. At each state
retain whether the path has visited a completed lead of at least
two. There is no cap on lead or word count. The temporary buffer
length is asserted at every expanded node.

## The cut and the resulting price bounds

Let F and R be the two budgets and M the greatest isolated
single-word charge with both openings. If total cost were at most
F + R + 1 − M, cut before the first internal word that takes the
prefix over F. The standalone suffix costs at most
M + total − (F + 1) ≤ R. If no internal word crosses, cut before
the terminal triple. Use the actual plan for this argument, then
apply the relaxations independently to each side.

| Charge | F | R | M | Lower bound |
|---|---:|---:|---:|---:|
| N | 13 | 14 | 1 | 28 |
| E + N | 25 | 26 | 2 | 51 |
| 2E + N | 36 | 39 | 3 | 74 |
| Narrow headers and declarations | 325 | 381 | 28 | 680 |
| Middle headers and declarations | 360 | 424 | 32 | 754 |
| Wide headers and declarations | 380 | 454 | 32 | 804 |

All six intersections of (p,q) contain zero keys with a multiple
lead on either side. For example, at charge 2E + N the searches
find 17,676,789 forward and 38,461,069 reverse keys. Only one
key is shared, and neither side has the flag set. This proves
the lower bounds. Each declaration also opens at least one
segment, and the terminal block requires an extra segment.
At least three segments are Hanzi by the [block theorem](BLOCK_FLOOR.md).

With the additional [copyability hypothesis](ACTIVE_FLOOR.md) let
X be the expanded optimum and Y the paired price. Let k and h be
the Kanji and Hanzi margins from that proof. Every margin is at
least k. Since E ≥ 14 and N ≥ max(E + 1, 28, 51 − E, 74 − 2E), one obtains

    B Y ≥ 312 X + min over integers e ≥ 14 of
        12 B e + k max(e + 1, 28, 51 − e, 74 − 2e) + 3(h − k).

Above 74 the expression increases, so the verifier needs only a
finite loop. With wide X and middle Y this yields
**1016 Y ≥ 312 X + 429088**. On the [34-copy example](PULSE_EXIT.md)
with X = 21,696 it gives 7,085 bits before using the observed plan's
individual counts.
