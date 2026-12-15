# The unique best mixed-mode cycle at lead two

Take the [mixed periodic model](MIXED_RATIO.md), now with C++ exactly
two scalars ahead at every word. Put A = (486,516,540) and
B = (212,216,220) in increasing count-width order. Every rate
satisfies **Yⱼ/Xᵢ ≥ Bⱼ/Aᵢ**. In particular the wide-width floor
is 11/27, even when Byte can spell a dot. Equality requires the
following sequence up to rotation and repetition.

    ·⊥·￥·＄·←·∩·℃

All cells use native Hanzi on 30 except ℃ on 28. The
[physical construction](PULSE.md) establishes this lead and
clears it after the last copy. This rate result characterizes the
recurring cells. Bounded endpoint costs disappear in the limit.

## Proof

Run `PYTHONPATH=.deps:. python3 -B lag_two.py`. The [checker](lag_two.py)
and [replay](out/replay-lag-two.txt) cover all nine width pairs.
As proved in [the mixed-mode bound](MIXED_RATIO.md), translation
by the lead preserves the positions of ·. With lead two there are
only three cases. Either no cell is a dot, all are dots, or dots
alternate with non-dots.

For each of the first two cases, restrict the mixed-mode state graph
to that occupancy. The checker verifies its integer potential after
subtracting one from every edge weight. Each nonempty period therefore
has strictly positive slack. This argument handles odd lengths too.

In the alternating case the non-dots form one orbit under translation
by two. If this orbit stays at a single character in a singleton
component of the character graph, both orbits consist of self-edges.
The [direct-copy check](native_ratio.py) in `recurrent` verifies that
the aligned optimizer can copy each mode and assignment, merging
assignment 27 into 3. Each header paired with its first cell has
strictly positive slack by direct substitution. Every added body
bit or declaration adds positive slack as well. The check includes
the case of a segment without a recurring header.

Otherwise take each non-dot edge in a nontrivial component as a
state. A state stores the JS and C++ characters, paired assignment,
mode, byte length and aligned assignment. Copy a shared Hanzi on 30
and an unshared Hanzi on 29. Each such 29 segment is isolated.
Apply the [narrow Byte saving](LAG_PERIOD.md) to it. Copy other
modes as in the mixed-mode proof. This gives a valid aligned plan
since there is exactly one dot between adjacent states.

Join u to v when the C++ character of u is the JS character of v.
There are 10,061 states and 58,111 joins. For each join enumerate
all 17 dot options. Charge the incoming dot and v, with their bodies,
declarations and headers. Take the minimum of Aᵢ y − Bⱼ x over
the 17 choices, where y is the paired charge and x is the charge
for the aligned copy. The relaxed cost can only decrease. Integer
potentials on the states verify every reduced cost is nonnegative.
Summing around the list gives the result.

Equality requires a closed walk of zero reduced cost, using a
minimizing dot on every join. Remove all positive edges. Repeatedly
remove edges at sources or sinks, which cannot occur on a closed
walk. For every width pair precisely six edges survive, forming
the single directed cycle ⊥ → ￥ → ＄ → ← → ∩ → ℃ → ⊥.
The checker finds a unique minimizing dot for each edge. The
[Hanzi equality proof](LAG_PERIOD.md) verifies the exact bytes
and proves the earlier optimizer cannot undercut the copy price
on this cycle. Thus the stated lower bound is attained.

The model excludes partial words at reader boundaries and changing
leads. The result makes no priority claim.
