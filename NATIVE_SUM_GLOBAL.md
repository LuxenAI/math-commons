# Removing the lead cap from the 101 bound

Use the [strict alphabet and two-reader contract](NATIVE_STRICT_SUM.md).
Write *n* for the cell count and *d* for the number of adjacent equal
native modes. This check tests every first-return shift reaching at least
five completed queued characters. There are **no such shifts with n + d ≤ 101**. The opener and closer
are both Hanzi, so the number of mode runs is odd. Since n + d equals
twice n minus that run count, reaching five requires **n + d ≥ 103**.
The [lead-four proof](NATIVE_STRICT_SUM.md)
handles the other shifts. Together these checks prove n + d ≥ 101
without any lead cap. All equality paths stay within lead two, so the
447,676,416-text census and exactly 29 version reductions at equality
also hold without a cap. The result concerns the strict 13,976-cell
alphabet and does not assert historical priority.

## A queue potential

Use the [strict live-symbol closure](NATIVE_STRICT.md) in both directions.
Project away assignment labels while preserving the local rule and
native mode. This leaves 127,595 different transitions. The local
weights allow all those assignments at every step.

For residual *q*, let *B(q)* be the weight of the unfinished UTF-8
prefix plus the sum of all queued scalar weights. In the
[integer table](native_sum_global.txt), negative keys are negated
prefix indices and positive keys are Unicode code points. Absent
weights are zero. Only the two endpoints of a rule contribute to
the change in *B*. Subtract the incoming prefix and consumed head
weights, then add the outgoing prefix and the weights of up to two
emitted scalars. The largest increase over all rules is **99**.

For a prefix and complementary suffix define

    F = 100 (prefix cells + internal repeats) − B(q)
    G = 100 (suffix cells + internal repeats) + B(q).

The opener costs one and leaves ±, of weight −210, so F starts at
310. The reverse search starts at agreement with G equal to zero.
Appending a cell to the prefix or prepending it to the suffix adds
at least 100 minus the potential increase in forward order. Hence
both adjusted scores increase by at least one. At a join,

    F + G ≤ 100 (n + d),

because only a possible repeat at the cut itself has been omitted.

The weights were discovered by sampling near the ends of smaller
searches. A linear program favors negative weights on queue entries
more frequent in the forward sample and positive weights in reverse.
The replay needs only the integer inequalities checked directly on
every rule.

## Two disjoint searches

The [checker](native_sum_global.cpp) retains the complete ordered
queue, exact UTF-8 prefix, adjacent native mode, and a bit saying
whether this half has reached five. It stores the least adjusted
score for each such label. A pending prefix is rejected only if all
local continuations in the search direction die before seven steps
without clearing the prefix. The buffer bound is asserted on every
expansion. It never discards a path for exceeding a chosen lead.

Expand the forward search for *F < 4,430* and record the residual
and history bit after every transition crossing this threshold.
Sort and deduplicate their 64-bit fingerprints. Expand the reverse
search for *G < 5,671*. At every reverse label check for a crossing
with the same residual and at least one history bit set. The internal
labels use full queue equality. A fingerprint collision could only
add a spurious meeting.

Suppose a complete shift of charge at most 101 reached five. Its
opening label is in the forward table, and that table reaches no
terminal. Along this shift choose the first label lacking a stored
score no greater than its actual *F*. A cheapest representative of
the preceding label could take the same transition. It would supply
a sufficiently cheap label unless the step crossed the threshold.
The search must therefore have recorded this crossing and its actual
*F* is at least 4,430. Then *G* is at most 5,670. Every shorter
suffix has an even smaller adjusted score, so reverse search reaches
this residual with the required history. A disjoint check rules it out.

The sorted vector contained **26,601,625** distinct fingerprints.

| Direction | Exclusive bound | Labels | Marked labels | Peak | Matches |
|---|---:|---:|---:|---:|---:|
| Forward | 4,430 | 23,544,090 | 15,703,592 | 10 | 0 |
| Reverse | 5,671 | 26,110,990 | 8,372,947 | 8 | 0 |

## Replay

With C++17 and the [pinned dependencies](CORE_ORDER.md#replay), run

    PYTHONPATH=.deps:. python3 -B native_sum_global.py
    PYTHONPATH=.deps:. python3 -B native_strict_sum.py

The [unrestricted driver](native_sum_global.py) reconstructs all local
rules and checks every potential increase independently in Python.
The [log](out/replay-native-sum-global.txt) reports the two searches.
The second command certifies the remaining lead-four case and verifies
the equality witnesses.
