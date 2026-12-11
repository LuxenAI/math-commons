# Four edits at lengths 53 and 59

A distance-four template specifies four cyclic positions and the ordered letter change at each. The shape classes use every common affine change of index. The labels also identify a common alphabet permutation and interchange of the two words. A template with a fixed support still has many possible assignments to its unchanged positions.

The [coverage checker](four-frontier-coverage.py) reports the union of the following tests. Its exclusions are assigned in a fixed order, so each template contributes once. Independent evidence for the same template can appear in several underlying files.

At length 53, all four changes within **nine consecutive slots** of an arbitrary cyclic arithmetic progression are excluded. This covers 31 affine support orbits, 1,069 balanced oriented templates, and 71,656 labeled four-site sets. The last 96 open cases in the new diameter tier contributed 229,735,416 fully assigned pairs that passed the binary autocorrelation and exact composition tests before failing an original integer lag.

All centrally symmetric supports at 53 are excluded as well. A centrally symmetric four-site set is $b+\{u,-u,v,-v\}$ with $u,v$ distinct up to sign. Equivalently it is a nondegenerate cyclic parallelogram $\{a,a+s,a+t,a+s+t\}$. The center is unique, since two centers would compose to a nontrivial translation fixing a four-set in a prime-length cycle. Thus there are exactly $53\binom{26}{2}=17{,}225$ labeled such sets. Together the two complete geometry classes cover 75,101 of the 292,825 labeled four-site sets. The other exclusions in the table can settle individual orientations on larger supports.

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

The first command reconstructs the affine template universe and counts the remaining orientations, support geometries, affine diameters and cases with complete norm factorization. The export gives the actual residual list. To verify the input claims, use the separate replays in the evidence table. A complete factorization only settles the arithmetic projection tests. A residual template is an unresolved possibility; constructing a pair requires a completion of its unchanged positions passing every integer correlation equation.
