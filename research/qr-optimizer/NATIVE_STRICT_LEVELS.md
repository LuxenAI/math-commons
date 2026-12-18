# The first strict grid reduction at each correction level

[Ten measured inputs](out/native-strict-levels.zip) · [All 26 price counts](out/native-strict-levels.csv) · [Recompute](out/replay-native-strict-levels.txt) · [Reverse audit](out/replay-native-strict-levels-audit.txt)

Let n count characters and d count adjacent pairs in the same native
mode. The following are the **smallest possible values of n + d**
for a reduction at each correction level. At each minimum the start,
destination and length are forced. The bits shown are for one input
at the lowest competing price among these winners.

| Level | Minimum n + d | Cells | Repeats | Versions | Aligned → shifted bits | Winning inputs at minimum |
|---|---:|---:|---:|---|---:|---:|
| L | 104 | 92 | 12 | 14 → 13 | 3,436 → 3,400 | 5,731,248 |
| M | 103 | 90 | 13 | 16 → 15 | 3,328 → 3,292 | 1,794,527,160 |
| Q | 101 | 87 | 14 | 19 → 18 | 3,177 → 3,171 | 29 |
| H | 103 | 89 | 14 | 22 → 21 | 3,259 → 3,223 | 455 |

The [strict model](NATIVE_STRICT.md) uses the 13,976 native cells
without U+00B7 in one QR Model 2 symbol with explicit ECI. Each input
is a Unicode string and a prescribed two-byte spelling of each character.
The aligned and shifted plans preserve this pair and the correction level.
Both readers must recover the text and C++ must also recover the bytes.
No maximum reader lead is assumed. These minima concern the sum n + d.
Minimizing [length alone](NATIVE_STRICT_LENGTH.md) is a separate question.
Historical priority is unverified.

At n + d ≤ 104 there are **1,801,702,146** distinct inputs that shrink
a grid. Each saves exactly one version at exactly one correction level.
At 16-M, 1,794,526,592 of the winners have a Kanji at both ends.
Their optimal shifted price is 3,318 bits, two below capacity. There
are 38 winning interiors for this case. Each permits independent choices
of any of 6,872 Kanji at each end. The other 568 M winners at the
minimum have Hanzi at both ends.

## Bounding every shift

A shift begins at first departure and ends at first full return.
The [101 bound](NATIVE_STRICT_SUM.md) implies there is only one shift
when the whole input satisfies n + d ≤ 104. Its first and last modes
are Hanzi, so its mode run count r is odd. Its own charge n + d = 2n − r
is therefore either 101 or 103. At most three exterior cells are possible.

The [unrestricted exclusion](NATIVE_SUM_GLOBAL.md) proves no such shift
reaches a lead of five. The [remaining search](native_strict_levels.cpp)
uses the [lead-four transitions](NATIVE_STRICT_SUM.md) in both directions.
Charge the opener one and every further step one plus a unit for a
repeated mode. Cut at the first prefix costing at least 43. It costs
43 or 44 and the remaining suffix costs at most 60, ignoring a possible
repeat at the seam. The prefix and suffix tables contain 32,019,776
and 43,725,350 labels respectively.

Match equal residuals and add one for equal modes across the cut.
For each of 38 affordable joins, allow the prefix up to 44 units and
the suffix up to 60. Also limit each to 103 minus the seam and the
cheapest opposite side. Follow every edge whose predecessor distance
fits after subtracting the edge charge. A larger remaining allowance
at the same label covers all smaller ones. Every prefix and suffix
on a qualifying path survives by induction from the cut.

The 97 recovered prefix labels and 287 suffix labels reduce to
[231 residuals](out/native-strict-levels.txt), each containing at most
two completed scalars. Consequently **even reaching three completed
characters of lead requires n + d ≥ 105** in this alphabet.

## Prices and distinct inputs

The [driver](native_strict_levels.py) restores the assignment and mode
and all valid transitions among these residuals. This gives 611 states
and 1,683 edges. It computes isolated minimum prices at each length
and charge. At the same time it verifies that shifted inputs cannot
fit 9-L even allowing three bits off each middle-width cell. Aligned
prices are at most 43 × 104 bits, which fit 26-H. The entire grid
comparison therefore uses middle widths.

For a separate counting pass, extend each fixed input prefix by its
next Unicode and byte pair. The letter determines the mode. Group all
choices for that letter, keeping the cheapest competing bit cost for
each reachable state and discarding only paths whose minimum remaining
charge would put them over 103. Two input prefixes having the same
map of states to costs and the same charge can use the same next step.
Add their multiplicities. Thus multiple declarations for the same input
cannot inflate the count. There are 7,471 length, charge and price
combinations. The counts of isolated inputs at 101 and 103 are
447,676,416 and 72,356,069,376.

Try every exterior mode pattern on the two sides. The shift forces
new declarations at both ends. An exterior run costs 13 bits per cell
plus 26 bits for Kanji or 30 for Hanzi. Multiply each exterior pattern
by 6,872 per Kanji and 7,104 per Hanzi. Use the [aligned formula](NATIVE_STRICT_TEN.md)
with δ equal to Hanzi runs minus Kanji runs. For a grid saving some
capacity must be at least the competing price and below the aligned
price. The driver checks all these inequalities, including the adjacent
capacities. The ten measured inputs give one cheapest example for
every resulting combination of level, length, repeats and δ. Each
example passes both pinned readers and the [six additional builds](out/replay-native-strict-levels-readers.txt).

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The third
command can also be run with `--replay` to start from the saved
231 residuals.

    PYTHONPATH=.deps:. python3 -B native_sum_global.py
    PYTHONPATH=.deps:. python3 -B native_strict_sum.py
    PYTHONPATH=.deps:. python3 -B native_strict_levels.py
    PYTHONPATH=.deps:. python3 -B native_winners_readers.py --levels
## Counting backward

A [second checker](native_strict_levels_audit.py) starts at agreement
and strips zero, one or two possible scalar outputs to recover each
predecessor in the same 231-residual cover. It uses the exact remaining
cell-plus-repeat charge to test whether a prefix can reach that
predecessor. For each fixed Unicode and byte suffix it keeps the cheapest
price at every possible residual and next assignment. Charging headers
and declarations at the right ends of their runs gives the same total
as charging them at the left ends.

Every qualifying input contains one shift. At most three exterior
cells fit. The audit finds no second opening cell in the first four
shift positions and no second closing cell in its last four positions.
Any two candidate shift intervals would overlap, and different starts
or ends would contradict one of these checks. An alternative reading
of the same interval has the same charge because each Unicode and byte
pair determines its native mode.

Generate each exterior independently outward from its Hanzi contact,
then join left and right. The [audit](out/replay-native-strict-levels-audit.txt)
matches all 26 rows and checks directly that the winning level sets do
not overlap. Thus the combined total counts **1,801,702,146 distinct
inputs**.

    PYTHONPATH=.deps:. python3 -B native_strict_levels_audit.py
