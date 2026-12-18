# At least 31 ECI declarations and 32 segments per shift

Use the [declared two-reader contract](NATIVE_EXACT.md) on all 13,977
native cells with an aligned spelling, including the middle dot. A
shift begins at the first departure from a common boundary and ends
at the first full return. Both text and bytes stay fixed. There is no
assumed bound on shift length or completed lead.

Count a run whenever the effective ECI assignment changes, including
the first assignment. Each run requires a declaration. Physical splits
and redundant declarations only increase the cost. The opener on 15
and closer on 26 cannot share declarations with aligned neighbors
(20, 29, 30) or neighboring shifts.

## A cut between whole runs

Use the [local transition graph](CORE_NATIVE_SHIFT.md) after the
[occurrence trim](native_carry.py). Its state is the exact UTF-8
prefix and ordered queue of completed C++ scalars. Treat a nonempty
walk on a single assignment as one edge of cost one. At a pending
prefix both adjacent cells necessarily use 26, so a minimum-run walk
needs cuts only at empty prefixes. The opener leaves ± and cannot
continue on 15. The checker verifies both facts on the retained rules.

Choose a complete walk minimizing the number of runs, breaking ties
by length. Every boundary after j runs has minimum forward cost j.
A cheaper prefix could replace the old one, and the join would add
at most the sum of the run counts. The same holds for suffixes.
Within one run, revisiting an identical residual would allow deletion
of the intervening cycle. These arguments take place in the local
graph before any capacity or length constraints.

Start a breadth-first search at ± with cost one. For each new
boundary, trace every continuation on a single assignment. Emit each
eligible prefix as a new boundary and continue the same run even if
that boundary was seen earlier. Stop a branch on an exact repeat
within the run. The reverse search uses the same procedure from the
terminal at cost zero, stripping an output suffix and restoring the
consumed scalar. Hence both searches cover the boundaries of a
minimum walk. Their visited tables compare complete states.

Forward search finds no terminal through 16 runs. Any minimum through
30 runs must therefore cross after run 16 with at most 14 remaining.
The 20,899,087 distinct forward fingerprints at layer 16 are disjoint
from all reverse visits through layer 14. A fingerprint collision
could only reject the proof. The last layers stream without storing
another visited table. Array limits are checked by assertions, never
used to discard a branch.

For an empty terminal queue, the last rule can have no output.
Exactly one retained rule qualifies. It consumes no queued scalar
and has predecessor prefix 32, also with an empty queue. The same
test there forces predecessor prefix 154. Thus the last two cells
are Kanji followed by Hanzi, both on 26. Neither can use Byte mode
on 26. This forces at least one extra segment inside an ECI run.
The opener and closer also force two distinct Hanzi segments.
For n cells, the middle and wide bit costs are consequently at least
13n + 828 and 13n + 892. Charge 12 bits per declaration, 14 or 16
per segment, and another four for each forced Hanzi segment.

A separate byte-level check identifies the ending as 比亥 without
using the transition table. To finish with an empty queue and at
most one pending byte, the preceding queue must also be empty.
Otherwise both new bytes would have to remain pending with no
completed output. The word must therefore finish its own JS scalar.
Only 亥 has a word matching the end of its UTF-8 spelling, leaving
the prior prefix E4. Only 比 has a word matching the end of its
UTF-8 spelling followed by E4, leaving the prior prefix E6 AF.

## Restricted comparison and replay

On the complete [lead-two graph](NATIVE_LIMIT.md), price cells by
assignment changes or by changes of the assignment and native mode
pair. The latter counts minimum data segments because no permitted
Byte segment can combine the two native modes on one assignment.
The script checks all distance inequalities and reconstructs attaining
walks. Both render at 12-M and pass the pinned readers. They use
2,201 and 2,200 bits in the order shown.

| Quantity | Unrestricted floor | Exact at lead ≤ 2 | Cells in a witness |
|---|---:|---:|---:|
| ECI declarations | 31 | 43 | 67 |
| Data segments | 32 | 48 | 68 |

The witnesses give unrestricted upper bounds. Sharpness without the
lead cap and historical priority remain open.

    PYTHONPATH=.deps:. python3 -B -m unittest test_native_run_floor
    PYTHONPATH=.deps:. python3 -Bu native_run_floor.py
