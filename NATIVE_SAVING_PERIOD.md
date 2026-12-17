# The maximum middle-width bit saving repeats every twelve cells

[All 48 measured comparisons](out/native-saving-period.zip) · [Price table](out/native-saving-period.csv) · [Replay](out/replay-native-saving-period.txt) · [Additional readers](out/replay-native-saving-period-readers.txt)

For 275 cells at level L an aligned plan needs 10,895 bits at
version 26. The same text and bytes fit in **6,021 bits at version
19**. That saves **4,874 bits** and reduces the side from 121 to 93
modules. No other input of this length in the model can save more
bits when both prices use the header widths of versions 10 through 26.

## Scope

Use the [declared comparison](NATIVE_RECORDS.md) on the 13,977
eligible native cells with the two pinned readers. A cell has one
Unicode character and two prescribed bytes. The two plans for an
input keep the text, C++ raw bytes and correction level fixed. The
aligned plan requires agreement at every cell boundary. The other
plan must reach agreement at the end. Both use explicit ECI on a
single Model 2 symbol. A shift is a first departure through the next
full return. There is no limit on the lead of either reader.

Use the [normalization](NATIVE_TRANSFER.md) at middle widths.
Formal costs price native runs at these widths before padding,
ignoring capacity and count overflow. Actual symbols below are
checked separately. The optimization varies the input of a given
length. It does not estimate savings on arbitrary user text.
Historical priority is unverified.

## Exact law and physical limits

Let P be the minimum aligned price and M the competing price.
For a length n ≥ 83 take r to be the remainder of n on division by
12. Read the constants b and d below. Among inputs with a shift,

    maximum saving P − M = 25n − b
    least P at that saving = 43n − d
    least M at that saving = 18n + b − d.

Here d measures an aligned bit difference, separate from the repeated
mode count in the [strict study](NATIVE_STRICT_LEVELS.md). The
last four columns give the **greatest length in each class** where
both symbols can fit by version 26 and attain this formal saving.

| r | b | d | L | M | Q | H |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1,988 | 904 | 264 | 216 | 156 | 120 |
| 1 | 1,983 | 878 | 265 | 217 | 157 | 121 |
| 2 | 1,982 | 852 | 266 | 206 | 158 | 122 |
| 3 | 1,973 | 882 | 267 | 207 | 159 | 123 |
| 4 | 1,968 | 856 | 268 | 208 | 160 | 124 |
| 5 | 1,967 | 830 | 269 | 209 | 149 | 125 |
| 6 | 1,980 | 860 | 270 | 210 | 150 | 126 |
| 7 | 1,979 | 834 | 271 | 211 | 151 | 127 |
| 8 | 1,992 | 808 | 272 | 212 | 152 | 128 |
| 9 | 1,999 | 860 | 273 | 213 | 153 | 129 |
| 10 | 2,012 | 834 | 274 | 214 | 154 | 130 |
| 11 | 2,001 | 930 | 275 | 215 | 155 | 131 |

The [sharp linear bound](NATIVE_GAIN.md) of 25n − 1,967 is attained
at precisely **n = 89 + 12j** for integers j ≥ 0 at formal prices.
For real middle-width examples in this class the last lengths are
269, 209, 149 and 125 at L, M, Q and H respectively. By contrast,
the unadjusted linear bound overestimates the saving by 45 bits
at n congruent to 10 modulo 12, beginning at 94.

The four preceding lengths have the following exact formal prices.
A negative saving means that requiring a shift costs extra bits.
An encoder allowed to stay aligned can of course save zero.

| n | Maximum saving with a shift | Least P at that saving | M |
|---:|---:|---:|---:|
| 79 | −76 | 2,385 | 2,461 |
| 80 | −38 | 2,454 | 2,492 |
| 81 | −8 | 2,519 | 2,527 |
| 82 | 22 | 2,566 | 2,544 |

The linear bound rules out any positive saving through 78 cells.
Thus **82 is the first possible middle-width bit saving**. The
[12-L → 11-L input](NATIVE_SHORT.md) with prices 2,596 and 2,574
also attains the 22-bit maximum. Its aligned price is higher than
the least P in the table, which lets it cross a version boundary.

## Proof

Minimize the pair (B, P − 43n) in lexicographic order, where
B = 25n + M − P. Every target B above is below 2,074. A competitor
beating the pair must therefore have all its shifts below 2,074
by [superadditivity and positivity](NATIVE_GAIN.md). The same
unrestricted search confines each such shift to lead three.
The [lead-three cover](NATIVE_OPEN_LENGTH.md) captures all paths
below 2,444 in 5,826 residuals. Ordinary cells before and after each
shift are handled by the five classes of the length proof.

The [driver](native_saving_period.py) retains the normalized row
of aligned costs, the competing previous segment label and a bit
indicating whether the path shifted. Each transition adding x to P
and y to M has weight (25 + y − x, x − 43). Lift the graph by a
counter modulo twelve. The driver finds a potential for the pair
on each reachable vertex and checks **580,386 inequalities**.
The source pair is zero. For every edge, the pair at its target is
at most the pair at its source plus the edge weight. By induction
the terminal pair lower-bounds the cost of every path to it.
Minimizing over terminals at each remainder gives (b, −d).

For attainment, an exact-length dynamic program retains the least
pair per vertex at each length through 106 and reconstructs paths.
It verifies the four exceptional values and meets the bounds from
83 through 106. In each of the twelve paths of length 95 through
106 it identifies a twelve-edge interval returning to the identical
full state. Its price increments are 516 aligned and 216 competing,
so its weight is exactly (0, 0). Repeating that interval preserves
the pair and accounts for every greater length. This step proves the
recurrence for arbitrary lengths without assuming it from a finite
sample.

For a capacity C at version 26, equality requires 43n − d ≤ C.
Take the largest integer in the indicated residue satisfying that
inequality. At each of these 48 endpoints the driver constructs the
input by repeating its interval. It independently optimizes the
fixed input at all three count widths, checks the actual minimum
versions and bitstreams and decodes the two images. A count-field
limit could only increase the formal lower bound on aligned cost.
All displayed physical examples fit. The two pinned readers and four
additional builds recover the exact text. The four C++ readers also
recover the exact bytes. The two Java controls replace U+00B7 with
U+30FB on these examples.

## Replay

With the [pinned setup](CORE_ORDER.md#replay), first verify the
[gain cutoff](NATIVE_GAIN.md) and [residual cover](NATIVE_OPEN_LENGTH.md).
Then run

    PYTHONPATH=.deps:. python3 -B native_saving_period.py
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --period
    PYTHONPATH=.deps:. python3 -B -m unittest test_native_saving_period

## An independent finite proof of the period

The [second verifier](native_saving_period_audit.py) uses the same
local reading table and 5,826 allowed residuals. It reconstructs each
residual as an unfinished UTF-8 prefix and an ordered tuple of scalars.
For each raw word and native mode it recovers all aligned assignments
from local transitions that leave no prefix and return exactly the
word's character. Carry the intersection of these sets on the current
aligned segment. Extend while it is nonempty, otherwise start a new
segment. A longest legal prefix is optimal. Removing that prefix
from any competing segmentation leaves a valid segmentation of the
remainder with at least one segment removed. The mode fixes the
header price within each run. The competing state carries the last
assignment, with the previous mode already known from the aligned set.
A bit records whether a shift occurred. This gives 17,006 priced states,
48,342 edges and eight accepting states.

Each edge adds its change to the pair (B, P − 43n). At fixed length,
lexicographic minimization first maximizes the saving, then minimizes
aligned bits. Synchronous relaxation backward from all accepting states
gives a suffix potential in 92 rounds. The verifier checks the edge
inequalities and accepting values directly. Their first coordinates
make the potential a lower bound on the remaining B score even when
individual edges are negative.

Calculate the exact-length forward layers, keeping the least pair at
each state. Discard states with no accepting continuation, and entries
where B plus the suffix bound reaches 2,074. No cheaper complete path
can be lost. Through length 78 there are no accepting entries. At
lengths 85 and 97 **all 1,054 surviving entries coincide**. The update
does not depend on length, so every subsequent layer repeats after
twelve steps. Direct inspection at 83, 84, 95 and 96 extends the
terminal formula to length 83. The separate prices at 79–82 and the
48 last attainable lengths match the first calculation. Verify the
latter by enumerating all lengths through the payload limit.

The [gain certificate](NATIVE_GAIN.md) confines every shift with
B below 2,074 to lead three. The [residual cut](native_length_cut.py)
retains all such shifts at that lead. Both statements extend to
a complete plan of score below 2,074 since B is superadditive over
pieces at shift boundaries and nonnegative on every piece.

A separate calculation on the retained graph raises the strict
cutoff to 2,110. At this cutoff the full layers agree at 85 and
97 on 1,756 entries. Removing the middle dot leaves affordable
accepting paths at exactly lengths 75–85. The entire affordable
layer at 86 is empty and cannot recover. Extending those higher
cutoff conclusions to unrestricted lead needs coverage through
2,110 or another independent argument.

For lengths 79–81 the formal savings are −76, −38 and −8 bits
when a shift is required. If an aligned competitor is allowed,
the best savings there are zero. The infinite repetition treats
both prices formally, without capacity or count-field overflow.
For actual widths 10–26 the payload bound gives fewer than 1,024
cells, safely inside the native count field. After generating
the endpoint table, run

    PYTHONPATH=.deps:. python3 -B native_saving_period_audit.py
