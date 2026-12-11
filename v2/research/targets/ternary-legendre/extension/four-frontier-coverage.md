# Four edits at lengths 53 and 59

A distance-four template specifies four cyclic positions and the ordered letter change at each. The shape classes use every common affine change of index. The labels also identify a common alphabet permutation and interchange of the two words. A template with a fixed support still has many possible assignments to its unchanged positions.

The [coverage checker](four-frontier-coverage.py) reports the union of the following tests. Its exclusions are assigned in a fixed order, so each template contributes once. Independent evidence for the same template can appear in several underlying files.

At length 53, all four changes within **nine consecutive slots** of an arbitrary cyclic arithmetic progression are excluded. This covers 31 affine support orbits, 1,069 balanced oriented templates, and 71,656 labeled four-site sets. The last 96 open cases in the new diameter tier contributed 229,735,416 fully assigned pairs that passed the binary autocorrelation and exact composition tests before failing an original integer lag.

All centrally symmetric supports are excluded at both lengths. A centrally symmetric four-site set is $b+\{u,-u,v,-v\}$ with $u,v$ distinct up to sign. Equivalently it is a nondegenerate cyclic parallelogram $\{a,a+s,a+t,a+s+t\}$. The center is unique, since two centers would compose to a nontrivial translation fixing a four-set in a prime-length cycle. Thus there are exactly $p\binom{(p-1)/2}{2}$ labeled such sets, giving 17,225 at length 53 and 23,954 at length 59. They constitute 13 and 14 affine orbits, respectively. The nine-slot and parallelogram classes together cover 75,101 of 292,825 labeled sets at length 53. The eight-slot and parallelogram classes together cover 68,440 of 455,126 labeled sets at length 59. The other exclusions in the table can settle individual orientations on larger supports.

Consequently any possible four-edit support at either length has **trivial affine stabilizer**. A nonzero translation cannot preserve four sites in a prime-length cycle. Any other nonidentity affine symmetry has one fixed point, and all its other orbits have length $m>1$ dividing $p-1$. If the fixed point belongs to the support then $m$ divides three, impossible here since both primes are $2\bmod3$. Otherwise $m$ divides four. In that case a power of the symmetry acts by reflection about its fixed point, and the parallelogram exclusion applies.

| Test | Evidence |
|---|---|
| Local residue degree and quadratic projections | [Global norm census](four-frontier-norm.md) |
| One common generator for three quadratic norms | [Biquadratic projection](four-frontier-quartic.md) |
| New divisors and completely factored residuals | [Factor supplement](four-frontier-factor.md) |
| Odd valuations at distinct primes with even total exponent | [Individual real primes](four-frontier-places.md) |
| Reciprocal square and eight-slot geometric searches | [Progression search](four-progressions.md) |
| Four changes exchanging the same two letters anywhere | [Common-letter search](four-frontier-shared.md) |
| Mixed templates with arbitrary support | [General finite join](four-frontier-join.md) |

~~~sh
python3 -IB four-frontier-coverage.py
python3 -IB four-frontier-coverage.py --p 53 --export /tmp/four-edit-53-open.json
~~~

For an individual open template the [checkpointed solver](four-frontier-worker.md) runs one process and records a replayable search tree. The [cofactor criterion](four-frontier-cyclic.md) reduces the local norm conditions over each original composite cofactor to representability of one integer by an Eisenstein norm.

The first command reconstructs the affine template universe and counts the remaining orientations, support geometries, affine diameters and cases with complete norm factorization. The export gives the actual residual list. To verify the input claims, use the separate replays in the evidence table. A complete factorization only settles the arithmetic projection tests. A residual template is an unresolved possibility; constructing a pair requires a completion of its unchanged positions passing every integer correlation equation.
