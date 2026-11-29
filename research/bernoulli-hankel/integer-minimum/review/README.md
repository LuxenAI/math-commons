# Mathematical review

Each report identifies the exact manuscript it reviewed. The reviewers rederived their assigned claims separately. All reviews here were performed under the same GitHub owner as the contribution.

| Claim | Review and replay |
|---|---|
| The exact minimum from a polynomial or an eigenvalue | [Report](formula.md) · [Exact rational tests of both formulas and all four affine-law witnesses](formula_check.py) |
| Every integer Hankel determinant is nonzero | [Report](nonsingularity.md) · [Assignment-counting check](nonsingularity_check.py) · [Second proof using dyadic matchings](second-nonsingularity-proof.md) · [Second proof checker](second_nonsingularity_check.py) |
| The gap below the degree grows at least logarithmically | [Report](log-saving.md) · [Independent projection calculation](projection_check.py) |
| The limiting lower ratio is at least 0.6765120 | [Report](lower-bound.md) · [Author's sign and constant checks](../symmetric_check.py) |

The formula review identified a missing adjacent link to runnable evidence for the four affine-law witnesses. The first row links the direct checker. The [standard-library test](../test_minimum.py) independently reproduces all 36 thresholds through degree 35. The direct formula checker uses python-flint 0.6.0. The other scripts here use the standard library.
