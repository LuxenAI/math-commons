# A weight bound for reverse intervals with 76 retained opening bits

Use the [paired Model 2 contract](README.md) and the positive interval
of [the pressure search](NARROW_L.md) that contains the shared middle
dot. Read the interval from right to left. Suppose it retains exactly
76 opening bits, including declarations. Earlier or later groups can
be absent from the interval.

Let b count the retained non-ASCII Byte scalars. On each retained base
word charge its length minus one and subtract one more if the word is
eligible for native Hanzi or Kanji. Let d be the total charge over
**all** retained words. Then

    b + 2d ≥ 61.

No bound on the byte lead, number of shared cells or number of joins
is assumed. Sharpness and historical priority are open. As one
application a profile allowing 29 Byte scalars and five d has weight
at most 39. It is impossible regardless of the available joins.

## Keep both ways of starting the interval

The [reverse start test](PREFIX76.md) and [last group
test](LAST_GROUP.md) leave F S C in scan order. F uses UTF-8,
S shared Hanzi with a dot, and C a fixed single-byte page. The queue
is always high, so the interval contains no ASCII. It ends in alignment
on C. Unlike [the three-segment result](UTF8_76.md), the interval may
begin with a crossing in F. Thus the proof uses no whole-symbol price
inequality.

Write f, h and m for the F, S and C lengths in scalars. Suppose
f + m + 2d ≤ 60. The [reverse pair](PAIR_L.md) survives all of S.
With all labels free the minimum d charge on C is at least five.
Thus m ≤ 49, since f ≥ 1. Only pages 7, 21, 22 and 23 remain.

Read the queue at the entrance to C in physical order. Call this q
and let e be its length. If e ≤ 2h the queue lies entirely within S.
The synchronized pass calculation for [contained
queues](UTF8_76.md) excludes all four pages through 54 C words.

Otherwise q consists of the expanded S cells followed by a nonempty
prefix p of the expanded F. With a denoting base bytes and y expanded
bytes in physical order, put u = p a_S. The queue equation implies

    y_F = u a_F c

where c is empty at alignment or a single trailing byte at a crossing.
Indeed every UTF-8 word grows the lead by at most two. Crossing from
a strictly negative lead to a strictly positive one requires growth
two. This needs a singleton base spelling matching the middle byte
of a three-byte expanded word. Four-byte scalars have only their
identities. Enumerating every alternative gives exactly four cases.

| Base byte | Expanded UTF-8 |
|---|---|
| B8 | E0 B8 98 |
| B9 | E1 B9 97 |
| BA | E1 BA 83 |
| BD | EF BD BD |

Every suffix of F up to closure has the same equation with its own
pending bytes. Every byte at least F0 in its expanded substring
starts a four-byte scalar whose base identity already accounts for
that byte. Hence no nonempty pending string can contain a byte at
least F0. While it is positive its first byte starts the next UTF-8
word. All active F words therefore have length two or three.

## Weighted replay

For C use the [weighted pass graph](UTF8_76.md), generating every
derivation through weight 59 with one point per C scalar and two
per d. The graph reads a reversed nonempty UTF-8 prefix, complete
reversed shared cells, the mark and further complete reversed shared
cells. For each node and exact weight maximize the number of leaf
bytes. A leaf contributes its actual length. A production sums the
child lengths at every split of its weight after paying the rule.
The terminal adds only weight. Thus every permitted e is bounded
before enumeration.

| C page | Graph nodes | Roots | Largest e |
|---:|---:|---:|---:|
| 7 | 3,114 | 33 | 14 |
| 21 | 0 | 0 | — |
| 22 | 52,686 | 102 | 19 |
| 23 | 0 | 0 | — |

For each generated q try all splits into expanded S and p, all
matching base S words, and every possible continuation in F within
the remaining d allowance. The excess t = length(a_S) − h is
at least floor((h−1)/2) by the [UTF prefix
test](UTF8_76.md). Use the full weight allowance at every h, e and t.
For the four crossings supply an extra overlap with the last byte
of y removed. This can only match the final step from a one-byte
pending prefix. A three-byte UTF-8 lead still requires three bytes
in every complete-word match. The overlap consumes the only pending
byte and closes the path at zero d.

The first test omits the f part of the objective and requires only
m + 2d ≤ 59. It leaves nine prefixes on 22 and none elsewhere. For
each surviving u, independently recover the minimum of f + 2d_F.
Run Dijkstra on valid UTF-8 prefixes. At each step with current
prefix v, keep all strict alternatives x for the next UTF-8 word y
such that v x = y r. Charge one plus twice the d of x, and continue
from r. When v ends inside y, enumerate every matching overlap. The
four crossing alternatives add edges of weight one from a one-byte
prefix to termination. All edges have positive weight and the
remaining prefix can never increase in length.

Add the minimum tail weight to m + 2d_C and twice the S charge.

| Prefixes | m + 2d_C | d_S | Minimum f + 2d_F | Total |
|---:|---:|---:|---:|---:|
| 3 | 43 | 1 | 23 | 68 |
| 1 | 44 | 3 | 20 | 70 |
| 5 | 48 | 1 | 22 | 72 |

All totals exceed 60. These nine checks alone cannot exclude weights
from 61 to 67 because larger C budgets were outside the first test.

After setup run `PYTHONPATH=.deps:. python3 -B retained76.py`.
The [checker](retained76.py) uses the unchanged
[UTF-8 enumerator](utf8_76.cpp) and regenerates its input tables.
See the [replay](out/replay-retained76.txt).
