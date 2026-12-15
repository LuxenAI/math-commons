# The shortest saving with two or more completed scalars ahead

At each JavaScript word end, count how many more Unicode scalars
the C++ reader has completed. Require this lead to reach at least
two. Compare [declared paired plans](paired.py) with the [expanded
optimizer](optimize.py), preserving the text, raw bytes and error
correction within each comparison. Use the [pinned readers and
grammar](QUEUE_MEET.md), allowing all five modes.

**A strict bit saving needs at least 60 scalars and 108 bytes.**
The minima occur on different inputs. Both are sharp for actual
Model 2 version reductions. Requiring the peak lead to be *exactly*
two raises the scalar minimum to 62.

| Peak allowed, with at least two required | Least scalars by width | Least bytes by width |
|---|---:|---:|
| Unrestricted | 60, 60, 60 | 109, 108, 108 |
| Two | 62, 62, 62 | 109, 108, 108 |

These are separate price comparisons at narrow, middle and wide
count widths. A fixed-width calculation can exceed the capacity
of every symbol in that band.

| Peak | Scalars | Bytes | Savings by width | Expanded → paired | Bits at those versions |
|---:|---:|---:|---|---|---:|
| 3 | 60 | 121 | 22, 24, 10 | [15-Q](out/short-lead/3-Q-previous.png) → [14-Q](out/short-lead/3-Q-paired.png) | 2100 → 2076 |
| 2 | 62 | 109 | 3, 20, 14 | [13-M](out/short-lead/2-M-previous.png) → [12-M](out/short-lead/2-M-paired.png) | 2326 → 2306 |
| 2 | 62 | 108 | 0, 8, 2 | [13-M](out/short-lead/108-M-previous.png) → [12-M](out/short-lead/108-M-paired.png) | 2327 → 2319 |

The last input fits 12-M with one bit left. Its winning plans at
middle and wide widths reach two. At narrow widths the optimizer
returns a tied aligned plan. To save a version the expanded price
at the destination width must exceed the paired price, since only
the latter fits. The bit lower bounds therefore apply to version
reductions. The examples use synthetic text. Historical priority
is unverified.

## Excluding a peak of four or more

Choose the divergent interval containing a peak, between successive
joint alignments. Use the [audited transition list](MULTI_LEAD.md)
and its two directions. Keep the unfinished C++ prefix p, including
its assignment, and the ordered queue q. Flag reaching length four.
A word costs one scalar. For raw bytes use a lower bound of one
byte for packed words and one-byte spellings, two for native cells
and longer Byte words. Charge a copying rotation one byte if any
single-byte spelling is possible, two otherwise. Deleting a singleton
rotation preserves the peak and can only decrease these lengths.

Use the integer weights for [scalars](depth_potential.txt) or
[bytes](raw_potential.txt), with omitted entries zero. Indices below
65536 address Unicode scalars and 65536+p addresses a prefix ID
from the regenerated table. Let Φ be the sum of the prefix weight
and the weights of the queued scalars, counted with multiplicity.
For a length charge n and scale k, use the adjusted charge

    k n + Φ(after) − Φ(before).

Python and C++ independently verify positivity of these charges
on all 1,203,932 transitions. A rotation has zero change in Φ.
Charge the opening ” its scaled length plus the weight of ±,
and the terminal triple its scaled length minus the weight of
its incoming singleton, 豈 or 姣. The potential cancels on the
complete interval. Its adjusted cost is at most k times the true
length. A linear optimization favoring frequent forward states
over frequent reverse states supplied the weights. Verification
only uses the integer tables.

| Metric | Limit T | k | Forward F | Reverse R | Forward keys | Reverse keys | Common keys |
|---|---:|---:|---:|---:|---:|---:|---:|
| Scalars | 59 | 24 | 586 | 829 | 8,179,207 | 8,381,559 | 83 |
| Bytes | 108 | 16 | 688 | 1039 | 4,926,980 | 5,176,997 | 70 |

In both rows F + R + 1 = k T. Search through F and R, also
checking the first forward edge exceeding F. If the prefix ending
just before the terminal triple is within F, the two searches
share that key. Otherwise the first excess costs at least F+1
in total and leaves at most R for the suffix. With either cut,
reaching four would give a flagged contact on at least one side.
All direct contacts are unflagged, and neither search finds a
flagged contact across an extra edge. No queue length bound is
imposed here.

## Recovering all shorter candidates

For the remaining checks measure lengths without potentials and
cap the lead as shown. Flag reaching two and export the minimum
distance to each key, both unrestricted and requiring the flag.
Keep the opening and terminal triple intact.

| Metric | Limit | Lead cap | Forward | Reverse | Flagged contacts | Recovered edges |
|---|---:|---:|---:|---:|---:|---:|
| Scalars | 61 | 2 | 30 | 31 | 1 | 92 |
| Scalars | 59 | 3 | 27 | 32 | 11 | 645 |
| Bytes | 108 | 3 | 49 | 60 | 5 | 1369 |

Cut at the last word end within the forward budget F before the
terminal triple. If already at the triple, the reverse budget R
suffices. Otherwise the next word costs at most M, one scalar or
two bytes in the relaxed measure. The prefix costs at least
F+1−M. The limit is F+R+1−M, so the suffix costs at most R.
The common key must have a flagged path on at least one side.

From every such key walk back towards the start and forwards
towards the end, using every incoming or outgoing edge as
appropriate. Subtract one from the relevant budget at each step,
even in the byte search. This undercharges some words, so the
search still includes all qualifying paths. Discard a neighbor only
if its computed minimum distance exceeds the remainder. At a
previously visited key the largest remaining budget suffices.
The union contains every required edge. Recombination across
different paths can only enlarge the search.

Restore actual native and Byte spellings, including rotations and
all singleton copies. Every surviving interior move consumes a
non-ASCII queued scalar. The checker tests this before using the
raw spelling indexed by character, assignment and mode. Thus
the table's special moves with no input scalar and all packed
cases drop out. Append the known terminal triple. All retained
words have a declared aligned copy, with no U+FEFF opening issue.

## Maximizing possible savings

Use the [normalized aligned cost row](EARLIEST.md) together with
the paired assignment, mode, queue, prefix and flag. Accumulate
C−Y, aligned copy cost minus paired cost. This upper-bounds the
saving since expanded may also have cheaper factorizations. Use
the actual number of bytes per word in the byte calculation.
For each state a path of no greater length with at least this
much difference dominates. Keep only terminal paths reaching two.
The minimum interval sizes in the three rows above are 61 scalars,
55 scalars and 106 bytes. The [one-lead calculation](SHORTEST.md)
also checks the minima of 33 scalars and 63 bytes. Thus no second
divergent interval fits any of these budgets.

Restoring outside aligned words can cost at most one extra
12-bit declaration on each nonempty side by the [join argument](EARLIEST.md).
At interval length n under total limit T add at most
12 × min(2, T−n). Count fields cannot overflow for these limits.
Here are the resulting upper bounds on full savings in bits.

| Metric | Lead cap | T | Narrow | Middle | Wide |
|---|---:|---:|---:|---:|---:|
| Scalars | 2 | 61 | −34 | −22 | −30 |
| Scalars | 3 | 59 | −14 | −18 | −34 |
| Bytes | 3 | 107 | −34 | −22 | −30 |
| Bytes | 3 | 108 | −6 | 8 | 2 |

The last row is attained at middle and wide widths. The two
larger-lead exclusions extend the rows with cap three to
arbitrary peaks. The [108-byte classification](SHORT_PRICES.md)
shows that every shortest raw winner has 62 scalars and peak
two. Only 13-M → 12-M can save a version at that length.

## Replay

Run `PYTHONPATH=.deps:. python3 -B short_lead.py` after
[setup](README.md). The [checker](short_lead.py) rebuilds the
transitions, compiles [multi_lead.cpp](multi_lead.cpp), checks
the exclusions and verifies the witnesses. The [JS search](js_floor.js)
excludes implicit-only plans and the first character excludes a
leading Latin-1 Byte before any declaration. Each input has a
unique expanded [factorization](cuts.py), on which an independent
enumeration of all last segments checks each expanded price. The
full [window search](TRANSFER_FLOOR.md) checks the new prices.
The replay checks actual peak lead, smaller capacities and both
readers on all six PNGs. See the [replay](out/replay-short-lead.txt)
and [traces](out/short-lead).
