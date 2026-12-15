# The complete symbol price of a direct exit with three d

**361 unpadded bits is sharp with arbitrary opening labels.** With a
limit of two joins in the exit the sharp price is 398 bits. Going
from one to two allowed joins saves 131 bits at the minimum. The unrestricted row recovers
[an earlier result](THIRD_PRICE.md) for a wider family. These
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
| 0 | 537 | 1 | 38 | 1,898 | 13 → 6 |
| 1 | 529 | 1 | 37 | 1,826 | 13 → 6 |
| 2 | 398 | 1 | 16 | 706 | 8 → 5 |
| 3 to 5 | 390 | 1 | 15 | 650 | 7 → 5 |
| 6 | 369 | 3 | 23 | 832 | 8 → 4 |
| 7 or more | 361 | 3 | 22 | 776 | 8 → 4 |

The first two columns are lower bounds on **complete expanded
encodings with the stipulated structure**. The remaining columns
measure attaining inputs. Strict prices use the actual width at
level Q. The first two strict inputs require middle widths and
have narrow prices 1,541 and 1,485, respectively. The 361-bit
example reduces the Q grid from 49×49 to 33×33 modules, saving
54.6% of its area before quiet zones. Its 22-word C segment is longer than the 16-word case. A
four-scalar opening instead of seven more than offsets the difference.

## Measured openings

The first two examples use Byte on 29 with A1 B1 A1 C0 A1 AE A7 A1
and Byte on 6 with B7 DE A7 B7 B7 AE A7. These groups cost 168 bits
and leave B7 B7 AE A7. A single declared S cell emits A1 A4. The
remaining C words on 22 are exactly the 38- and 37-word tails in
[NOJOIN38.md](NOJOIN38.md). The shorter opening saves 128 bits against
the 665- and 657-bit inputs there. The earlier text and payload change
when changing the opening. Each input is verified separately.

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
of 28 bits. See [SHORT_LABELS.md](SHORT_LABELS.md). With m C
words this supplies the elementary bound

    37 + 28 + 13 + 24 + 8m = 102 + 8m.

This already exceeds 537 at m = 55 and 398 at m = 38. For caps
zero and one it suffices to search through 54 C words. For the
remaining caps it suffices to search through 37 C words.
By [ROUND_PRICE.md](ROUND_PRICE.md) and
[LAST_GROUP.md](LAST_GROUP.md), C is page 22, exact alignment is
required and C spends all three d.

Use the [reverse traversal](NOJOIN38.md) from each terminal.
A state fixes queue, mask intersection and d. Process increasing
numbers of C words. Keep an arrival only if its joins improve the
best count so far for those three entries. Retaining smaller joins
cannot worsen any continuation on the same mask. In the longer
search discard states above one join. In the shorter search saturate
the count at seven, including unrestricted joins. At every possible
C entrance, undo zero-d S pairs through the last dot, carrying the
mask and join count through that dot too. An earlier choice of dot
only adds words to this suffix and cannot reduce joins.

Let r be the queue just after that dot. The base dot word is B7 and
the expanded word is A1 A4, so the prior queue q is B7 followed by r
without its final two letters. For each such q and join cap k, keep

    B(q,k) = min(8m + 13s)

over paths with m C words and s S cells **after** the dot. Let
P(k) be the target bits in the first table. For each search group,
choose the indicated bound L and assign the nonnegative penalty

    D(q) = min over that group's k of B(q,k) + L + 37 − P(k).

| Join caps | C limit | Suffix keys | Prior queues | L |
|---|---:|---:|---:|---:|
| 0 and 1 | 54 | 207,844 | 62 | 196 |
| 2 through 7 | 37 | 164,676 | 314 | 233 |

Price all earlier data and headers through the opening of S as F.
The remaining cost is at least 13 for the dot, 24 for the C opening
and B(q,k). Thus **F + D(q) ≥ L** suffices, since
F + B(q,k) + 37 ≥ F + D(q) + P(k) − L.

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

    c + 24 + 12×length(z) > L.

A prefix pays at least one declaration and data header. Every unit
of queue growth costs at least 12 data bits, checked per rule, and
a crossing can only reduce the resulting length.

Search forward through a split price T and backward through L − T.
Check each forward state directly against a target and try one more
forward step followed by a reverse state. Every solution at price at
most L either reaches its target within T or has a first step taking
its forward price above T. In the latter case at most L − T remains
after that step. The minimum combined price equals L in both searches.

| L | Forward cap T | Backward cap | Forward states | Backward states |
|---:|---:|---:|---:|---:|
| 196 | 112 | 84 | 36,642 | 219,137 |
| 233 | 128 | 105 | 235,882 | 195,809 |

## Replay

After [setup](README.md) and the [direct-exit checks](NOJOIN38.md),
run `python3 direct16.py`. This rebuilds the C++20 verifier and
price targets, checks the suffix words against the strict
factorizations and renders both optimized symbols at each tested level.
[Disjoint cuts](cuts.py) match every strict width price. For the
last four rows they also match every expanded price. On the first
two rows the expanded cut bounds fall short by 5, 11 and 9 bits
respectively at the three widths. The [reader projection](PROJECTION.md)
matches all three expanded prices on these rows and independently
matches the narrow prices on the other four. See
`out/replay-direct16.txt` and `out/direct16/`. Sharpness here is
specific to the stated family. Historical priority remains open.
