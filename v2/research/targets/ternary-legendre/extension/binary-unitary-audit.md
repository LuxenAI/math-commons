# Support coverage for sparse Hermitian units

Let \(U\in\mathbb F_4[Z]/(Z^p-1)\) have weight \(k<p\) and satisfy \(UU^\dagger=1\). Conjugation in the dagger squares each coefficient. At lag zero each nonzero coefficient contributes 1, so \(k\) is odd. A lag represented by exactly one ordered pair of support sites gives a nonzero product, so it cannot occur. For example, at weight three the three unordered edges of the support would all need the same distance up to sign. After translating and scaling one edge to \(0,1\), the third site would have to be both \(-1\) and \(2\) modulo \(p\). This excludes weight three at every prime \(p>3\).

## Counting centered supports

Translate each support by minus its centroid \(k^{-1}\sum s\). The centered representative is unique. Then multiply all coordinates by the inverse of a nonzero site to obtain a centered representative containing 1. Both transformations preserve unitarity. Several such anchored representatives can occur in an affine orbit. The [producer](binary-unitary-filter.cpp) takes the least anchored mask and weights it by the orbit size.

There are exactly \((\binom{p-1}{k-1}-1)/p\) centered anchored supports for odd \(k<p\). To see this, delete the mandatory site 1 and count \((k-1)\)-subsets of the other sites with sum \(-1\). In the additive-character filter, the trivial character contributes \(\binom{p-1}{k-1}\). For any nontrivial \(p\)-th root \(z\),
\[
 \prod_{j\ne1}(1+t z^j)=(1+t^p)/(1+t z).
\]
The coefficient of \(t^{k-1}\) is \((-z)^{k-1}\). Multiplication by \(z\) selects the target residue; summing over all nontrivial roots gives \(-1\) because \(k\) is odd and \(0<k<p\). Divide the filter sum by \(p\).

The [audit](binary-unitary-audit.py) computes each cut size separately by multiplying the subset polynomials of the left and right site intervals in \(\mathbb Z[t,z]/(z^p-1)\). The mandatory site 1 is omitted from the left interval. For a cut \(c\) it combines left degree \(c\) and right degree \(k-1-c\) at residue \(-1\). The audit checks each saved anchored counter against this number and the total against the character formula.

## Checkpoint at 93d75a9e

| Period 53 weight | Cuts deposited | Centered anchored supports visited | Recorded labeled units |
|---:|---:|---:|---:|
| 3 | 3/3 | 25 | 0 |
| 5 | 5/5 | 5,108 | 0 |
| 7 | 7/7 | 384,123 | 0 |
| 9 | 9/9 | 14,198,833 | 0 |
| 11 | 11/11 | 298,491,023 | 0 |
| 13 | 5/13 | 796,514,427 of 3,893,951,073 | 0 in these cuts |

Thus the deposited exhaustive searches through weight 11 give a computed lower bound of 13 for a nonmonomial unit at 53. This applies to the [unitary quotient of a pair](even-windings53.md#consequences-over-the-four-element-field), for which a monomial would mean the words differ by a scalar and shift. The period-53 check above certifies the number of candidate supports per cut. Final labeling counts there come from the producer.

At \((p,k)=(7,3),(7,5),(11,5),(11,7)\), direct cyclic multiplication gives respectively **0, 126, 66, 990** labeled units. This control enumerates every support and every assignment after normalizing its first symbol to 1, then restores all three global phases. It compares its totals with the deposited orbit-weighted counts and verifies every emitted witness by cyclic multiplication.

After [restoring the search checkpoint](search-checkpoint.md), run:

```sh
python3 -IB binary-unitary-audit.py "$R/unit-filters"
```

Add `--require-complete` to require all thirteen weight-13 cuts as well.
