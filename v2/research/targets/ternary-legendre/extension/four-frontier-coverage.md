# Four edits at lengths 53 and 59

A distance-four template specifies four cyclic positions and the ordered letter change at each. The shape classes use every common affine change of index. The labels also identify a common alphabet permutation and interchange of the two words. A template with a fixed support still has many possible assignments to its unchanged positions.

The [coverage checker](four-frontier-coverage.py) reports the union of the following tests. Its exclusions are assigned in a fixed order, so each template contributes once. Independent evidence for the same template can appear in several underlying files.

At length 53, all four changes within **eleven consecutive slots** of an arbitrary cyclic arithmetic progression are excluded. This covers 60 affine support orbits, 2,146 balanced oriented templates and 146,757 labeled four-site sets. The nine-slot tier used 96 final direct searches across 229,735,416 balanced parity joins. The ten-slot tier used 113 more across 261,559,728 balanced parity joins, and the eleven-slot tier used 81 more across 203,276,012. Every candidate failed an original integer lag.

At length 59, all four changes within **nine consecutive slots** of an arbitrary cyclic arithmetic progression are excluded. This covers 31 support orbits, 1,069 balanced templates and 88,972 labeled four-site sets. The final 96 direct templates in the ninth-slot tier produced 2,298,422,252 balanced parity joins and zero exact completions.

All centrally symmetric supports are excluded at both lengths. A centrally symmetric four-site set is $b+\{u,-u,v,-v\}$ with $u,v$ distinct up to sign. Equivalently it is a nondegenerate cyclic parallelogram $\{a,a+s,a+t,a+s+t\}$. The center is unique, since two centers would compose to a nontrivial translation fixing a four-set in a prime-length cycle. Thus there are exactly $p\binom{(p-1)/2}{2}$ labeled such sets, giving 17,225 at length 53 and 23,954 at length 59. They constitute 13 and 14 affine orbits, respectively. At length 53 all parallelograms already fit inside ten slots, so the eleven-slot and parallelogram classes together cover 146,757 of 292,825 labeled sets. The nine-slot and parallelogram classes together cover 95,816 of 455,126 labeled sets at length 59. The other exclusions in the table can settle individual orientations on larger supports.

Consequently any possible four-edit support at either length has **trivial affine stabilizer**. A nonzero translation cannot preserve four sites in a prime-length cycle. Any other nonidentity affine symmetry has one fixed point, and all its other orbits have length $m>1$ dividing $p-1$. If the fixed point belongs to the support then $m$ divides three, impossible here since both primes are $2\bmod3$. Otherwise $m$ divides four. In that case a power of the symmetry acts by reflection about its fixed point, and the parallelogram exclusion applies.

## Twelve distinct directed differences at length 53

At length 53 the four changed sites of any prospective pair must form a **Sidon set**. This means that its twelve ordered differences $a-b$, $a\ne b$, are all distinct. All 36 affine support orbits violating this condition are excluded, covering 80,613 labeled four-sets. The final 52 direct templates outside the ten-slot calculation gave 121,977,457 balanced parity joins and zero pairs at the original integer lags.

A repeated directed difference with four distinct endpoints makes the support a parallelogram, since $a-b=c-d$ gives $a+d=b+c$. With three distinct endpoints it gives a three-term arithmetic progression. Conversely, each such configuration repeats a directed difference. These two geometric classes account for the entire test.

The support count has a closed form at every prime $p\ge11$. There are $p(p-1)/2$ unordered three-term progressions, because their midpoint is unique. Normalize one to $0,1,2$. Adding a fourth point creates a second progression exactly for $-2,-1,1/2,3/2,3,4$. These are six distinct values and each produces exactly two progressions. Counting the incidences of a progression inside a four-set, and subtracting one overcount for each set with two, gives $p(p-1)(p-6)/2$ sets containing a three-term progression. A parallelogram through $0,1,2$ requires its fourth point to be $-1$ or $3$, so precisely $p(p-1)/2$ four-term progressions lie in both classes. Together with the parallelogram count above, this gives
$$
\#\{\text{non-Sidon four-sets}\}=\frac{p(p-1)(5p-31)}8,\qquad
\#\{\text{Sidon four-sets}\}=\frac{p(p-1)(p-9)(p-11)}{24}.
$$
The checker independently forms all twelve directed differences of each affine representative and weights each orbit by its size. Its length-59 counts also report how many templates remain on non-Sidon supports there.

## Replay

| Test | Evidence |
|---|---|
| Local residue degree and quadratic projections | [Global norm census](four-frontier-norm.md) |
| One common generator for three quadratic norms | [Biquadratic projection](four-frontier-quartic.md) |
| New divisors and completely factored residuals | [Factor supplement](four-frontier-factor.md) |
| Odd valuations at distinct primes with even total exponent | [Individual real primes](four-frontier-places.md) |
| Reciprocal square and eight-slot geometric searches | [Progression search](four-progressions.md) |
| Four changes exchanging the same two letters anywhere | [Common-letter search](four-frontier-shared.md) |
| Mixed templates with arbitrary support | [General finite join](four-frontier-join.md) |
| Additive modulo-four autocorrelation for fixed edits | [Modulo-four join](four-frontier-mod4.md) |

~~~sh
python3 -IB four-frontier-coverage.py
python3 -IB four-frontier-coverage.py --p 53 --export /tmp/four-edit-53-open.json
~~~

For an individual open template the [checkpointed solver](four-frontier-worker.md) runs one process and records a replayable search tree. The [cofactor criterion](four-frontier-cyclic.md) proves that the field equation for the residual templates has a solution precisely when their integer spectral norm is an Eisenstein norm.

The first command reconstructs the affine template universe and counts the remaining orientations, support geometries, affine diameters and cases with complete norm factorization. The export gives the actual residual list. To verify the input claims, use the separate replays in the evidence table. A complete factorization only settles the arithmetic projection tests. A residual template is an unresolved possibility; constructing a pair requires a completion of its unchanged positions passing every integer correlation equation.
