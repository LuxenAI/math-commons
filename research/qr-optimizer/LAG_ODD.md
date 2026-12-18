# Sharp mixed-mode bounds at odd leads of three or more

Use the [mixed periodic model](MIXED_RATIO.md) with the
[all-mode extension](ALL_MODES.md). Allow printable ASCII, Numeric,
Alphanumeric and clean supplementary scalars in addition to the
original catalogue. Keep the declared ECI, individual word and actual
concatenation checks. Write q = 2r + 1 with
integer r ≥ 1. The C++ output stays exactly q scalar positions ahead
of the JS output. Let i and j range over the three count widths, in
order of increasing version. Define

    A(r) = (485r + 85, 521r + 73, 543r + 75)
    B(r) = (187r + 103, 197r + 97, 199r + 99).

The sharp lower bound on the paired to aligned rate Yⱼ/Xᵢ is
**Bⱼ(r)/Aᵢ(r)** with exactly two exceptions. At q = 3 the sharp
middle-to-narrow bound is **320/664** and the sharp wide-to-narrow
bound is **320/688**. These are recurring bit costs. Establishing
and clearing the lead in a physical symbol is a separate problem.
Historical priority is unverified.

| Lead | Narrow aligned → paired | Middle | Wide |
|---:|---:|---:|---:|
| 3 | 570 → 290 | 594 → 294 | 618 → 298 |
| 5 | 1,055 → 477 | 1,115 → 491 | 1,161 → 497 |
| 7 | 1,540 → 664 | 1,636 → 688 | 1,704 → 696 |
| 9 | 2,025 → 851 | 2,157 → 885 | 2,247 → 895 |

Run `PYTHONPATH=.deps:. python3 -B lag_odd.py` in the pinned
environment. The [verifier](lag_odd.py) uses exact integer checks
and the [replay](out/replay-lag-odd.txt) includes explicit rotations
through q = 201. The proof covers all nine width pairs, without
any assumed upper bound on period length.

## Attaining the bounds

In the [even construction](LAG_EVEN.md), there are six groups,
each containing r copies of ·x. Duplicate the last x of each group.
This adds six Hanzi cells to both constructions. In the paired plan
each joins the preceding segment, adding 78 bits in total. In the
aligned plan six isolated glyphs become pairs. At narrow widths this
also loses six single-bit Byte discounts, so the increment is 84.
The rotation advances by one group of length 2r + 1. The first
10r + 6 characters form a single Hanzi segment on 30. The rest
use assignment 28.

For the two exceptions, instead take the 18-character period

    ·⊥··￥··＄··←··∩··℃·

The first 15 cells are Hanzi on 30. The final ·℃· uses Byte
A1 50, Hanzi A1 E6 and Byte A1 50 on 28. Its narrow cost is

    15 × 13 + 16 + 13 + 16 + 2 × 12 + 2 × (16 + 12) = 320.

The C++ output advances by three positions. In the aligned plan
the five ordinary groups and the final glyph require isolated
assignment-29 cells. The ten native dots form six runs on 30,
and both final-group dots require Byte on 28. This costs 664
at middle widths and 688 at wide widths. The prefix uniqueness
checks from [the even proof](LAG_EVEN.md) apply in both constructions.

## A partition preserved by the lead

Use the [recurrent character graph](MIXED_RATIO.md). At position k
let Dₖ be 1 if its scalar belongs to a singleton strongly connected
component, and 0 otherwise. Every edge stays in one component,
so D has period q. This indicator includes more than middle dots.
In particular, all shared Hanzi decoded on 30 are in singleton
components. The verifier checks the classes directly.

The [additional labels](all_modes.py) are singleton loops. Printable
ASCII has a single raw spelling per character and the verifier checks
its decoder options. The expanded catalogue offers only UTF-8 for
supplementary scalars. A four-byte UTF-8 spelling has four high bytes.
It cannot be a GB18030 four-byte unit, which requires digits, or a
UTF-16BE surrogate pair, which starts with D8 through DB. The other
non-UTF-8 assignments consume at most two bytes per scalar. Thus the
supplementary word returns to itself. Write Tₖ for the ASCII indicator.
Like D, T is invariant under a shift by q.

Choose an aligned copy per cell. Copy Byte and Kanji as in the
mixed proof. For Hanzi use 30 when the paired assignment is 30
and the cell is shared. Use 29 otherwise. The graph confirms
every label. At narrow widths retain a flag for a fresh aligned
Hanzi segment on 29. Leaving a one-cell such segment gives the
usual one-bit deduction. In the large-lead and lead-five checks, also set this
flag when crossing from D = 1 to D = 0 within a continued Hanzi
run on 29. In this case add one bit at once to cover any resulting
extra deduction. The charge remains an upper bound.

Use the height p in [the mixed proof](MIXED_RATIO.md). Store the
maximum w of p(d) − p(c) for each combination of paired assignment,
mode, byte length, D, aligned assignment, and whether the edge
is ℃ → ⊥ on 28. The 42 original classes and 79 additional
labels give 121 in total. Keep ASCII labels separate from other
one-byte spellings. A state adds the narrow flag and the preceding
D bit.

Let x and y be the aligned and paired charges on a transition,
including openings and declarations. Merge adjacent packed segments
with the same assignment and mode. Count widths are fixed and overflow
is relaxed, so this can only reduce the paired price. Copy each maximal
packed segment with its actual length. Any declaration assigned to a packed
segment for pricing can be deferred to the next unpacked segment,
dropping redundant declarations. Use 3 bits per Numeric cell and
5 per Alphanumeric cell on both sides. Every omitted payload bit
adds A − B > 0 to Ay − Bx, since the aligned copy pays for
the same payload. Extra paired segment openings can only help.
Thus summing Ay − Bx gives a lower bound on the difference using
the actual paired price and optimal aligned price.

## Odd leads at least seven

Write A = Aᵢ(r), B = Bⱼ(r), and let a be 81, 86 or 90 according
to i. Define

    Z = Ba − 26A
    J = 26(A − B) − 2B [i is narrow].

Both J and 2rZ − J are positive for r ≥ 2 by substitution. On the
transition k → k+1 put P = Dₖ₋₁, D = Dₖ, E = Dₖ₊₁. Square
brackets denote a truth value, either 0 or 1. Put Fₖ = Dₖ(1 − Tₖ).
Use weight

    W = 8r(Ay − Bx) + 4J([D > E] − r[P ≠ D = E])
          − (2rZ − J) (3 wₖ₊₁ Fₖ + wₖ Fₖ₊₁ (1 − Tₖ₊₂)).

The sum of the middle terms is nonpositive. In any q consecutive
positions there are at most r transitions from 1 to 0. If both
values occur, odd q forces at least one constant run of length
two or more, counted at its beginning by [P ≠ D = E]. For a
constant pattern both counts vanish. The density calculation
holds over a common multiple of q and the period length.
The last terms also sum to a nonpositive value. After reindexing,
the multiplier on wₖ involves
3Fₖ₋₁ + Fₖ₊₁(1 − Tₖ₊₂). This is unchanged by translation by q,
so replacing w by the actual height increment gives zero. Thus it
suffices to prove ΣW ≥ 0.

The graph needs one extra bit at position k+1 to know Tₖ₊₂.
It matters only for a non-ASCII singleton at k+1 immediately after
Dₖ = 0, since Dₖ = 1 implies wₖ = 0. Split just these states
in two. An outgoing transition must agree with the saved ASCII
indicator.

### Paying for the return to ⊥

Use the [even-lead excursion argument](LAG_EVEN.md) with this D.
Mark every ℃ → ⊥ on 28 immediately preceded by D = 1. The
corresponding state is H. After q positions it must either
reach state L, the Hanzi edge ⊥ → ￥ on 30 preceded by D = 1,
or a neutral edge ⊥ → ⊥ with the same preceding indicator.
The checker covers the six possible neutral labels. Charge every
possible neutral successor with a preceding 1 and current 0 even
if its actual character differs.

Let d be the state for a Byte dot on 28 preceded by D = 0
and followed by a non-ASCII cell.
Take C equal to minus the W cost of H → d → H. Add C to W
at the incoming transition to each mark, subtract C on entering
a possible neutral successor and call the result V. By construction
W has degree at most two in r. The checker tests that the second
difference of C vanishes and C is positive and increasing from
r = 3. Hence rC also has degree at most two.

For each of the following three rows, the checker tests potentials
rooted at H and L. All closed walks have nonnegative weight.
An H → L → H walk also satisfies the corresponding minimum.

| Weights | Minimum |
|---|---:|
| V(3) | 3C(3) |
| V(4) − V(3) | 4C(4) − 3C(3) |
| V(5) − 2V(4) + V(3) | 5C(5) − 8C(4) + 3C(3) |

Combine these rows with coefficients 1, r−3 and (r−3)(r−4)/2
to get the exact statement at every r ≥ 3. In particular an
excursion through L costs at least rC. At most r marks have the
same first subsequent L within q positions, since each is at
a 1-to-0 transition in the q-periodic pattern. The neutral
successors are charged injectively. As in the even proof the
excursion costs therefore cover the net adjustment and ΣW ≥ 0.

## Lead five

For paired middle and wide widths the same test passes directly
at r = 2. For paired narrow widths enumerate the eight binary
patterns of length five up to rotation. Keep the position modulo
five and one memory bit for every 1-to-0 position. The bit is set
when this residue visits H. On the next visit, require L or a
possible neutral successor. Then update the bit. This keeps every
legal period, repeating it five times if necessary.

The checker supplies nonnegative integer multipliers μₖ for the
five residue classes. For patterns 00101 and 01011, also fix the
ASCII indicator in each singleton residue. Only the two cases without
ASCII need nonzero multipliers. The remaining six binary patterns
allow all singleton spellings in every singleton residue. This gives
6 + 4 + 8 = 18 cases. For each it verifies all reduced costs on the
augmented graph with weights

    2(Ay − Bx) − μₖ wₖ.

Here k refers to the incoming cell. The actual height increments
cancel within each residue class. The reduced costs therefore
prove the corresponding lower bound. Only the displayed integer
multipliers and verified inequalities matter, regardless of how
the multipliers were found.

## Lead three

If D is constant the local graph restricted to that value already
certifies nonnegative cycle sums for Ay − Bx. Otherwise rotate
the length-three pattern so it begins with 1,0. There are five
nontrivial character components with a non-loop edge on 25, 28
or 30. Retain exact character positions within each of these
components. Merge the other nontrivial components into one
relaxed class and the singleton components into another, retaining
only the ASCII indicator within the singleton class.

The first residue is a singleton. There are six choices of class
for the second and seven for the third, giving 42 graphs. In
each graph remember the three current character positions, the
residue, previous mode and assignments and the narrow flag.
Advance one position according to its chosen edge so that the C++
output is required at the next visit to that residue. Merged
classes allow every edge in their class. Every valid cycle embeds
in this graph, repeating the cycle three times if necessary.
All nine width pairs pass the integer potentials for Ay − Bx
using the two exceptions stated above. This completes the proof.
