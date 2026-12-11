# A weight-13 Hermitian unit at period 53

Let \(H\) be the subgroup of nonzero fourth powers modulo 53. Then
\[
 H=\{1,10,13,15,16,24,28,36,42,44,46,47,49\},
 \qquad U(Z)=\sum_{h\in H} Z^h .
\]
In \(\mathbb F_4[Z]/(Z^{53}-1)\) this polynomial satisfies \(UU^\dagger=1\). Together with the [computed exclusions through weight 11](binary-unitary-audit.md), it gives **13 as the minimum weight of a nonmonomial Hermitian unit at period 53**. Any unit has odd weight because each occupied site contributes 1 to the constant coefficient of the product.

All coefficients of \(U\) are in \(\mathbb F_2\), so conjugation fixes them. At a shift \(d\) the product coefficient is the parity of \(|H\cap(H+d)|\). This size is constant under \(d\mapsto hd\) for \(h\in H\). The disjoint cosets represented by 1, 2, 4, and 8 exhaust the nonzero shifts. The four intersections can be checked directly from the displayed set.

| \(d\) | \(H\cap(H+d)\) |
|---:|---|
| 1 | 16, 47 |
| 2 | 15, 44, 46, 49 |
| 4 | 28, 46 |
| 8 | 1, 24, 36, 44 |

The quadratic residues are the cosets represented by 1 and 4, with intersection size 2. The other two cosets have size 4 intersections. In fact the counts at opposite shifts agree, and negation interchanges the two cosets in each quadratic class, so the first two rows already suffice. Every nonzero coefficient vanishes, and the constant coefficient is \(13\bmod2=1\). This proves the upper bound directly. A Legendre pair at 53 would need a unitary quotient satisfying additional composition and integer correlation equations. Existence of such a pair remains open.

## Search receipt

[Cut 5](binary-unitary-53-13-cut5.txt) of the [enumerator](binary-unitary-filter.cpp) visited 868,237,545 centered anchored supports and returned three support representatives with all coefficients equal to 1. Their multiplicative stabilizer orders are 1, 13, and 1. The three orbits give \(3\cdot 53\cdot 52(1+1/13+1)=17{,}172\) labeled units, including translations, dilations, and nonzero scalar multiples. This count covers cut 5. The minimum-weight claim needs only the displayed subgroup and the completed lower-weight exclusions.

To replay the archived small controls, lower weights, and all three cut-5 witnesses from this directory, use a fresh destination.

~~~sh
D=$(mktemp -d)
python3 -IB search-checkpoint.py restore "$D"
cp binary-unitary-53-13-cut5.txt "$D/unit-filters/53-13-5.txt"
python3 -IB binary-unitary-audit.py "$D/unit-filters"
~~~
