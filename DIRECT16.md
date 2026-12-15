# The complete symbol price of a direct exit with three d

**361 unpadded bits is sharp with arbitrary opening labels.** With a
limit of two joins in the exit the sharp price is 398 bits. These
bounds apply to the following family in the [two grammars](README.md).
Every comparison fixes Unicode text, the complete byte payload and the
correction level within one input. Prices below use the narrow count
widths. Wider count fields cannot give a cheaper result.

Consider any complete expanded plan admitting a base spelling. In
a forward positive interval choose a middle dot in shared Hanzi S.
Stay in S, then on one declared single-byte assignment C up to the
first alignment or crossing. From this dot through that endpoint,
assume no ASCII and at most three d, as defined in
[NOJOIN38.md](NOJOIN38.md). Count greedy joins on the base masks
of the same suffix, including the dot. There is no length, page,
join, d or ASCII constraint before the dot. Later groups outside the
interval are also unrestricted.

| Join allowance | Minimum bits | S cells from dot | C words | Strict bits | Version at Q |
|---|---:|---:|---:|---:|---|
| 2 | 398 | 1 | 16 | 706 | 8 → 5 |
| 3 to 5 | 390 | 1 | 15 | 650 | 7 → 5 |
| 6 | 369 | 3 | 23 | 832 | 8 → 4 |
| 7 or more | 361 | 3 | 22 | 776 | 8 → 4 |

The first two columns are lower bounds on **complete expanded
encodings with the stipulated structure**. The remaining columns
measure attaining inputs. The 361-bit example reduces the Q grid
from 49×49 to 33×33 modules, saving 54.6% of its area before quiet
zones. Its 22-word C segment is longer than the 16-word case. A
four-scalar opening instead of seven more than offsets the difference.

## Measured openings

For the 398- and 390-bit examples, declare successive data groups

| Page | Mode | Bytes | Bits |
|---:|---|---|---:|
| 29 | Byte | A1 AE | 40 |
| 15 | Byte | EA E6 BF | 48 |
| 26 | Byte | C5 8B | 40 |
| 29 | Byte | A7 B7 | 40 |
| 20 | Kanji | 8B A7 | 37 |

The 205-bit opening leaves the queue B7 8B A7. The dot consumes
B7, leaving 8B A7 A1 A4 for C. Adding one declared S cell, one
declared Byte header on 22 and 16 or 15 singletons gives 398 or 390.

The 369- and 361-bit examples use just ordinary Hanzi on 29 with
A1 B1 A1 C0, then Byte on 4 with B7 A1. This costs 94 bits and
leaves B7 A1. S emits A1 A4 A1 AE A1 B1 for 67 bits, leaving
A4 A1 AE A1 B1. A declared Byte run on 22 costs another 208 or
200 bits. The two [374-bit controls](BSC_PRICE.md) each require
**six d** on C alone. The verifier checks this on every strict
factorization of those inputs.

## Pricing every length

Use the positive queue convention q+y = x+r with base word x and
expanded word y. At least one departure is needed before the dot.
The first departure after alignment or a sign change must use a
declared page. An initial unmarked Latin-1 word cannot grow the
expanded lead, and the marked S needs a declaration. The departure
itself costs at least 37 bits including a declaration and header.
If it starts in S, it leaves AE or B1 and cannot continue within S.
Therefore reaching the marked S costs at least one more opening
of 28 bits. See [SHORT_LABELS.md](SHORT_LABELS.md). Already

    37 + 28 + 13 + 24 + 8×38 = 406

exceeds every claimed minimum. It suffices to consider at most 37
C words. By [ROUND_PRICE.md](ROUND_PRICE.md) and
[LAST_GROUP.md](LAST_GROUP.md), C is page 22, exact alignment is
required and C spends all three d.

Use the [reverse traversal](NOJOIN38.md) from each terminal.
A state fixes queue, mask intersection and d. Process increasing
numbers of C words. Keep an arrival only if its joins improve the
best count so far for those three entries. Retaining smaller joins
cannot worsen any continuation on the same mask. Saturate this
count at seven, which includes unrestricted joins. At every possible
C entrance, undo zero-d S pairs through the last dot, carrying the
mask and join count through that dot too. An earlier choice of dot
only adds words to this suffix and cannot reduce joins.

Let r be the queue just after that dot. The base dot word is B7 and
the expanded word is A1 A4, so the prior queue q is B7 followed by r
without its final two letters. For each such q and join cap k, keep

    B(q,k) = min(8m + 13s)

over paths with m C words and s S cells **after** the dot. This
checks 164,676 suffix keys and gives 314 prior queues. Let P(k)
denote the target bits from the table, using 398 also as a lower
bound at caps zero and one. Give each q the nonnegative penalty

    D(q) = min over k of B(q,k) + 270 − P(k).

Price all earlier data and headers through the opening of S as F.
The remaining cost is at least 13 for the dot, 24 for the C opening
and B(q,k). Thus **F + D(q) ≥ 233** suffices since 233 + 37 = 270.

## Arbitrary earlier labels

The compiled check starts at the last departure into positive
lead. Try each x contained in y that leaves a positive suffix,
including an initial amount of y skipped at a strict crossing.
Charge the first declaration and header once, even if paid earlier
in the full plan. Drop preceding data. Later on, per non-ASCII
word, charge 13 bits for a native cell or eight per Byte octet.
Charge the new data header for a change of mode or assignment and
12 more for each change of assignment. Dropping ASCII headers
and allowing free low-byte rotations is safe because direct
transitions cost at most a sequence of intermediate transitions.

The forward and reverse indexes match ordinary prefixes and suffixes,
including overlaps across a word boundary. Additional UTF-8 identities
may rotate any correctly shaped lead and continuation sequence. Such
a sequence has no proper nonempty border, so identities cannot match
a shorter queue or start a departure. All edge costs are nonnegative.

Keep the least cost by queue and adjacent label. Forward, include
the label's own opening. Backward, start from (q, S) at price D(q)
and leave the first opening unpaid. Join the two sides by charging
that missing transition. In reverse discard a state of price c
with queue z if

    c + 24 + 12×length(z) > 233.

A prefix pays at least one declaration and data header. Every unit
of queue growth costs at least 12 data bits, checked per rule, and
a crossing can only reduce the resulting length.

Search forward through 128 bits and backward through 105. Check each
forward state directly against a target and try one more forward
step followed by a reverse state. Every solution at price at most
233 either reaches its target within 128 or has a first step taking
its forward price above 128. In the latter case at most 105 remains
after that step. The two searches visit 235,882 and 195,809 states.
The minimum combined price is 233.

## Replay

After [setup](README.md) and the [direct-exit checks](NOJOIN38.md),
run `python3 direct16.py`. This rebuilds the C++20 verifier and
price targets, checks the suffix words against the strict
factorizations and renders both optimized symbols at each tested level.
[Disjoint cuts](cuts.py) match all six width prices per input.
The [reader projection](PROJECTION.md) separately matches each
expanded narrow price. See `out/replay-direct16.txt` and `out/direct16/`. Sharpness here
is specific to the stated family. Historical priority remains open.
