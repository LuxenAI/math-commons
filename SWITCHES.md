# Skipping redundant changes of character set

The [expanded solver](optimize.py) and [declared paired
solver](paired.py) now skip some of the repeated work at
character-set changes. The replay compares the entire returned
segment sequence, including its bytes, with the unfiltered search.

| Input | Solver | Previous price evaluations | New evaluations |
|---|---|---:|---:|
| 444 calls on 148 inputs | Expanded | 716,253 | 197,610 |
| Same calls | Paired | 2,225,736 | 255,694 |
| 64 digits | Expanded | 225,300 | 35,826 |
| 64 digits | Paired | 744,375 | 46,211 |
| 100 mixed ASCII scalars | Expanded | 314,370 | 50,422 |
| Same input | Paired | 978,375 | 70,046 |
| [499 scalars](GAP_H_SHORT.md), wide | Expanded | 1,386,092 | 207,128 |
| Same input, middle | Paired | 4,347,848 | 300,847 |

All 888 main results agreed, including equal-price ties and
failures to find a plan. On the 499-scalar paired case this
eliminated **93.1%** of calls to the mode price calculation.
Counts measure the specific operation on these test inputs.
Timing depends on the workload, mapping initialization, rendering
and the two readers.

## Why two predecessor prices suffice

Process predecessors in the original order. Consider a fresh
declaration on assignment e. Every source assignment other than
e pays twelve bits and starts the next mode with packing phase
zero. Once the reader cursors, e and spelling are fixed, the
successor and its incremental cost are the same for all these
sources. Even one earlier source on a different assignment from
e with no larger accumulated cost makes this change redundant.
An unchanged assignment must still be tested since it can avoid
headers and carry a packing phase.

Maintain the least cost among the already processed sources, its
assignment a, and the least cost on any assignment other than a.
For a change to e different from a the first cost is the best
predecessor. For e equal to a use the second. Consequently a new
strict record must try every change. A predecessor matching or
trailing the record can be competitive only for e equal to a,
and only if it strictly beats the second cost and is itself on
a different assignment. Equal costs keep the first candidate.
If an earlier candidate was itself skipped, the same argument
leads to an earlier tested one. This preserves insertion order as
well as all minimizing links.

The expanded search applies the test on ASCII in the initial
pass. Its key is the byte offset at this text position. Only
predecessors able to switch to a positive declaration take part.
The implicit alternatives and the history-dependent second pass
remain unchanged. The paired search only applies it when both
readers are at a word boundary at the same byte offset. Its key
also includes the C++ text cursor. Unfinished C++ words retain
their existing assignment.

## Replay

After [setup](README.md) and `python3 -B gap_h_short.py`,
run `python3 -B verify_switches.py`. It explicitly checks
59,049 small histories, then disables the filtering to obtain
reference solutions for both solvers. It counts calls to
`pack` after the other feasibility tests. See the [replay
log](out/replay-switches.txt).
