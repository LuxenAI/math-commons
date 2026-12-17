# Moving the cut between two QR searches

The [unrestricted carry proof](NATIVE_CARRY.md) uses one constant
threshold on each side of a reader shift. We can reduce both searches
by moving the split according to the actual queue of characters. The
cut can move in either direction. Only the reverse search needs an
extra monotonicity test.

At a small benchmark with thresholds 435 and 525, the original search
stores 986,664 forward labels and 518,153 reverse labels. The new cut
stores **329,990** and **49,479** at the same combined price, about
75% fewer. The number of distinct crossing fingerprints drops from
1,212,942 to 357,911. Both methods certify the same bound.

## The search invariant

Use the [same 13,977 aligned cells](NATIVE_CARRY.md) and the same
declared two-reader contract. Let X be the optimal aligned price
at wide widths. For a shift let Y be the competing price at middle
or wide widths. As before, F and G are the adjusted prices of a
prefix and its complementary suffix. Each is nondecreasing when
extending its own side. At the same cut they satisfy

    F + G ≤ bY − aX.

Here (a,b) is (1,776,4,440) for middle Y and (1,903,4,671) for wide
Y. Let q be the complete residual consisting of the pending UTF-8
prefix and the ordered queue of completed characters. Choose an
integer adjustment B(q). For base thresholds L and R in these same
scaled units, store

    F < L + B(q)    in the forward search
    G < R − B(q)    in the reverse search.

Require that each forward transition from q to r satisfies

    B(r) − B(q) ≤ G(q) − G(r)

for every compatible continuation. Consequently G + B cannot decrease
when extending a suffix backward. No analogous assumption on F − B
is needed. Both searches still use the original nonnegative edge
costs in their priority queues.

Suppose some shift had bY − aX below L + R. The forward search
includes the opening label. Its completed table contains no terminal
label. Follow the hypothetical shift to the first label for which
the table lacks a price at most the actual prefix price. The
preceding label has such a price. Extending it along the actual
edge would have supplied a price at most the actual one unless
the edge crossed the forward threshold. The [lookaheads](NATIVE_CARRY.md)
cannot reject an edge on a complete shift. Thus the search recorded
the crossing residual q, and the actual prefix satisfies F ≥ L + B(q).
The join inequality gives G + B(q) < R. By monotonicity every shorter
suffix passes the reverse test too. Reverse search therefore finds
the same residual, contradicting the disjoint fingerprint check.

## Pricing overlaps on short queues

The disjointness test can find two halves of an expensive shift
at the same residual. With `--joins`, keep the disjoint fingerprint
test for queues of length four or more. For shorter queues store
the exact prefix, three scalar slots, and both carried flags. The
9-bit prefix, three 16-bit fields and two flags fit in 59 bits.
Missing scalars use zero. Every actual scalar is nonzero, so the
key determines the length as well.

For each such key and forward boundary label k keep the least
crossing F. At a reverse visit with the same key and suffix label
s, check every retained k. Using the [carry notation](NATIVE_CARRY.md)
write A(k,i,o) for its forward boundary price, H(s,i,o) for
the suffix allowance and J(k,s) for the join rebate. The exact
joined score is

    F + G + A(k,i,o) − H(s,i,o) − J(k,s).

Indeed the pending prefix and queue contributions cancel because
the key includes both flags. The [checker](native_bias.py) also
verifies the identity used to recover each rebate from the
transition matrix. Extending k by s costs exactly the isolated
price of s less J(k,s). The empty suffix has rebate zero.

The search requires the joined score to be at least L + R.
At the first missing label in a putative cheaper shift the retained
F is at most its actual value. The same holds for G at the matching
reverse label. Neither replacement changes the correction term.
Hence this test also rules out a cheaper shift. A bit filter skips
comparisons only if no forward crossing could have inserted the
same residual. Only short crossings use these label comparisons.
Long queues still require an empty intersection, so a short
queue is never assumed.

## Constructing the adjustment

Each file of [middle](native_bias.txt) or [wide](native_bias_wide.txt)
weights starts with a positive divisor d, followed by pairs of signed
indices and integer weights. Negative indices give prefix weights P,
and positive indices give scalar weights V. Missing weights are zero.
For prefix p and queue Q form

    T(p,Q) = P(p) + sum of V(c) for c in Q.
    B(p,Q) = clamp(floor(T(p,Q) / d), −100b, 100b).

Floor once after summing. A forward step changes prefix p to r,
consumes c and appends x and y. Missing scalars and empty-queue matches
contribute zero. The change in T is

    P(r) − P(p) + V(x) + V(y) − V(c).

The [checker](native_bias.py) bounds it by d times the least reverse
increment over all 57 possible suffix labels. It uses all 128,960
retained local rules with every allowed pair of reader flags, including
the matched-character update on an empty queue. This gives 515,810
checks each covering 57 labels. The increments are nonnegative
integers. Flooring preserves the bound because the right side before
flooring is an integer number of price units. Clipping to the same
interval at both ends preserves it too. The bounded adjustment lets
the [compiled checker](native_carry.cpp) allocate integer buckets
even though the reader lead has no imposed cap.

For discovery, measure the prefix and scalar frequencies among
states in the last 35 price units on each side of a smaller search,
before adjusting the split. Use base thresholds 435 and 525 for
middle Y, 445 and 535 for wide Y. For each side normalize by its
number of sampled labels. A linear program minimizes the forward
mean of T minus its reverse mean, subject to the transition inequalities
and per-entry bounds of ±40b in normalized units. Recover rational
coefficients and verify with integer arithmetic. The samples and
optimizer are unnecessary for replay.

## Exact score thresholds

By default the driver rounds the requested score up to a multiple of
5 for middle Y or 27 for wide Y. The `--exact` option retains the
requested integer score. Write m for 5 or 27, b for 4,440 or 4,671,
and S for the requested score. Set

    L = b · left
    R = (b/m) · S − L.

The ratio b/m is 888 or 173, so both thresholds are integers.
When S is between two multiples of m the [checker](native_bias.py)
subtracts the excess from the reverse threshold and the comparison
at short joins. The activation of this option leaves the proof
unchanged. The [threshold audit](native_units_audit.py) checks
every remainder and runs a separate Python heap search using the
full residuals in each band.

    PYTHONPATH=.deps:. python3 -B native_units_audit.py
    PYTHONPATH=.deps:. python3 -B native_bias.py --joins --exact --target 4798 --left 435
    PYTHONPATH=.deps:. python3 -B native_bias.py --wide --exact --target 26446 --left 445

## Replay

Use the [pinned setup](CORE_ORDER.md#replay) and C++17. The smaller
controls are

    PYTHONPATH=.deps:. python3 -B native_bias_audit.py
    PYTHONPATH=.deps:. python3 -B native_bias.py --target 4800 --left 435
    PYTHONPATH=.deps:. python3 -B native_bias.py --wide --target 26460 --left 445
    PYTHONPATH=.deps:. python3 -B native_bias.py --joins --target 4800 --left 435

The [audit](native_bias_audit.py) compares both moving cuts to a
Python heap search with a full set of crossing residuals. The
left argument sets L/b. The other threshold uses
the remainder. The undivided score bounds are printed only if the
cut and all other checks succeed. For a version saving the competing
route must include a shift. Both endpoints prevent merges with aligned
stretches or other shifts. The aligned pieces have nonnegative score.
Thus the shift bound extends to the full competing symbol as in the
[carry proof](NATIVE_CARRY.md).
