# Excluding a second completed character before the first savings

In any successful [paired declared plan](paired.py) under the
[boundary assumptions](QUEUE_MEET.md), suppose the C++ reader has
completed at least two more Unicode scalars than JavaScript at
some JS word end. The following are lower bounds on unpadded price.

| Count widths | Forward budget | Reverse budget | Isolated maximum | Price at least |
|---|---:|---:|---:|---:|
| 1–9 | 565 | 803 | 41 | 1,329 |
| 10–26 | 625 | 878 | 48 | 1,457 |
| 27–40 | 648 | 911 | 48 | 1,513 |

There is no cap on lead. These bounds exclude a second pending
character *below* the [first strict savings](EARLIEST.md). Their
own optimality for a lead of at least two remains open.

## The transition list

Choose the excursion containing the specified position. Use the
[queue proof](QUEUE_FLOOR.md) including its unfinished C++ prefix p
and ordered string q of completed C++ characters ahead of JS.
The first word is ” on 15. The terminal triple is 豈比亥 or
姣比亥 on 26. Neither endpoint alone reaches a completed lead of two.

The [generator](multi_lead.py) runs the [two-direction audit](queue_audit.py)
and saves its transitions. Every nonzero prefix ID includes its
assignment, which prevents a change there. An edge removes the
first character c and appends the string t of newly completed
characters, allowing either string to be empty. Empty c is used
only when the entire incoming queue is empty. In that case the
matching first output has already been removed from t. The
reverse move removes the suffix t and restores c. It requires an
empty remainder if c was empty.

| Transitions | Count |
|---|---:|
| Changes from a positive completed lead | 1,189,724 |
| Native identities | 14,090 |
| From zero completed lead with an unfinished prefix | 118 |
| Total | 1,203,932 |

The audit includes every active completion on 25 and 26, along
with all allowed Shift JIS steps. Check both orientations using
the same transition list. Preserve the exact order of q throughout
both passes. A full state also stores the adjacent assignment and
mode, and a flag recording whether any visited q has length at
least two.

## Charging for rotations

Use the appropriate count-width headers. Charge 12 per declaration
and 13 per native cell. Combine the two packed modes, allowing the
cheaper header and at least three bits per digit or five per other
character. For a Byte word charge eight bits per byte capped at 16.
The cap is per scalar. Thus the largest isolated charge is 41 at
narrow widths and 48 at both wider widths, including Byte openings.

Keep every native identity as a real word. An aligned Byte or
packed identity simply rotates q. Allow a single such step at any
empty prefix. It costs the least of the possible body prices for
this character and the lesser of the packed and Byte openings
when entering the common copy mode. A singleton rotation can be
deleted because it leaves q unchanged. Deleting it and merging
the remaining mode runs cannot increase the price.

Carry the last retained assignment across copies. Between adjacent
retained assignments that differ, charge one change. Treat the
copy mode and shifted 20 Byte as a common mode for openings,
suppressing an opening even on an assignment change between these
two. These relaxations never overcharge. In particular the only
noncopy packed steps are on 25, where no packed byte can reproduce
its ASCII value without a zero byte. A copy adjacent to a retained
packed step therefore requires a real opening. The same applies
to a copy adjacent to a retained native cell.

## Dominance and integer search

At equal p,q a history that has already reached two may replace
one that has not. The converse is disallowed. For adjacent labels
u and v, a cheaper label u can simulate v if its saving covers

    12 [assignments differ] + header(mode of v) [u differs from v].

The [checker](multi_lead.py) tries all 1,259,712 label triples per
width for the next retained word. If instead the next move is a
copy, the first copy's opening and a possible later declaration
are covered by the same credit. The remembered modes are then both
Byte. Only the differing assignment can still affect the next
retained step, by at most 12 bits. This argument holds in both
directions.

The [C++ search](multi_lead.cpp) uses integer cost buckets. Each
distinct prefix and queue is stored once with a list of labels.
All hash matches compare the complete queue. The temporary buffer
bound is asserted on every expansion. There is no truncation or
probabilistic acceptance. The smallest charge for a continuation
after a native label is 13, either for another cell or because a
new cheaper body would need a header. All other moves cost at
least three.

## Exhaustion

Use the [cut argument](QUEUE_MEET.md) with budgets F and B in the
table. If a price is at most F + B + 1 less the isolated maximum,
there is a cut whose two standalone parts are within the budgets.
The two enumerations must agree on p and the ordered q at that
cut. At least one of the paths must have its flag set. Direct
comparison in the [replay](out/replay-multi-lead.txt) finds no such
match at any width. Before applying the flag test the intersections
have 11, 15 and 15 keys respectively. At middle widths, for example,
the forward search visits 5,733,834 labels and the reverse search
9,365,312.

Run `PYTHONPATH=.deps:. python3 -B multi_lead.py` on a little-endian
system with a C++20 compiler. It reconstructs the word data, checks
the dominance inequalities, compiles the traversal and runs all
three pairs of budgets. Historical priority is unverified.
