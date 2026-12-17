# Sharp bit prices with a four-character lead

The [52 version thresholds](NATIVE_CUT.md) and the one-bit 40-L
comparison remain sharp when C++ can complete four characters ahead
of JS. In particular the **10,475-bit** [26-L](out/native-cut/L-40-best.png)
reading is optimal from 40-L under this lead limit. It misses 25-L by
267 bits. Requiring precisely one bit of aligned overflow beyond 39-L
raises the minimum to **10,497 bits**.

Use the same 13,977 [native cells](NATIVE_EXACT.md), fixed Unicode
text, C++ bytes, correction level and mandatory declared ECIs. X is
the aligned wide price. Y is the competing price at the indicated
widths. Compare unpadded bit counts in one Model 2 symbol. A shift
starts at the first departure from alignment and ends on the next
complete return with no pending prefix.

See also the [108 remaining thresholds](NATIVE_MIDDLE_FOUR.md) for versions 1–27.

## Every sufficiently cheap shift stays at lead three

| Y widths | Score D | L | R | Strict cutoff | Interior prefix labels | Suffix labels | Queue and prefix pairs |
|---|---|---:|---:|---:|---:|---:|---:|
| Middle | 5Y − 2X | 2,990 | 4,500 | 7,490 | 138,843,453 | 184,006,359 | 629 |
| Wide | 27Y − 11X | 16,770 | 25,660 | 42,430 | 120,254,812 | 175,822,660 | 459 |

The [checker](native_cut_four.cpp) recovers a set containing every
queue on every shift with D strictly below L + R. The maximum length
is three for each row. Thus a shift that actually reaches four requires
at least the score in the cutoff column.

Start with the [four-character potential](NATIVE_CAPS.md) and the
[cut closure](NATIVE_CUT.md). For prefix P the excess D(P) − h(P)
cannot decrease. Store prefix labels only while this excess is below
L. Store suffixes S backward while their score plus the minimum of
h(i) − J(i,S) over compatible projected prefix states i is below R.
Here J is the [join rebate](NATIVE_WINDOWS.md#price-of-a-join). A label
in either window records the exact queue, pending UTF-8 prefix, shifted
assignment and aligned boundary label. Retain the least price per label.

To save memory, the prefix search omits exits. After both windows close,
expand every prefix label again. Match any edge that reaches the end or
crosses the prefix threshold immediately against the completed suffix
window. Seed the two closures at each pair below the score cutoff.

For completeness take any actual shift below the cutoff. Cut at the
first label after the opener for which the prefix window lacks a price
no greater than the actual prefix price. The terminal is always omitted,
so such a cut exists. The preceding label is stored cheaply enough.
Extending its stored price along the actual edge gives a price no higher
than the actual price at the cut. This edge must be tested as an exit,
since otherwise the final relaxation check would cover the next label.

If the cut precedes the end, actual excess has reached L and remains
at least L. Every actual suffix at or beyond that point therefore passes
the suffix test, using its actual projected prefix state as a candidate.
The terminal has the empty suffix available regardless. Consequently
the cut supplies a matching pair, with both prices no higher than in the
original path. Extending the prefix forward from the cut uses the suffix
window. Extending the suffix backward uses the prefix window strictly
before the cut. At every position the corresponding original label in
that opposite window suffices to pass the price test. This recovers the
whole path even if a cheaper representative crosses the threshold later.
Both windows and both closures are rechecked after convergence.

## How the exact labels fit

The residual uses 57 bits. Four 14-bit symbols fit without a pending
prefix. With a pending prefix the queue has at most three symbols, so
one slot can store the prefix, distinguished by bit 56. Seven bits
carry the boundary label. The two price tables use 2²³ groups apiece,
with 33 and 40 slots per group. Each 64-bit slot holds

* 41 explicit key bits,
* 15 price bits, with 2,048 added to the middle score or half the even wide score,
* 7 bits for displacement in groups and one active flag.

The hash permutes only the residual via odd multiplication modulo 2⁵⁷
and invertible xor shifts. The low 23 bits specify a home group,
recovered by subtracting the stored displacement from the actual group
modulo 2²³. Together with the explicit bits this restores the entire key.
All labels with a common residual begin at the same slot. Linear probing
without deletion checks every compatible entry before the first empty
slot or the displacement limit. Insertion aborts on exhausting this
limit. Zero marks an empty slot and every stored price is checked to
fit and be nonzero after encoding.

## Checking the retained queues

Rebuild all allowed transitions among the retained pairs using
[the Python checker](native_cut_four.py). A priced state adds the
[normalized aligned price row](NATIVE_RESIDUE.md) and last competing
label. Include all walks in this graph. Compute shortest distances
from the opener and to the terminal. At a state, adding those two
distances and the isolated opening cost gives the minimum score
through that state. The edge checks on both distances certify the
lower bounds. Both distances start from actual endpoints and relax
along actual edges, so finite values are attained.

For the middle comparison, 1,398 priced states give minimum 7,263.
For the wide comparison, 983 states give minimum 41,360. Every
retained pair occurs below the respective cutoff. Since every shift
below the cutoff is covered, both minima are sharp for a single
shift at completed lead up to four.

## Applying the scores

For each row of the [price table](out/native-cut/prices.csv), let x
equal the previous aligned capacity plus one. A cheaper plan would
have X ≥ x and use at most the recorded Y minus one. Count at least
ceil(x/45) cells of 13 payload bits to exclude narrow versions. For
the seven wide destinations first exclude middle versions through
their maximum capacity at the same level. The largest resulting score
budget is 7,486 at middle widths and 42,134 at wide widths.

The two minimum scores show that each shift contributes positive score.
Aligned intervals contribute nonnegative score. Shift boundary pages
cannot join an adjacent piece on the competing side, and joining aligned
pieces can only lower X. Thus every shift in a putative improvement
must itself lie below the corresponding cutoff and stay at lead three.
The earlier sharp exclusions now apply to that complete input.

## Replay

With the [pinned setup](CORE_ORDER.md#replay) and C++17, allow about
six GiB of available memory. The main tables occupy 4,672 MiB. The two
searches run sequentially.

    PYTHONPATH=.deps:. python3 -B native_cut.py
    PYTHONPATH=.deps:. python3 -B native_cut_four.py

The [replay](out/replay-native-cut-four.txt) checks both score budgets
and both window closures, then verifies the retained queues by
repricing. A larger lead remains outside this proof.
