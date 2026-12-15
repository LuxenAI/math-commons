# Exact mixed-mode lower bounds at every positive even lead

In the [mixed periodic model](MIXED_RATIO.md), suppose the C++ reader
stays q = 2r scalar positions ahead. At the three count widths in
increasing order define

    A(r) = (485r + 1, 521r − 5, 543r − 3)
    B(r) = (187r + 25, 197r + 19, 199r + 21).

For every positive integer r and every pair of widths the sharp
bound is **Yⱼ/Xᵢ ≥ Bⱼ(r)/Aᵢ(r)**. In particular the exact wide
ratio is (199r + 21)/(543r − 3). Its limit gives the infimum
199/543. These are algebraic period prices with count overflow
relaxed. A complete QR also needs entry, exit and sufficient capacity.
The [lead-two symbols](PULSE_EXIT.md) include those costs.
Historical priority is unverified.

| Lead | Narrow aligned → paired | Middle | Wide |
|---:|---:|---:|---:|
| 2 | 486 → 212 | 516 → 216 | 540 → 220 |
| 4 | 971 → 399 | 1,037 → 413 | 1,083 → 419 |
| 6 | 1,456 → 586 | 1,558 → 610 | 1,626 → 618 |
| 12 | 2,911 → 1,147 | 3,121 → 1,201 | 3,255 → 1,215 |

## Why the first dot matters

Take six groups, each repeating ·x exactly r times. Let x run
through ⊥, ￥, ＄, ←, ∩, ℃ in that order. Use the
[Hanzi bytes](PULSE.md) except for the **second and subsequent dots**
of the last group. Those use Big5 A1 50 in Byte on assignment 28.

The first 10r + 1 cells form one Hanzi segment on 30. Change to
28 for ℃ and stay on 28, alternating Byte dots and Hanzi ℃.
C++ emits exactly the JS sequence rotated left by 2r. Compared with
the all-Big5 final group of [the limiting construction](MIXED_RATIO.md),
the change merges one dot with the preceding Hanzi segment and saves
one Byte header and three body bits. The cyclic paired price is

    13(10r + 2) + 24 + 2 HanziHeader
      + (r − 1)(29 + HanziHeader + ByteHeader).

This equals B(r). In the aligned optimizer there are 5r + 1 ordinary
pairs and r − 1 alternate pairs. The uniqueness checks in
[lag_period.py](lag_period.py) and [lag_even.py](lag_even.py) force
each word and assignment. The price is A(r). Thus the claimed
constant is attainable in the periodic model, including at r = 1.

## Lower bound

The [two-position calculation](LAG_TWO.md) handles r = 1. For r ≥ 2
use the two integer potentials from [the mixed proof](MIXED_RATIO.md)
with the new A(r) and B(r). Fix i and j. For each transition u → v
of that proof use its same aligned and paired costs x and y, dot
indicator D, class maximum height increment w, and ordinary pair
price aᵢ. Write

    Z = Bⱼ(r) aᵢ − 26 Aᵢ(r)
    W = 2(Aᵢ(r) y − Bⱼ(r) x) − Z (D(u) w(v) + D(v) w(u)).

Here Z is positive and affine in r. The actual height increments
cancel after weighting by neighboring dots. Replacing them by their
class maxima only increases the weighted sum. Therefore it suffices
to prove that W sums to a nonnegative number on every admissible
closed walk. The lag matters because some walks in the local graph
violate the required rotation.

### Mark a return to ⊥

Separate the unique assignment-28 Hanzi edge of height increment
five, ℃ → ⊥, into its own class. The other Hanzi edges on 28 have
increment at most three. Call a position marked if it uses this
special edge **and the preceding scalar is a dot**. All such positions
use the same graph state H, including the flag for a fresh narrow
Hanzi run. A marked position k necessarily has a dot just before
k + q, and ⊥ at k + q. Indices are cyclic.

The checker enumerates every recurrent edge out of ⊥. Just one
changes the character, the assignment-30 Hanzi edge ⊥ → ￥. If it
occurs at k + q, the state there is a fixed state L, again with
the correct narrow flag. Otherwise ⊥ stays unchanged. There are
six possible labels for such a neutral step, counting byte lengths.
Mark a possible neutral successor whenever one of these labels
occurs just after a dot on any non-dot character. Overcounting
these possibilities is safe.

### Two finite certificates suffice for all r ≥ 2

For each width pair the [checker](lag_even.py) finds a positive
integer C. It is the negative W cost at r = 2 of the two-step
return from H through a Big5 dot and back to H. At each marked
position add C to the incoming W. At each possible neutral
successor subtract C. Denote the adjusted weight by V(r).

The checker verifies the following on the full local state graph.

| Edge weight | Every closed walk | Every H to L to H walk |
|---|---:|---:|
| V(2) | ≥ 0 | ≥ 2C |
| Coefficient of r in V(r) | ≥ 0 | ≥ C |

For each row compute two integer potentials rooted at H and L.
For every edge check that potential increase is at most its weight.
This proves the first column by summation. Adding the potential
of L measured from H and the potential of H measured from L
gives the second column. The two checks imply both statements for
V(r) by adding r−2 times the slope. In particular an excursion
from H to L and back to H costs at least rC. No extrapolation
from a sample of lead values is needed.

### Remove the adjustment

Let M be the number of marks and U the number of possible neutral
successors. At most U marks have neutral successors because translation
by q is injective. Every remaining mark encounters L exactly q steps
later. Associate each such mark with the **first** subsequent L.
That L is at most 2r steps away. Since marks have a preceding dot
and are themselves non-dots, at most r of them can occupy the 2r
positions immediately before any one L.

If a period is shorter than q, repeat it enough times to make this
count on a longer cycle. All prices and counts scale together.
Distinct associated L occurrences lie in separate intervals from
one H visit to the next, because each is the first L after some
H. Intervals returning to H with an L cost at least rC, and all
other intervals cost at least zero. If no H occurs the whole cycle
already has nonnegative adjusted cost. Consequently

    Σ V(r) ≥ C (M − U)
    Σ W = Σ V(r) − C (M − U) ≥ 0.

This proves the result. The same lower bound applies when q = 2r + 1
and r ≥ 2. Indeed the pattern of dot-to-non-dot transitions has period
q, so any q consecutive positions contain at most floor(q/2) such
transitions. See the separate [odd-lead calculation](LAG_ODD.md).

## Reproduce

After [setup](README.md), run the two commands below. See the
[lead-two replay](out/replay-lag-two.txt) and the
[affine certificates and constructions](out/replay-lag-even.txt).
In addition to all eighteen graph checks for the affine formula,
the verifier decodes eleven explicit rotations through lead 200
and checks the aligned optimizer's rates at all three widths.

```sh
PYTHONPATH=.deps:. python3 -B lag_two.py
PYTHONPATH=.deps:. python3 -B lag_even.py
```
