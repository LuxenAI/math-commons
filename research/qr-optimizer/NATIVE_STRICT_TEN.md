# Sharp QR prices with nine or ten repeated modes

[Table of 97 length bounds](out/native-strict-ten.csv) · [All isolated prices](out/native-strict-ten.txt) · [Replay](out/replay-native-strict-ten.txt) · [Example inputs and images](out/native-strict-length.zip)

Use the [strict native QR model](NATIVE_STRICT.md) with 13,976 eligible
cells, excluding the middle dot. Fix Unicode text, raw C++ bytes and
error correction level between the two explicitly declared plans in
each comparison. Require one Model 2 symbol. The C++ reader can get
at most three completed characters ahead of JavaScript. Both must
return the same text. Historical priority is unverified.

A repeat is an adjacent pair of cells in the same native mode.
With **at most ten repeats** across the input, every version
reduction saves at most **four versions** and at most **22.61%**
of grid area before the quiet zone. Both records are attained.

| Start | Destination | Characters | Aligned bits | Minimum bits at destination |
|---|---|---:|---:|---:|
| 29-L | 25-L | 292 | 12,256 | 9,880 |
| 29-M | 25-M | 229 | 9,549 | 7,851 |

Without restricting repeats, the new search extends **70 of 97**
[shortest input proofs](NATIVE_STRICT_LENGTH.md) to lead three.
It also proves the price at that length in 65 cases. Each row fixes
the earlier destination or a smaller one. All 27 unresolved lengths
are within six cells of the reported examples. The table below
shows the six length results added to the [previous 64](NATIVE_STRICT_REPEATS.md).

| Reduction | Fewest cells | Minimum bits for any shorter candidate | Capacity | Miss |
|---|---:|---:|---:|---:|
| 34-L → 30-L | 393 | 13,884 | 13,880 | 4 |
| 25-Q → 23-Q | 137 | 4,918 | 4,912 | 6 |
| 32-Q → 29-Q | 200 | 7,323 | 7,288 | 35 |
| 23-H → 22-H | 94 | 3,555 | 3,536 | 19 |
| 26-H → 24-H | 113 | 4,120 | 4,112 | 8 |
| 38-H → 34-H | 212 | 7,691 | 7,688 | 3 |

The shorter-candidate column is a lower bound using only the
preceding aligned capacity and the stated lead. No such candidate
fits. These rows do not assert a lower bound for arbitrary QR text.

## Recovering all shifts through ten repeats

A shift is a first departure from reader agreement through the next
complete return. The [earlier cut](NATIVE_STRICT_REPEATS.md) proved
each shift needs at least eight repeats. Repeats inside disjoint
pieces add, so at most one shift can occur in this search.

Cut at the **second repeat**. The prefix includes one repeat and
the suffix at most eight. The equal modes at the cut pay the
remaining repeat. [Search both ways](native_strict_repeats.cpp)
as in the earlier proof. The prefix and suffix labels at a cut
must agree on the residual and mode. The two searches record the
minimum repeats for each label. There are 3,127,072 prefix labels,
54,209,885 suffix labels and 3,135 common labels.

A prefix or suffix can now cost more than its stored minimum.
Recover paths starting at every meeting with allowance one in the
prefix search and eight in the suffix search. Undo each possible
edge and subtract its repeat charge. Continue if the stored minimum
at its predecessor fits the remaining allowance. Retain the largest
allowance seen per label, revisiting it on a strict increase. This
covers every actual path by induction from the cut in each direction.
Project the 11,523 recovered prefix labels and 444,480 suffix labels
onto their 296,571 distinct residuals. The projection may admit
extra combinations. Every edge used below still follows a real rule.

## A finite price formula

Rebuild the shift graph on these residuals remembering the last
assignment and mode. It has 867,504 vertices and 2,555,458 edges.
For each vertex find lower bounds f and g on the repeat counts
from the source and to the terminal by zero-one shortest paths.
Check each edge inequality and zero at the corresponding endpoint.
For a partial path keep only repeat counts from f to 10 − g.
This leaves 946,109 states and 1,782,833 edges in the
[price calculation](native_strict_ten.cpp).

For each successive length retain the smallest competing price at
each state, once for middle and once for wide count widths. The
initial price is zero at the source. Every edge adds 13 payload bits,
12 on a new assignment and the correct header on an assignment or
mode change. A continued segment costs only 13. Equal states have
the same continuations. Thus each recurrence is exact by induction.
The largest possible data capacity divided by 13 bounds the length
by 1,819. Formal repricing ignores segment count overflow. A fitting
symbol cannot reach that overflow at its own widths.

For an isolated shift let n be its length. The endpoints are Hanzi,
so the number of mode runs n − d is odd. At d = 9 the first possible
length is 92 and its middle and wide minima are 3,516 and 3,692.
At d = 10 they are 91, 3,447 and 3,619. After those initial cases,
all lengths capable of fitting follow this rule

| Repeats d | Length n | Middle minimum | Wide minimum |
|---|---|---|---|
| 9 | even, n ≥ 94 | 32n + 560 + c | 34n + 550 + c |
| 10 | odd, n ≥ 93 | 32n + 523 + c | 34n + 511 + c |

Add c = 6 at n congruent to the first possible length modulo four,
and zero otherwise. The [checker](native_strict_ten.py) compares
the expression against every reachable length. Formal prices first
depart from it at 784 and 783 respectively. These and every later
exception exceed even the largest capacity at the corresponding
widths. This finite rule does not extend to infinite walks.

## Allowing exterior cells

Keep the length, repeat count and two end labels. Each end is the
original Hanzi endpoint of the shift, an exterior Kanji or an
exterior Hanzi. The opener and closer force assignment changes
at both boundaries. When adding a cell at either end, increment
the repeat count on equal modes. A cell extending an exterior
segment costs 13. A new exterior run costs 39 or 43 at middle widths
and 41 or 45 at wide widths, for Kanji or Hanzi respectively. The
two end labels may be sorted since either end can be extended.
Both endpoint charges are symmetric. The independent [test](test_native_strict_ten.py)
checks these prices by enumerating exterior runs through 536 cells.

Let δ be one minus the number of Kanji endpoints of the entire input.
This equals the Hanzi run count minus the Kanji run count. With d
repeats the aligned price at the preceding widths is

    X = a n − (a − 13)d + 2δ,    a = 41 at middle or 43 at wide.

For a start v and correction level e, keep X at least one bit above
capacity at v − 1. Try each candidate destination using its own price.
The [absolute shift bound](NATIVE_ABSOLUTE.md) excludes destinations
below 11. For each start take the first destination still possible,
relaxing the requirement that the aligned price also fit v. This can
only overestimate the grid saving. The two examples above meet the
largest area bound of 4,000 / 17,689, from 133 to 117 modules per
side. Their archived aligned plans each have exactly ten repeats.

For the 97 earlier reductions test only lengths through the known
example at the required destination. For d ≥ 11 the aligned formula
gives n ≥ ceil((capacity(v − 1,e) + 1 + 11(a − 13) − 2)/a).
Take the lesser of that bound and the first surviving length with
at most ten repeats. When the former exceeds the example's length,
the search also covers every bit improvement at that length.

## Replay

With the [pinned setup](CORE_ORDER.md#replay) and C++17, the first
command recomputes all 2,481 isolated price pairs. The second starts
from their checked digest.

    PYTHONPATH=.deps:. python3 -B native_strict_ten.py
    PYTHONPATH=.deps:. python3 -B native_strict_ten.py --replay
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_strict_ten
