# A strict QR cut using twelve predecessor steps

Use the [strict native comparison](NATIVE_STRICT_GRID.md) over 13,976
cells, excluding the middle dot. Each comparison fixes Unicode text,
C++ bytes and correction level in a single Model 2 symbol. Both plans
declare their character sets. Completed lead is unrestricted.

For a shift count repeated-mode adjacencies d, declarations e including
the first, assignment changes within a mode t and those changes in
Hanzi h. The charge is

    W = 91d + 301e + 401t + 100h.

Use the [previous potentials](NATIVE_STRICT.md) with the wide adjacency
cost C(i,j) in units of 1/100 of W and the opener offset 30,973.
Write q for the queue and unfinished UTF-8 prefix at a cut, i for the
last prefix label and j for the first suffix label. The old reduced
prices F and G and the join correction satisfy

    D(i,j) = L(i) + C(i,j) − H(j) ≥ 0
    F + G + D(i,j) = 100 W − 30,973 + n − 1.

The n−1 term is one extra integer unit for each cell after the opener.
For an empty suffix use j = 0, C(i,0) = H(0) = 0. If a rule with
label i takes p to q, let A(p,i,q,j) be its reverse increment. In
terms of the old scalar and prefix sum Z,

    A = C(i,j) + 1 + Z(p) − Z(q) + H(i) − H(j).

The driver verifies that all forward and reverse increments are
nonnegative.

## A shift of the cut that can depend on the suffix label

Let U(q) be the sum of the [new integer weights](native_strict_move.txt)
on the queued scalars and the negated prefix index. Index zero
contributes zero. Divide by 100,000, floor once and clip to ±365,000
to obtain b₀(q). The [driver](native_strict_move.py) verifies

    U(q) − U(p) ≤ 100,000 A(p,i,q,j)

on all 128,358 retained rules for all 38 suffix labels. It suffices
to use the least A over j for each rule. Unchanged queue positions
cancel. Since A is nonnegative and integral, flooring and clipping
preserve b₀(q) ≤ A + b₀(p).

Choose [3,850 marked scalars](native_strict_markers.txt). At least
two marked positions trigger extra work. Set b₀(q,j) = b₀(q).
For d from 1 through 12 keep b₀(q) whenever the queue has fewer than
two marked positions or reaches the temporary array size. Otherwise
set

    b_d(q,j) = min(365,000, min over p → q on i of A(p,i,q,j) + b_{d−1}(p,i)).

If there is no predecessor, retain the upper cap. At the first
depth every candidate is at least b₀(q). Induction shows the values
are nondecreasing in depth. For updated states the minimum over
predecessors now gives

    b_d(q,j) ≤ A(p,i,q,j) + b_d(p,i).

For states keeping b₀ the same inequality follows from the initial
bound. Thus G + b₁₂ cannot decrease on reverse extension. The
[implementation](native_strict_move.hpp) compares the adjustment to
a threshold by testing predecessors recursively, with the same
meaning as evaluating the entire minimum. At a terminal state or
opener the queue has fewer than two marked positions. The main
search checks its storage limits, never discarding a state for
reaching an assumed lead bound.

## Why the crossing test works

For thresholds l and r in scaled units store reverse labels while
G + b₁₂(q,j) < r. Keep forward labels while

    F + min over next labels j of (D(i,j) − b₁₂(q,j)) < l.

Use every label allowed by the next local rule. When the list is
empty, use −b₀(q), a lower bound for an empty terminal suffix and
irrelevant on a dead end. The forward test is allowed to decrease
across an edge.

Suppose a shift has adjusted total below l + r. The opener is
stored and the forward search checks that no terminal is stored.
Along the actual path find the first forward label lacking a stored
price at most its actual price. The preceding retained price can
take the actual step at no greater cost. The viability filter passes
because this step lies on a complete route. This crossing therefore
records the residual fingerprint. At that position even the minimum
in the forward test reaches the threshold, so the same holds with
the true j. Subtraction forces G + b₁₂(q,j) below r. Every shorter
suffix meets the reverse test by monotonicity. Extending from the
terminal reaches the same residual in reverse, contradicting
disjointness. A hash collision can only reject verification.

The largest capacity permits at most 1,819 cells. For unscaled
thresholds a and b the resulting integer bound is

    W ≥ a + b + ceil((30,973 − 1,818)/100) = a + b + 292.

## Weight discovery and controls

In a static pilot with the forward join correction, sample one
quarter of labels by hash within 300 units of thresholds 5,900 and
7,130. Minimize the mean forward adjustment minus the mean reverse
adjustment under the reverse inequalities, allowing each scalar or
prefix weight to change by up to 680 unscaled units. Shrink the
correction by 0.9999, round and repair the remaining inequalities
with small integer changes. In a subsequent pilot at 5,550 and
8,050 count each scalar in similar samples. A scalar is marked when
the natural logarithm of the ratio (forward count + 1) / (reverse
count + 1) is below −0.5, excluding ±. Any marking works in the
proof. Only the verified inequalities matter for the weights.

Use the [pinned dependencies](CORE_ORDER.md#replay) and C++17.
The [independent control](native_strict_move_audit.py) uses direct
integer recurrence values, ordinary Python tuples and a heap to
check a smaller cut. The second command stores 90,454 forward and
71,850 reverse labels. It checks 124,184 distinct crossing
fingerprints.

    PYTHONPATH=.deps:. python3 -B native_strict_move_audit.py
    PYTHONPATH=.deps:. python3 -B native_strict_move.py 4650 7900

The [full replay](out/replay-native-strict-move.txt) at 6,950 and
10,830 proves **W ≥ 18,072**. It checked 48,599,226 forward labels,
49,416,433 reverse labels and 71,942,252 distinct crossing
fingerprints. This excludes four more six-version reductions,
including 40-Q → 34-Q by one bit.

    PYTHONPATH=.deps:. python3 -B native_strict_move.py 6950 10830
