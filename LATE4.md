# Late reverse states with four units of excess

Use the [positive interval](NARROW_L.md) in reverse scan order.
Allow an arbitrary queue of unmatched bytes, including low bytes,
and any remaining ASCII rotations. Suppose the active label is on
20, 26, 28, 29 or unmarked Latin-1 (U). Write d for the remaining
base excess after discounting eligible native pairs. Assume d ≤ 4.

## At most 12 header bits left

At zero remaining header cost the assignment cannot change.
At 12 bits it can continue on that assignment, possibly changing
data mode, or finish on U. Relax the mode restriction within each
assignment and allow unused header bits. The following queues in
**scan order** are the complete sets in this relaxation.

| Assignment | d needed | Present with zero bits left | Additional at 12 bits |
|---|---:|---|---|
| U | 1 | 83 | none |
| 20 | 1 | none | 83 |
| 20 | 2 | AF, BD | 48, 81, A8, F6 |
| 20 | 4 | AF BD EF, BD BD EF | A8 BD EF, AB 89 |
| 26 or 28 | 1 | none | 83 |
| 29 | 1 | none | 83 |
| 29 | 2 | 82 | none |

In particular **no queue longer than one byte can finish through
three d**, and the length at four d is at most three. The extra
entries at 12 bits come from the U terminal. U by itself can only
close from 83. For example, on page 20 the mixed queue 48 can
be followed by the reversed base word 48 A3 against A3 83. This
leaves 83 for U, which aligns 83 C3 against C3. Both words cost
one d. Omitting low bytes would miss this case.

As in [TWO_END.md](TWO_END.md), enumerate every base x and output y
for which x starts with q+y at a terminal, including strict
crossings. From the resulting queues and, when allowed, the
U terminal, undo every possible preceding word by removing y
from the back of x+r. Keep positive queues and offer any trailing
ASCII byte a free rotation to the front. Retain the least charge
per queue. Larger charges admit no extra moves, and each length
increase costs at least two d on these multibyte pages. Omitted
UTF-8 identities cannot initiate a terminal and cannot move from
83. The [replay](out/replay-late4.txt) includes a word sequence for
each table entry. These are local queue witnesses. The table does
not assert that every listed path can complete a full symbol with
a specified mode history.

## With 24 bits left

Now assume a declared page D among 20, 26, 28 and 29 is active.
If the remaining words stay on D and possibly U, the same
relaxed sets apply even with two mode changes. None contains
the adjacent bytes A4 A1. Otherwise, the next declaration costs
24 bits including its data header. A multibyte terminal cannot
begin with a queue containing A4 A1 by the table. For another
single-byte page the [two-mark bound](PAIR_L.md) needs at least
five d for this internal pair. The only finite prices are 6, 8,
5 and 9 on 7, 21, 22 and 23 respectively. The checker recomputes
these with strict crossings. ASCII rotations cannot disturb two
adjacent high marks or rotate a wrapped pair whose front is high.

The pair, if present, must therefore be touched while the
current label continues. Let m be the remaining excess Byte
allowance on a Byte label, or the remaining native cell allowance
on a native label. Let u count the remaining greedy joins, and
a the remaining ASCII steps. At most m double-or-longer outputs
can occur on D. Each matches at most two base bytes plus its d.

* Except for Byte on 20 the total consumption is at most
  **2m + d + a**.
* On Byte 20 let c count changed halfwidth words. Each consumes
  three base bytes at two d. The unchanged halfwidth words all
  share the base assignment 20. They form at most m + c + 1
  groups after dropping ASCII, so their count is at most
  m + c + 1 + u. Adding 2m + d − 2c for the double-byte words
  and 3c for the changes gives at most **3m + 2d + u + 1 + a**,
  since 2c ≤ d.

If the last occurrence of A4 A1 starts at a zero-based offset
at least this large, the pair survives and no completion is
possible. This uses the pair wherever it occurs, without assuming
which earlier word emitted it.

After the cited checks run `python3 late4.py`. It tests every
computed queue in the C++ traversal, including lower budgets,
page mismatches, and boundaries on both sides of the consumption
limits. Use `-DQR_LATE4` to enable both tests.
