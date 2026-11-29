# Reviews of the limiting fraction

Each report gives the SHA-256 of the manuscript it checked. All four are local mathematical reviews under the same GitHub owner as the submission.

| Question | Evidence |
|---|---|
| Does the constructed polynomial have a nonnegative difference even beyond the grid? Do the smoothed roots give the claimed lower limiting ratio? | [Lower-bound review](lower.md) |
| Can complex or repeated zeros, escaped mass, or moving cell maxima defeat the upper bound? | [Upper-bound review](upper.md) · [Arcsine and constant checks](upper_check.py) |
| Do the two proofs cover the same degrees, definition of positivity and constant? | [Joint adversarial review](joint.md) · [Independent rational examples](joint_check.py) |
| Does the finite upper bound have an error of order at most $d^{3/5}(\log(d+2))^{2/5}$? | [Quantitative review](finite-upper.md) |

From the parent directory, run `python3 -I -B review/upper_check.py` and `python3 -I -B review/joint_check.py`. Both use the Python standard library. The first includes numerical quadratures and separately computes exact rational bounds. The second uses rational arithmetic throughout.
