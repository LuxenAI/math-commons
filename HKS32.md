# A Kanji segment before the shared Hanzi dot

Consider a [positive interval](NARROW_L.md) scanned forward under
the [paired-reader contract](README.md). In order, take ordinary
Hanzi H, native Kanji K, shared Hanzi S containing the exceptional
middle dot, then a fixed single-byte assignment C. Require at least
one cell in each native group. Allow any number of repeated dots.
Exclude ASCII scalars but retain all low bytes in multibyte spellings.

**One of three prices is necessary** in this order.

* At least 24 native cells in H, K and S combined.
* At least 33 non-ASCII Byte words.
* At least eight units of d, the base length beyond one per scalar
  after discounting one for each eligible native word.

This is a joint lower bound. It does not establish sharpness in any
coordinate or historical priority.

## When the search can use the bound

The guard QR_HKS32 requires exactly 104 retained opening bits, no
ASCII and no excess Byte bytes. In an unmarked state on K after 52
opening bits, the labels so far must be H K or S K. The
[starter check](HS_PRICE.md) admits only H or S at zero Byte excess.
A positive start grows by one byte from exact alignment. A first S
leaves AE or B1, cannot continue in S and is interchangeable with
an H starter in the queue calculation.

The required marked S costs 28, leaving exactly 24 for a single exit.
A final K cannot close. The [Shift JIS exit bound](SHIFT_EXIT.md)
excludes Byte on 20 through seven d. Only C can remain, and a
[strict crossing on C](LAST_GROUP.md) is impossible. Only upper limits
on retained counts are used. There is no assumption about omitted
exterior labels, joins, base Kanji counts or the optimum for the
complete symbol.

Write q + y = x + r, where x and y are the base and expanded bytes
of one scalar and the two queues are positive before alignment.
The [two-mark and synchronized pass bounds](ROUND_PRICE.md) require
at least three d on C with 32 words. Through five d its assignment
must be 7 or 22. The replay checks both facts.

## Through the first dot with at most two d

Start from A6, AE or B1, all at zero d. Traverse H K S up to and
including the first marked cell. For each phase and queue retain the
least d seen so far in breadth-first order. An earlier visit with no
higher cost allows every continuation. A base word x fits in q or
borrows precisely the first byte of y since a native y has length two
and r stays positive.

With n cells and e excess units left, at most 2n + floor(e/2) base
bytes remain, since every length-three word costs two d. If the queue
already fills that allowance, it must contain B7 or 50 to supply a
dot spelling. The three phases visit 62,187, 1,655,318 and 414,859
distinct queues. Marking uses exactly two d and leaves 885 queues.
None admits another S step within the remaining allowance after
reserving three d for C.

Group these queues by length. Make a finite automaton for each set
by merging prefixes with identical possible continuations. Use each
automaton as the allowed entrance language in the synchronized pass
test. Each C word costs eight data bits. Extra ASCII transitions in
the test only enlarge the search. No set admits alignment at 256 bits
and at most five d on either page.

## Through the first dot with at least three d

C can spend only three or four d. Recover every affordable entrance
using [the reverse pass reconstruction](THIRD_PRICE.md). A low byte
is allowed anywhere before the intact dot. After it only complete S
pairs can occur. A split dot starts with A4, followed by complete
pairs with the usual restriction on the final byte. Page 7 admits
no entrance. Page 22 admits 64 at three d and 26,906 at four d.

A pending queue is a suffix of the expanded native pairs. From the
right, check whole pairs in reverse order S, K, H. Keeping the latest
compatible phase leaves the largest set of possible earlier phases.
Permit an arbitrary first byte if the length is odd. This leaves
4,241 entrances.

Reverse S through the first dot and then reverse one or more K cells.
While the first dot still lies ahead in this reverse scan, the intact
pair or a leading A4 must remain. A dot cannot borrow its own first
byte. For each reverse step ending at r, remove the suffix y of x + r.
For a one-byte r include every x ending in the first byte of y with
a nonempty preceding part. The replay independently checks all 305
such overlaps. Apply the whole-pair test to each predecessor. After
undoing n cells the earlier queue has length at most 23−n since each
forward cell adds at most one byte. Keep the earliest reverse depth
for each phase, queue and cost.

When only H remains, every byte must be in A1 through FE. An H-only
predecessor has the same restriction. After 55,269 reverse S and K
states and 202,220 H states, none reaches a starter.

Run `python3 hks32.py` after the [setup](README.md). It compiles
the forward checker and a guard probe, and checks five attainable
suffix prices including a low byte and a split dot. See the
[replay](out/replay-hks32.txt).
