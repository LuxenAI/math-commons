# A lower bound from the order of opening charges

Use the [periodic interval model](PERIOD.md) with score F = 3Y−32t.
An inverse state gives a nonempty byte queue q, a suffix starting
on page a and a suffix charge p. The suffix pays a fresh opening
for its first group. We can also bound the **missing prefix**,
even after the suffix has seen the marked dot. This reduces the
number of settled inverse states used to prove the [35-bit
tradeoff](PERIOD_35.md).

## Prefix prices

A group has a label (assignment, mode). In score units a label
opening costs three times the header plus 36 for a new declared
assignment. Write B for a declared Byte opening and S for a
declared shared Hanzi opening. Each Byte word of length n costs
32−8n and each native cell costs 39. Compute a shortest-path table
starting from every growing first word. State consists of the
positive queue, last label, whether a marked dot has occurred and
whether a change has occurred since its first occurrence.

Add the body prices, with a discount on the first word of
max(0, B minus the word's own declared opening). This matters
for a native start at middle widths, where 90 replaces 96.
The following charges omit the initial opening.

* Before the first mark charge 72 for a change of assignment,
  36 for changing only mode, and zero for any change into 30.
* After the first mark allow one label change free, then charge
  36 for each change. Unchanged labels always cost zero.

Follow the [prefix recurrence](PERIOD_EARLY.md) including free
ASCII rotations and the extra UTF-8 identity rules. A reversed
interval may end on implicit Latin-1, after which no declared
label can follow. No such change is possible before a mark.
Every step has nonnegative charge. A zero-price step cannot
increase the length, so bucketed shortest paths terminate at
any fixed ceiling.

Let A(q) be the minimum over all prefixes and D(q) the minimum
over marked prefixes. Compute through 111, reserving 39 until a
mark is present. Thus D is complete through 111 and A through 72.
Missing values can be used only up to those limits. With a total
score ceiling C the following conditions are necessary.

| Suffix | Required inequality |
|---|---|
| Contains the mark | A(q) ≤ C−p |
| Has no mark, a = 30 | D(q) ≤ C−p−B |
| Has no mark, a ≠ 30 | D(q) ≤ C−p−B−S |

## Why sharing a boundary cannot break the inequalities

The first step cannot be the mark. An initial shared group ends
with a high lead AE or B1 and cannot continue on 30. Thus an
initial opening and the marked opening occur separately.

If the suffix has no mark, reserve the actual first opening
using B and the first-word discount. Reserve S for the first
marked group unless the suffix itself starts on 30. Every change
into 30 before the mark is free in the table. All earlier
remaining changes cost at least their recorded charges. A final
prefix group sharing the suffix opening can lose its entire
opening. If that group contains the first mark, the suffix
starts on 30, already covered. Otherwise there are j ≥ 1 changes
after the first mark. At least j−1 of them pay at least 36 each,
even allowing the very last to be free. This covers exactly the
charges recorded after the mark.

If the suffix has a mark, reserve neither opening. There is at
most one shared final change. Its recorded price is at most 72,
paid for by the unused first opening. If the whole prefix shares
the first suffix group, there are no changes to account for.
The inequalities apply to the actual suffix cost, so replacing
that cost by a still smaller inverse distance is safe.

The [earlier 97-point filter](PERIOD_EARLY.md) counted bodies
alone. For completeness, the six-point difference on a middle
native start cannot invalidate that test. With a budget at most
97 after subtracting B and the marked opening, at most 103
points remain with the discount restored. Two native cells
already use 78, leaving less than one additional change or a
third native cell. A growing native start leaves A6, AE or B1.
None can accept a dot immediately, and none can rotate. An
intermediate nonshared Byte group would cost at least 36.
The [catalogue test](period_phase.py) checks these starts in
both orientations.

## Replay

With the earlier filter and the new one, the following four
runs agree on all entry scores, the complete ordered lists of
paths through 33 bits over P and both traversal call counts.
These counts are for the inverse table only. The new prefix
table separately settles 729,277 or 729,278 forward states and
685,232 reverse states.

| Width, direction | Paths | Earlier inverse states | New inverse states |
|---|---:|---:|---:|
| Narrow forward | 4,099 | 18,394,866 | 13,199,764 |
| Narrow reverse | 29 | 7,584,156 | 5,362,445 |
| Middle forward | 1,592 | 43,872,597 | 27,555,393 |
| Middle reverse | 2 | 7,813,126 | 6,180,296 |

The full 35-bit lists contain 14,286 narrow and 3,523 middle
paths. Repricing a middle path at wide widths adds six points
per native run, while the periodic floor increases by six.
Every path contains a native mark. Thus all wide paths through
35 bits occur in the middle list. The multiset through 27 agrees
with both directions of the earlier direct wide search.
The implicit searches through score 731 exclude every undeclared
case here.

After [setup](README.md) run `python3 period_phase.py` for
the [checks](out/replay-period-phase.txt), or add `--rebuild`
to regenerate the two controls and four new searches.
The inverse engine uses `QR_PERIOD_PHASE` and `QR_PERIOD_BOTH`.
Historical priority is unverified.
