# Certifying a set of QR queues with one history bit

Given a proposed set S of queues and unfinished UTF-8 prefixes, the
[checker](native_cover.py) can certify that **every** sufficiently cheap
shift visits only S. It holds one large search window in memory at a
time. The position of the [moving cut](NATIVE_BIAS.md) can depend on
the queue, and the adjusted prefix price can decrease across an edge.

Use the [declared two-reader model](NATIVE_CARRY.md) on the same 13,977
aligned native cells, fixing text, raw C++ bytes and correction level.
A shift first departs from alignment, then ends on the first full return.
For the isolated shift use minimum wide aligned price X. For competing
price Y use the middle or wide count widths. The score is 5Y − 2X or
27Y − 11X respectively. Compare unpadded prices, ignoring count overflow
under formal repricing. The cutoff below is always strict.

## Propose a set, then test both histories

The [candidate](native_cover.txt) has 629 residuals suggested by
the [three-character search](NATIVE_CUT.md). Each integer packs
the UTF-8 prefix index and up to three queued Unicode scalars as

    (prefix << 48) + c₁ + (c₂ << 16) + (c₃ << 32).

Missing slots are zero. Every actual scalar is nonzero. Correctness
does not depend on the source of these candidates. In particular the
[unrestricted search](native_carry.cpp) retains transitions leaving S.

Mark each forward label if the path since the opener has visited any
residual outside S, including the current one. Mark a reverse label by
the same rule starting at the terminal. Initialize each root from its
own membership. A new mark is the old mark OR nonmembership of the new
residual. Keep the least price separately for each mark. The extra flag
uses bit 31 of the stored tag and bit 6 of the crossing label. All
residuals outside S have only the marked form. Only labels in S can
require a second stored price.

Use the exact short joins and long disjointness checks from the
[moving cut](NATIVE_BIAS.md). A short crossing keeps the least prefix
price per residual, carried flags, prefix boundary label and history
bit. At the same residual and flags, combine with each compatible
reverse label. **Every join below the cutoff must have two unmarked
histories.** A long fingerprint match fails verification. Collisions
can only make the check more conservative.

## Why no backward reconstruction is needed

Consider a complete shift cheaper than the cutoff. Use the scaled
thresholds L and R and adjusted prices F and G of the moving cut.
At a common residual q, F + G is at most the exact scaled score and
the join correction depends only on q, the carried flags and both
boundary labels.

Follow the actual forward history to the first augmented label for
which no stored price is at most the actual prefix price. The opener
is stored and no terminal prefix is stored. From the preceding label,
extending its stored price along the actual edge produces the correct
mark and costs no more than the actual prefix. The lookahead accepts
that edge because it lies on a complete shift. Thus this edge was
recorded as a crossing, and its actual F is at least L + B(q), where
B is the split adjustment. No monotonicity of F − B was needed.

At that position G + B(q) must be less than R. Its monotonicity
when extending backward implies that every shorter suffix also passes
the reverse test. Induction from the terminal now gives a stored
reverse price no higher than the actual one with the **same history
mark**. The exact joined score is no higher than the original because
both replacements preserve the join correction. Long matches were
excluded. Therefore both histories are unmarked. Their union covers
the original shift, proving that every position on it belongs to S.

## Exact queues and prices inside S

Build all transitions within S and price them with the [normalized
aligned row](NATIVE_RESIDUE.md). This gives 1,398 states and 3,310
edges. Compute shortest distances from the opener and to the terminal.
The edge inequalities give lower bounds. Relaxing prices from real
endpoints along real edges proves attainment of finite distances.
For each residual, minimize the sum of both distances and the isolated
opening cost over its priced states. Once the coverage test passes,
the residuals with cost below the cutoff are exactly those on cheap
shifts, including all ties.

The single-shift floor is at least the smaller of the cutoff and the
minimum in S. If that minimum is below the cutoff it is the sharp
formal floor. The bound adds over distinct shifts as in the
[carry proof](NATIVE_CARRY.md). A strict improvement of a table entry
must fit the chosen score budget before any sharpness claim can
transfer to complete symbols.

## Controls

Use the [pinned setup](CORE_ORDER.md#replay) and C++17.

    PYTHONPATH=.deps:. python3 -B native_cover.py --target 4799 --left 435
    PYTHONPATH=.deps:. python3 -B native_cover.py --wide --target 26446 --left 445
    PYTHONPATH=.deps:. python3 -B native_cover_audit.py

The first two controls have unrestricted lead. They reach leads
eight and seven respectively and certify no shifts below their
small cutoffs. The first stores 329,996 forward labels, six more
than the same split without the history flag.

The [last control](native_cover_audit.py) deliberately restricts the
test graph to the 629 residuals. At score 7,263 there are 89 attained
residuals in that graph. With strict cutoff 7,264 both cheaper cut
joins have unmarked histories. Keeping the graph fixed and removing
·← from S detects a marked prefix. Removing prefix index 32 with
empty queue detects a marked suffix. This pilot tests both directions
of the history logic. Its 7,264 cutoff applies only to the test graph.
