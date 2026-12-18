# A sharp bound on the bits saved by shifting the reader boundaries

[Full verification](out/replay-native-gain.txt) · [Small verification](out/replay-native-gain-pilot.txt) · [Length and price bounds](NATIVE_FRONTIER_COUNTS.md)

For an input of n cells with at least one shift, the greatest
possible saving at middle widths is bounded above by **25n − 1,967
bits**. At 89 cells this gives 258 bits, and an input attains that
saving. No assumption about the maximum lead is needed. The constant
is sharp for this inequality. The [length formula](NATIVE_SAVING_PERIOD.md) identifies every
length attaining equality. Historical priority is unverified.

Use the [declared native comparison](NATIVE_CARRY.md) on the 13,977
aligned native cells. Each comparison fixes Unicode text, raw C++
bytes and correction level. In a shift of n cells, let X be the
minimum aligned price at middle widths, and Y the competing price
at the same widths. Ignore count overflow in formal repricing.
Define

    B = 25n + Y − X.

The [twelve-cell loop](NATIVE_DOT.md) adds 516 aligned and 216
competing bits at middle widths. Thus it leaves B unchanged. A
[separate 89-cell route](native_gain_witness.txt) has X = 2,997,
Y = 2,739 and B = 1,967. The two prices give 13-L and 12-L.
The [driver](native_gain.py) checks the raw cells, the lead-three
walk and both optimal prices on this input.

## A strict cutoff of 2,074

At most 83 cells cost at most 43 × 83 aligned bits at middle widths.
That fits version 26 at every level. The [narrow test](NATIVE_FAST.md)
excludes any shifted improvement fitting versions 1–9. Consequently
a shorter version saving than the [known first examples](NATIVE_SHORT.md)
requires a strict improvement in middle-width price.

A shift has at least [67 cells](NATIVE_MINIMUM.md), so these lengths
allow only one shift. Competing declarations on 15 at the opening
and 26 at the closing cannot merge with neighboring aligned pieces.
Pricing the aligned pieces separately can only overestimate X for
the whole text. The shift itself must therefore save bits. Its two
prices have the same parity after [native normalization](NATIVE_RESIDUE.md),
so it saves at least two bits. The driver tests every shift with

    B < 2,074 = 25 × 83 − 1.

The [full search](out/replay-native-gain.txt) proved that all such
shifts stay at completed lead at most three. The earlier
[lead-three proof](NATIVE_SHORT.md) therefore gives the least lengths
without a lead restriction. For a smaller strict cutoff C the tested
shift length through which this reasoning applies is floor((C+1)/25).

| Level | Achieved length | Strict cutoff sufficient for minimality |
|---|---:|---:|
| L | 82 | 2,024 |
| M | 84 | 2,074 |
| Q | 83 | 2,049 |
| H | 84 | 2,074 |

## Keeping the previous potentials

Let r count aligned segments and k count aligned Kanji segments.
The wide aligned price is X + 2r, with X = 13n + 30r − 4k. For
the [earlier score](NATIVE_CARRY.md) D = 5Y − 2(X + 2r),

    5B = D + 86(n − r) + 12k.

The extra term is zero on the Hanzi opener. When appending or
prepending one cell, it increases by 86 if the aligned boundary
merges and otherwise by 12 on Kanji or zero on Hanzi. Hence the
old integer potentials still yield nonnegative increments in both
directions. The extra term is superadditive at a join. Joining
compatible Hanzi boundaries adds 86, joining Kanji adds 74, and
all other joins add zero. If J denotes the rebate on joining two
independently priced pieces, this can only decrease J in the new
scaled score. The checker verifies the 3,192 increments directly
and checks all 3,136 nonempty label pairs. Prices use 4,440 units
per point of B.

Use the [flag-dependent moving cut](NATIVE_FLAG.md) with the
[new weights](native_gain_weights.txt), divisor 52,800 and clip
255. Starting at the earlier wide-to-middle weights, sample one
quarter of labels in the last 27 units at a 565 and 855 split.
Adjust each scalar or prefix by up to 33 units, matching both flag
values of that scalar or all four flag pairs of that prefix.
Minimize the difference between the two mean adjustments under
the reverse inequalities. Shrink the correction by a factor of
0.99999 and round, repairing tight inequalities by small integer
changes to the numerators. The verifier checks 515,810 flag cases
and 18,069 exact inequalities. Discovery requires no trust in a
floating-point solution.

## Testing coverage and the floor

For a cut with residual q, flags f, prefix label j and first suffix
label s, use the previous L and H offsets. The exact joined price
is the sum of the reduced forward and reverse prices plus

    C(j,s,f) = L(j,f) − J(j,s) − H(s,f) ≥ 0.

The lower bound follows from the old join test and the decrease
in J. For each possible prefix index and queue head, take all
locally possible next cells. Resolve each as the first cell of
a suffix by trying every following boundary label including empty.
This includes every possible first suffix label s. Compute the
minimum C over these choices for each j and f. The empty terminal
may use lower bound zero.

The [C++ checker](native_carry.cpp) adds this minimum only in the
forward window test. At a first missed prefix, its forward price
plus this correction reaches the adjusted threshold. The actual
correction is at least as large. Therefore the remaining suffix
must be below the adjusted reverse threshold on every cheap shift.
The reverse price test and its monotonicity are unchanged. Apply
the [history proof](NATIVE_COVER.md), marking either half as soon
as any lead exceeds three. All long fingerprint matches fail
verification. Short matches check the exact join, including the
history bits. No transition is pruned merely for a large lead.

Independently of the history flags, the lesser of the cutoff and
the smallest exact joined score lower-bounds B for **all** shifts.
Every actual shift below the cutoff yields a tested join with no
greater score since both retained prices can only be cheaper.
The search visited 282,756,872 forward and 278,383,099 reverse
labels. The largest leads visited were 12 and 11. No long reverse
residual matched any of the 344,766,889 distinct forward fingerprints.
Among 547 short comparisons, all 266 below the cutoff passed both
history tests. The minimum was 8,733,480 units, exactly 4,440 × 1,967.
The 89-cell example certifies sharpness. The bound then also holds for a whole plan with
one or more shifts by separate pricing and nonnegative aligned
contributions.

## Controls and replay

With the [pinned dependencies](CORE_ORDER.md#replay) and C++17, the
first command checks 9,330 short label strings in both directions,
the possible first suffix labels and all 90 cuts of the example.
The second tests a smaller strict cutoff. It stores 276,807
forward and 421,926 reverse labels with zero cheap joins.

    PYTHONPATH=.deps:. python3 -B test_native_gain.py
    PYTHONPATH=.deps:. python3 -B native_gain.py 1455 550

The full test requires substantially more time and memory.

    PYTHONPATH=.deps:. python3 -B native_gain.py 2074 825
