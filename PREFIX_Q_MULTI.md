# Excluding unpacked intervals with a second completed lead at 26-Q

Use the [paired declared model](paired.py) and the [pinned reader
assumptions](QUEUE_MEET.md). Clip one disagreement interval between
successive joint alignments. Suppose that C++ has completed at least
two more scalars than JavaScript at some JavaScript word end. Require
that neither Numeric nor Alphanumeric occurs **inside** the interval.
All five modes remain available outside.

Let Y be its standalone cost at versions 10–26 including the first
declaration. Count non-Byte data segments by r. Charge a new segment
at each mode or assignment change, as in the optimizer. Then

    Z = 2Y − 51r ≥ 1,281.

This rules out the unpacked multiple-lead case of the
[26-Q calculation](PREFIX_Q.md). There is no limit on the lead.

## Charging a continuation

Use the [same audited catalogue](MULTI_LEAD.md) and skip the 1,905
packed transitions. Keep all native identities. An aligned Byte
identity rotates the ordered queue of completed characters at
empty prefix. Charge each Byte word 16 per byte, capped at 32.
A rotation costs 16 when the copy table permits a one-byte or packed
spelling and 32 otherwise. Carry the previous retained assignment
across rotations. Charge 24 for the initial declaration and for each
change between retained assignments.

The first cell of a Kanji segment costs 2(14 + 13) − 51 = 3 and the
first of a Hanzi segment costs 2(18 + 13) − 51 = 11. Their continuations
cost 26. Thus add 23 or 15 respectively to the first-cell charge if
the preceding label has the same native mode and assignment. There is
no opening discount for Byte. Each maximal run of Byte words must pay
at least 40 in headers. Both ends of the interval are native, so
charge 20 on entering and 20 on leaving any such run, dropping all
other Byte headers. A singleton rotation is still considered when
entering Byte, since changing modes may be advantageous. When already
in Byte, an additional singleton rotation changes neither state nor
lead and can be skipped.

These charges are symmetric in the direction of traversal. At a cut
use the same rule on each side, paying only the Byte boundaries seen
on that side. The two charges add to at most Z + 24. Only the initial
declaration can be duplicated. Removing a link between consecutive
words can discard a continuation surcharge or a Byte boundary, both
nonnegative.

## Exhaustion

As in [the width search](PREFIX_PRESSURE.md), keep the exact queue,
unfinished prefix ID, adjacent assignment and mode, and flag for a
completed lead of at least two. For labels u and v at the same queue
and prefix, u may replace v if it preserves a set flag and saves at
least

    24 [assignments differ] + 43 [modes differ].

The [checker](prefix_q_multi.py) tests all next retained labels in
both directions. A rotation charges at most 20 more for different
modes. Both paths then have Byte mode. Only a declaration difference
of at most 24 remains.

Use [the forced endpoints](BLOCK_FLOOR.md). The opening ” costs
24 + 11 = 35. The two possible terminal triples cost 24 + 3 + 26 +
11 = 64 for 豈比亥 and 24 + 11 + 3 + 11 = 49 for 姣比亥. Neither
endpoint hides a lead of two. If Z ≤ 1,280, the two charges at any
interior cut sum to at most 1,304. Search forward through 563 and
backward through 740. Cut just after the first word crossing 563,
or just before the terminal triple if it is reached first. The
reverse side costs at most 740. Check both ordinary intersections and
one extra forward edge, as in [the earlier proof](PREFIX_PRESSURE.md).

The [replay](out/replay-prefix-q-multi.txt) visits 2,457,073 forward
keys and 3,956,558 reverse keys. All 13 common keys are unflagged,
and the extra edge gives no flagged contact. This proves the bound.

## Restriction on a remaining packed case

The full audit includes packed steps. Across all 1,203,932 steps,
a queued scalar below 64 can only be produced by consuming that
same scalar. Rotations cannot introduce a new character. Since the
first queue is ±, no character below 64 can appear. A packed step
with no incoming queued scalar would immediately restore joint
alignment, contradicting the forced ending. Therefore any packed
word in an interval must be a capital letter A–Z. The bound above
does not exclude such intervals.

Run `PYTHONPATH=.deps:. python3 -B prefix_q_multi.py` on a little-endian
system with a C++20 compiler.
