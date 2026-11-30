# Further results on Bernoulli–Hilbert matrices

Coulombel’s summation-by-parts question asks when every eigenvalue becomes positive. The original threshold gives the last sign change as the parameter increases. The results here track the earlier sign changes, the size of the finite-degree error, and the effect of changing the averaging rule. [Problem and terminology](../README.md) · [Asymptotic threshold](../limiting-ratio/README.md)

| Result | Where to start |
| --- | --- |
| Full-norm first-derivative SBP operators of interior order $2s$ can attain boundary order $2s-1$. In the stated uniform-grid class the minimum boundary block is exactly $2s$ for $s\ge2$, and one for $s=1$. | [Construction](summation-by-parts.md) · [Necessity](minimum-width.md) |
| In degree $d$ there are exactly $d+1$ distinct real determinant zeros. Their locations determine the inertia of the matrix, and consecutive zeros are separated by at least one. | [Real zeros and exact isolation](real-zeros.md) |
| The least integer parameter is $cd+O(\sqrt d)$. The lower estimate constructs a failing polynomial and the upper estimate averages a test over two endpoints. | [Lower bound](finite-lower.md) · [Upper bound](finite-upper.md) |
| Positive densities and even a particular countable set of weighted offsets give the same limit $c$. One fixed interior offset gives exactly $d+1$, with limit 1. | [Averaged offsets](averaged-offsets.md) |

## Reproduce the examples

From this directory, run the first two commands with standard Python 3 and the remaining commands with Python and SymPy 1.14.

~~~sh
python3 -I -B check_lower.py
python3 -I -B check_offsets.py
python3 -I -B check_real_zeros.py
python3 -I -B check_sbp.py
python3 -I -B check_width.py
~~~

The checks cover an explicit polynomial obstruction, offset identities, real-root isolation through degree five, an exact tenth-order SBP operator, and the impossibility of a nine-row closure for that operator. The all-degree claims follow from the linked manuscript arguments. The proofs received local collaborator checks. Independent review by a different GitHub owner is pending.
