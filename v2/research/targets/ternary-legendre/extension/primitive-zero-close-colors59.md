# Close deficient masks in the period-59 singular branch

If both rows of a ternary Legendre pair are singular at the same primitive
factor, their two deficient color sets have **symmetric difference at least
six**, including after a relative shift or reversal. In particular their
19-site deficient sets can overlap in at most 16 positions at any such
alignment. Here the distance counts changes in membership of the deficient color set.

## A linear system for a prescribed difference

Rotate each alphabet to make its deficient letter 1. Write $Q,N$ for the
binary square and nonsquare indicators, $J$ for the all-ones mask, and star
for reversal in the binary cyclic ring. At the chosen common primitive
factor the [two rows](primitive-zero-colors59.md) have color masks
$$
 (A,J+QA,J+NA),\qquad (B,J+QB,J+NB).
$$
At the other convention both majority labels would be exchanged together,
which preserves the pair equations. Let $\delta=A+B$ in the binary ring.
Its weight is even. The three differences $\delta,Q\delta,N\delta$ have
bitwise XOR zero because $Q+N=J+1$ and $J\delta=0$. Each changed site
therefore flips exactly two color bits. The unflipped color must be absent
in both rows. According to which bit stays fixed, this gives one linear
condition: $A_i=0$, $(QA)_i=1$, or $(NA)_i=1$. Later checks impose
physicality at every site and the exact color counts.

The [binary pair norm](primitive-zero-color-quotient59.md) gives
$AA^*=BB^*$, or equivalently
$$
 A\delta^*+\delta A^*=\delta\delta^* .
$$
In the binary primitive field, division by $\delta\delta^*$ gives
$A/\delta+(A/\delta)^*=1$. Indeed the nonzero even mask $\delta$ is
neither zero nor $J$, and $\Phi_{59}$ is irreducible over $\mathbb F_2$.
At a primitive root $Q+Q^*=1$. The 29 elements $Z^j+Z^{-j}$ for
$1\le j\le29$ form a basis of the fixed field over $\mathbb F_2$: they
are invariant under reversal, a dependence would be a multiple of
$\Phi_{59}$ with zero constant term, and the fixed-field dimension is
29. Every odd $A$ satisfying the norm equation consequently has the
unique expression
$$
 A=J+Q\delta+\sum_{j=1}^{29} c_j(Z^j+Z^{-j})\delta,\qquad
 c_j\in\mathbb F_2 .
$$
The augmentation distinguishes the odd lift. Substitute this expression
into the unflipped-color equations. The [checker](primitive-zero-close-colors59.py)
also solves the original equations in all 59 input bits and compares
consistency, dimension and lifts for every orbit.

## Counts and integer check

Common translation and dilation preserve the calculation. A nonsquare
dilation swaps the two majority names in both rows. For each candidate
difference send two ordered sites to 0 and 1, take the lexicographically
least tuple, and check that the orbit sizes sum to $\binom{59}{|\delta|}$.
All rows of the following table are exact. Entries after the orbit counts
enumerate ordered masks for one representative of each difference orbit.

| Test | Weight 2 | Weight 4 |
|---|---:|---:|
| Difference orbits | 1 | 140 |
| Consistent linear systems | 1 | 62 |
| Odd lifts satisfying the equations | 16,384 | 282,162 |
| Both deficient masks of size 19 | 4,004 | 52,698 |
| Both words physical at every site | 10 | 258 |
| Both words balanced | 4 | 138 |
| Also pass lag 1 | 0 | 14 |
| Also pass lags 1 and 2 | 0 | 0 |

The rank calculation and the integer directed counts are distinct checks.
All 142 balanced representative lifts had the second deficient mask equal
to a reflected translate of the first. At weight four these occurred only
among the 14 reflected difference orbits. Across the labelled choices of
$\delta$ the corresponding numbers of balanced ordered lifts are 6,844
and 236,118. The required combined directed counts are $(38,40,40)$ at
every nonzero lag.

If $\delta=0$, the single-color reconstruction at the common
place gives the same row twice after normalization, excluded by the
[period-59 affine-copy result](affine59-search.md). A relative translation
preserves autocorrelation. A relative reversal combined with conjugation
also preserves it, acts as reversal on the deficient mask and fixes the
singular factor at 59. Thus the enumeration applies at all the claimed
alignments.

## Replay

The [receipt](primitive-zero-close-colors59.json) gives the literal
representative of each orbit, orbit size, nullity, consistency, five
funnel counters, all 58 lag counts and any exact witnesses. The fifth
counter counts balanced lifts whose deficient masks are reflected
translates.

~~~sh
python3 -IB primitive-zero-close-colors59.py --verify primitive-zero-close-colors59.json
~~~

At period 11 the same checker independently enumerates all ordered balanced
colorings with deficient letter 1 and determines their singularity by
literal field evaluation. It recovers 55 rows at the chosen primitive
factor. For each canonical distance-two or distance-four difference it
exhausts all binary masks and compares the complete linear solution sets.
Both distances have two balanced ordered lifts across their representatives.
A separate genuine period-11 pair tests the same directed-lag counter.
