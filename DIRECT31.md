# A sharp threshold at the fourth ASCII rotation

Consider the reverse interval of [the two fixed-payload grammars](README.md)
from the exceptional middle dot through the terminal. Its labels in
scan order are shared Hanzi S, a single declared one-byte assignment C,
then unmarked Latin-1 U. Permit initial further S cells after the dot.
Count a strict word of length l as l − 1 units of d, less one for a
native-eligible pair. Suppose d ≤ 3 and adjacent strict words have
disjoint Byte assignment masks after deleting ASCII. Allow high and
low bytes in the unmatched part of the strict spelling.

**The minimum number of non-ASCII C words is 31 with at most three
ASCII rotations and 16 with four or more available.** Both minima
are attained with free incoming residuals. These are local bounds.
An entire message imposes additional conditions on the residual,
and optimizing the same message still requires identical text,
payload, correction level and both pinned readers. No claim of
historical priority is made.

## Proof

Read in physical order, with the strict spelling ahead. The
[terminal test](PREFIX76.md) forces the first expanded word C3
against strict C3 83. No U word or ASCII can use the pending 83,
so U has exactly one word. Its strict mask contains only 26 and
it spends one d. At every subsequent step solve

    q x = y r

with a nonempty queue q, strict word x, expanded word y and
nonempty next queue r. At C remove the first byte of q and append
x. For a low byte allow a free rotation of that byte to the end,
counting one ASCII and leaving the mask unchanged. For a high byte
try every strict word of the corresponding C scalar. Reject if
its mask intersects the previous one or d exceeds three.

By [the pair test](PAIR_L.md), the contiguous A1 A4 must be in
q when C ends. To keep the search finite, use [the two-mark
distance](NOJOIN38.md) in reverse. Seed just A4 A1 in its linear
order. Charge each C edge only its d, ignoring its word count.
An untouched move costs zero in the relaxation. A marked move
can replace a mark by the new output byte, or both marks can
merge. These marks are always high. Rotating an unmarked low
byte cannot separate two adjacent marks or move a wrapped pair.
Every valid reverse C path therefore gives a path of no greater
cost in this distance table. At each physical step discard the
result if its reversed queue contains no possible descendant
within the remaining d budget.

Keep the least number of high C words per queue, strict mask,
spent d and count of ASCII. With no cap on ASCII drop that last
coordinate. Break ties by using fewer rotations. The search runs
until no distances improve. No queue length or word count cutoff
is needed. Only assignment 22 can get past the first word while
retaining a possible descendant. Every reachable A1 A4 has spent
all three d. This last fact is checked on the finite search.

At the transition to S consume any preceding complete shared
pairs using all zero-d strict options. The intact marked bytes
cannot be touched by these pairs. Allow low rotations here too
as a relaxation. Each step reduces the number of bytes before
the marked pair. The dot itself must use strict B7. Test mask
disjointness at this step as at every preceding step.

| ASCII cap | States on 22 | First intact pair | First pair in position | First legal dot |
|---:|---:|---:|---:|---:|
| 0 | 3,312 | 27 | 29 | 31 |
| 3 | 5,264 | 14 | 29 | 31 |
| 4 | 5,344 | 14 | 16 | 16 |
| Unbounded | 4,993 | 14 | 16 | 16 |

The last three columns count high C words. In the third column
from the right the pair may be anywhere. The next column requires
a valid S prefix up to the pair. In the last column the dot must
also be compatible with the last mask. Monotonicity covers all
other caps.

## Matching local examples

The [replay](out/replay-direct31.txt) gives every strict word and
the concatenated expanded bytes in physical order. Each example
uses U, C on 22 and just the dot in S. The 31-word example uses
no ASCII and leaves 84 78 A1 EC B7. The 16-word example includes
four ASCII letters c in C and leaves 63 A5 81 98 B7. Both satisfy
the queue equality at every cut. The checker decodes each C byte
and rebuilds every strict assignment mask. Including the ASCII,
the second suffix needs eleven fewer Byte words, saving 88 data
bits on a different input.

Run `python3 direct31.py` after [setup](README.md).

## Use in the 112-bit search

With 112 retained opening bits in reverse, a detour between UTF-8
F and the first S leaves only the [short endings](SHORT_LABELS.md).
Shift JIS alone or mixed Byte and Kanji on 20 cannot end at three d.
A [direct C](DIRECT17.md) needs at least five d. The [unmarked
predecessor check](short_labels.py) eliminates every multibyte
assignment just before U. Thus a detour requires S C U.

Allow one Byte word each for F and U. At d = 3 with zero joins,
fewer than 33 high Byte words when the ASCII cap is below four,
or fewer than 18 otherwise, forces F immediately followed by S.
The original [prefix test](ENDPOINTS.md#reserving-enough-for-the-last-assignment-at-112)
then applies. Enable `-DQR_DIRECT31` in addition to `-DQR_LAYOUT112`.

In row 302 at 451-Q, the limit is 23 high Byte words and no
ASCII. The [original traversal](out/replay-Q451-control.txt) used
662,616,038 reverse visits. The new rule reduced that to
1,592,610. The forward search stayed at 18,437,580. Both runs
exclude this row. See [the three-row replay](Q451.md).
