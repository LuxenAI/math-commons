# Excluding singular rows in a period-59 pair

**Neither row of a ternary Legendre pair of period 59 can vanish at a
primitive factor modulo two.** This computer-assisted exclusion leaves
the unrestricted existence question open. It removes the 177-alignment
case of the [alignment test](primitive-zero-alignments59.md). In the
remaining cases there are zero, one or two alignments with a primitive
zero. Each has [valuation exactly one](primitive-zero-valuations59.md).

At 59 complex conjugation acts within each primitive residue field, so
the pair identity forces both rows to vanish at the same factor if
either does. We enumerate even the unlabelled partitions of such rows
and test the necessary equal-letter counts alone. No two profiles work.

## A covering calculation

By [projective symmetry](singular59-projective.md), a partition extends
to three blocks of size 20 on the 60-point line. Every 20-set contains a
projective image of the six points in the ordered list
$\infty,0,1,5,2,11$. To check this, start with three points, using the
unique projective map on ordered triples. For each $k=3,4,5$, assume
that the first $k$ points have been placed in the set. The
[cover checker](singular59-cover.cpp) lists all images of the first
$k+1$ points using the affine maps and $x\mapsto b+a/(x-t)$, $a\ne0$.
The three block counts are 51,330, 205,320 and 205,320.

For each $k$-subset record the possible final points of a block. Extend
the fixed prefix in increasing label order. When adding a point, discard
the completions of all new $k$-subsets containing it. Previous exclusions
persist. Stop when too few points remain. No branch reaches size 20.
The [driver](singular59-census.py) checks orbit sizes by cross-ratios
and checks a positive avoiding example at target size eight.

## All balanced masks

Map a covered block so it contains the six fixed sites. Remove infinity.
The [deficient mask reconstruction](primitive-zero-colors59.md) requires
a 19-set $A$ on the finite line with $A\subseteq QA$ and $|QA|=39$,
using binary convolution. The other two colors are uniquely determined.
Choose the additional 14 sites among 54. The [first enumeration](singular59-census.cpp)
splits the free sites into consecutive halves of 27, buckets each half
by the five parities at the fixed sites and joins complementary buckets.
An independent subset count checks each bucket. The [second enumeration](singular59-replay.cpp)
interleaves the halves, uses integer combinations and computes the
nonsquare period by Euler's criterion. Either period suffices since
$QA+NA=J+A$. Both runs gave the same sorted list of masks.

| Check | Count |
| --- | ---: |
| Unfiltered choices | 3,245,372,870,670 |
| Five prescribed parities | 101,417,919,330 |
| All 19 prescribed parities | 12,423,094 |
| Balanced anchored masks | 6,232,400 |
| Projective classes | 13,518 |
| Finite affine classes | 784,643 |
| Partitions on the fixed sites, ignoring color names | 2,682,700,854 |

Puncturing each new extended partition at every point recovers every
affine class. Each image must reconstruct all three transformed blocks.
The projective and affine orbit masses agree. Generating all affine
images of these representatives that contain the five prescribed sites
reproduces exactly the original anchored set.

## Agreement test

Write $E(d)$ for the number of equal letters a distance $d$ apart in
one row. A pair requires $E_X(d)+E_Y(d)=38$ at all nonzero lags. These
counts ignore color names, translations and the sign of $d$. The
[direct audit](singular59-audit.cpp) reconstructs each row by literal
differences and counts unordered equal-letter pairs by least unsigned
distance. It compares each profile to the necessary complement, minimizing
both over all 29 multipliers modulo sign. It includes self-comparisons.
All 784,643 profiles are distinct up to multiplier and none has a mate.
The positive control finds all 110 affine images of a known period-11 mate.

The [second join](singular59-match.py) uses the [overlap norm](primitive-zero-mask-differences59.md)
to fix the relative multiplier up to sign. Equivalently, compare parities
of $E$ in the order $1,2,2^2,\ldots,2^{28}$. Each binary list is
nonconstant, hence has a unique least rotation because 29 is prime.
Equal rotations are necessary. The 752,127 parity classes give 818,104
unordered comparisons including the diagonal. Testing successive sums
in that rotated order leaves 5,245, 863, 141, 24, 7, 2 and then zero.

## Replay

The [receipt](singular59-results.json) records the two enumerations and
both joins. The [compressed representatives](singular59-masks.txt.gz)
let the joins run separately. Use a fresh directory for full enumeration.

~~~sh
D=$(mktemp -d)
for name in cover census replay audit
do
  c++ -std=c++17 -O3 -mpopcnt -Wall -Wextra -pedantic "singular59-$name.cpp" -o "$D/$name"
done
python3 -IB singular59-control.py
python3 -IB singular59-receipt.py "$D/short" singular59-results.json --from-masks singular59-masks.txt.gz --audit "$D/audit"
python3 -IB singular59-census.py "$D/cover" "$D/census" "$D/full"
python3 -IB singular59-match.py "$D/full"
"$D/audit" < "$D/full/masks.txt" > "$D/full/audit.txt"
"$D/replay" < "$D/full/anchored.txt" > "$D/full/second.txt"
python3 -IB singular59-receipt.py "$D/full" singular59-results.json
~~~
