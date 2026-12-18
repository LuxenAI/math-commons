# First strict savings with any reader lead

For [paired.declared](paired.py) the least price that can strictly
beat the expanded optimizer is **1,329, 1,457 or 1,513 bits**,
respectively at narrow, middle and wide count widths. The same
42-scalar, 80-byte input attains all three, saving 20, 20 and
8 bits. These are fixed-width price comparisons. For example,
at [27-H](out/earliest/42-wide-H-paired.png) the input saves
eight bits even though it also fits much smaller symbols.

The smallest possible destination versions of a strict version
improvement, with an attaining example for each, are

| Level | Scalars | Bytes | Expanded → paired versions | Bits | Spare |
|---|---:|---:|---:|---:|---:|
| L | 49 | 94 | 9 → 8 | 1740 → 1552 | 0 |
| M | 46 | 88 | 11 → 9 | 1735 → 1454 | 2 |
| Q | 45 | 86 | 13 → 12 | 1696 → 1576 | 72 |
| H | 45 | 86 | 15 → 14 | 1696 → 1576 | 0 |

Fix Unicode text, raw bytes and correction level in each pair.
Use the [pinned readers and declared model](QUEUE_MEET.md).
All five data modes are available, with changes of assignment
only at common raw word boundaries. At each JavaScript word end
count the C++ characters completed by that byte offset. There is
no bound on the lead or assumption of an aligned copy for every
word. This result covers the stated grammar. Priority and
compatibility with other scanners are unverified.

## Reduction to one completed character

A [two-sided search](MULTI_LEAD.md) shows that an excursion
with two or more completed C++ characters ahead at any point
already costs at least the corresponding threshold. It suffices to
exclude savings below that price for lead zero or one.

Of the 7,117 native JS Hanzi words, 12 lack an aligned declared
copy. The [reachability check](one_productive.py) starts with
all spellings, ignores price and finds 2,139 reachable states and
11,610 transitions, of which 492 states and 3,033 transitions
can reach the end. No productive transition needs one of the 12
words. The price search independently checks all retained edges.

## Computing a bound for one interval

Use the [nonnegative lead and endpoints](BLOCK_FLOOR.md) and
[Shift JIS conservation](QUEUE_FLOOR.md). Consider an interval
between two simultaneous text and byte alignments with a divergence
and no intervening alignment. It starts with ” on 15 and ends with
亥 on 26, both Hanzi. Charge it as a standalone stream. Let Y be
this cost, merging redundant openings. Let C be the cheapest aligned
copy that uses a declared spelling of each JavaScript scalar on the
same bytes. Since this gives one possible expanded plan, maximizing
C − Y gives an upper bound on the possible saving.

[The search](earliest_dp.py) stores assignment, mode, unfinished C++
bytes and the single pending character, if any. With a pending
character, that scalar supplies the next JavaScript word. Test its
native and Byte spellings with the C++ converter. Without a pending
character, an unfinished UTF-8 prefix must be completed by a native
cell returning that same first scalar. Try every such cell. The
Shift JIS shift always has a pending inactive character.

The first possible pending ASCII scalar in this search comes from
finishing a UTF-8 scalar on a native cell and reading its low byte
as ASCII. It cannot lead to a successful ending. ASCII has no native
spelling. Byte and packed copies preserve this singleton except for
packing on 25, which leaves a one-byte UTF-16BE prefix and an empty
queue. Native pairs would keep that prefix length and empty queue.
The only way out is a packed byte completing its own ASCII value,
which requires a zero high byte. No data word supplies zero. Thus
no accepted interval needs a packed move. Outside such intervals all
five modes are allowed.

Compute shortest distances from the start and to the end using the
actual headers and payloads. Keep all transitions capable of fitting
the ceiling. Along an arbitrary surviving walk, store a row of
minimum aligned costs by last assignment and mode. Extend the row
using every declared copy of the new word. Subtract its minimum and
accumulate the subtracted value separately. Drop a label behind by
at least its own header plus 12, since even opening that label afresh
from the cheapest entry is no dearer. For the same paired state and
normalized row, any no-dearer paired history with at least as large
an accumulated aligned price dominates for this maximization.
All transitions have positive paired cost. The resulting bounds are

| Width | Least Y | Threshold T | Max C−Y through T−37 | Through T−1 | Through T |
|---|---:|---:|---:|---:|---:|
| 1–9 | 1094 | 1329 | −56 | −18 | 20 |
| 10–26 | 1168 | 1457 | −64 | −22 | 20 |
| 27–40 | 1218 | 1513 | −80 | −36 | 8 |

## Restoring both joins

Aligned words outside the interval copy at their actual labels.
The checker verifies that native identities are available at those
labels and that no Hanzi identity on 15 or 26 can share the first
or last segment. Two divergent intervals would already exceed the
ceilings, since adjacent such intervals change assignment from 26
to 15. Each standalone interval price counts a first declaration,
which must occur somewhere before its first word, and the two
intervals cannot use the same such declaration.

On replacing the interval, at most one declaration at each join can
cost an extra 12 bits. No mode opening can be lost across either
join. When at least one side is empty, the T−1 column more than
covers the possible 12 bits. Otherwise the outside data cost at
least 18 bits per side, counting one opening and payload, even with
free declarations. The interval therefore costs at most T−37 for
a stream below T. That column more than covers both joins. Thus no
strict saving is possible below T. Count fields cannot overflow at
these prices. Every version below the corresponding paired version
in the first table has capacity below its own threshold.

## Replay

With `PYTHONPATH=.deps:.`, run `python3 -B multi_lead.py` and
`python3 -B one_productive.py` for the reductions. Then run
`python3 -B earliest_dp.py` for the three bounds and
`python3 -B earliest.py` for the
[fixed witnesses](earliest.py). The latter excludes no-ECI streams
by the [JavaScript search](js_floor.js). With any ECI, an undeclared
Latin-1 prefix could not return ” from A1. The [joint search](TRANSFER_FLOOR.md)
then checks each complete input without internal cuts, and
[aligned bounds](cuts.py) certify the previous prices. The replay
checks all smaller versions, the one-character limit at every word
on the minimum-version examples and both readers on all fourteen PNGs. Inputs and segment traces are
in `out/earliest`.
