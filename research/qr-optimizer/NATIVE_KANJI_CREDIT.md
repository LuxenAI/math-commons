# A lower bound that pays for each aligned Kanji run

Use the [two-reader comparison](NATIVE_FRONTIER_COUNTS.md) with explicit
ECI on the same 13,977 eligible native cells. Each comparison fixes
Unicode, C++ raw bytes and correction level within one Model 2 symbol.
All prices precede padding. Ignore count overflow for formal repricing.
Use the [normalization](NATIVE_TRANSFER.md) at middle and wide widths.

Let n be the number of cells, P the minimum aligned price at middle
widths, M the competing price at those widths and k the number of
aligned Kanji runs. Put

    B = 25n + M − P
    C = B − 14k
    W = 4,440 C + 5n.

The [integer search](native_kanji_credit.py) proves W ≥ 4,440 × 1,473
for any shift and any reader lead. A shift runs from first departure
to first full return. The same lower bound holds for any plan that
contains a shift. Competing declarations cannot merge at the ends of
shifts. Aligned pricing can merge pieces and the number of Kanji
runs is subadditive. Thus W is superadditive. On an aligned interval
B is at least 25 per cell and k at most one per cell.

For n ≤ 887 the correction 5n is strictly below 4,440, so C ≥ 1,473
by integrality. In particular, an input with a shift must satisfy

    M ≥ P − 25n + 14k + 1,473.

## A direct calculation under a character limit

At aligned version v ≥ 28, set x one bit above the capacity of v − 1.
Use competing budget y and at most N ≤ 887 cells. A strict improvement
on the [three-character frontier](NATIVE_FRONTIER.md) must include a
shift escaping lead three, so B ≥ 2,074 by the [gain proof](NATIVE_GAIN.md).
Let Z be the aligned wide price, r its segment count and d = n − r.
Then P = 43n − 30d − 4k and Z = 45n − 32d − 4k. Eliminating d and k
gives an identity

    112M + 2,709n − 105Z = 110B + 2C.

The right side is at least 110 × 2,074 + 2 × 1,473. For an odd n add 110
because B has the parity of n. To bound the left side from above take
M at most y rounded down to match n modulo two. Take Z at least x rounded
up to match n modulo four. It suffices to test n = N. Reducing n by one
loses 2,709 on the left while the two roundings can regain at most
112 + 3 × 105, and the parity correction can relax by only 110.

For 37-Q → 26-Q, 256 cells attain 6,032 bits, filling the destination.
To improve this, the budget would be 6,031, with the aligned price
at least 10,833. At N = 256 the two rounding tests give M ≤ 6,030
and Z ≥ 10,836. The left side is at most 231,084. The right side is
at least 231,086. That two-unit discrepancy proves the result at any
lead. The same test at 33-M → 23-M with 292 cells and a budget of
6,561 gives at most 230,888, so the 6,562-bit witness is optimal.

The [count checks](native_frontier_counts.py) can also test W directly
at fixed counts before admitting any integer tuple. At fixed n, P and k,
W increases with M. Thus the same elimination of competing segment and
declaration counts remains valid.

## Integer verification

Use the [same history test](NATIVE_GAIN.md) over the full trimmed
transition table. The [first certificate](native_kanji_credit.txt)
starts with three integers, the length charge 111,005, Kanji credit
62,160 and price scale 4,440. The remaining entries use the
[carry format](NATIVE_CARRY.md). The length charge includes five
extra integer units per cell. For a forward or reverse extension use
the middle price difference in scaled units, add the length charge,
and subtract the credit when the added cell starts a Kanji run.
At a join between Kanji labels, decrease the middle join rebate by
one credit. The other join rebates retain their previous formula.

The driver checks 9,324 forward and 18,069 reverse inequalities on the
317 update classes present after trimming. The minimum slack is three.
The [split adjustment](native_kanji_bias.txt) uses the same indices
as the [flag proof](NATIVE_FLAG.md), divisor 1,000,000 and clip 255 × 4,440.
The verifier checks 515,810 changes, with minimum integer slack 30.
It lowers each forward window by a lower bound on the next join
correction. Every retained price is exact. At a first missed prefix
the join argument places the actual suffix below its adjusted
threshold. Its shorter suffixes also fit. A complete shift below the
cutoff therefore requires a meeting. The [replay](out/replay-native-kanji-credit.txt)
visits 25,978,541 forward and 36,254,714 reverse labels. It reports
no long fingerprint matches and no short comparisons.
Any long match would stop verification.

The weights were found by starting from the wide-to-middle carry
potentials and increasing the Kanji credit subject to the forward
inequalities. Each of nine passes permitted a change of two unscaled
units per potential and inserted violated constraints until none
remained. The credit exceeded 14 units. Round it down to 14 and
allow five scaled units per step for rounding the potentials.
Normalize the opener to zero. For the split, adjust the previous
combined gain potentials by minimizing total absolute changes subject
to the new reverse inequalities. Shrink by 0.99999 before rounding.
All conclusions use integer checks alone. Historical priority is
unverified.

With the [pinned dependencies](CORE_ORDER.md#replay) and C++17 run

    PYTHONPATH=.deps:. python3 -B -m unittest test_native_kanji_credit
    PYTHONPATH=.deps:. python3 -B native_kanji_credit.py 539 934
