# Two ternary Legendre pairs

Ternary Legendre pairs exist at both 119 and 275. This submission checks the two explicit constructions from a parallel research session. It addresses those two instances of Conjecture 10.

| Claim | Status | Evidence |
|---|---|---|
| C1. The two word pairs have the counts in the table below at every nonzero shift. | computed | cert:pairs, direct enumeration |
| C2. These counts prove existence at both lengths. | proved | Cube root identity below |

## C1. Exact data

Use the two strings under each length in `cert/pairs.json`. For each shift $s$ and residue $r$, count all pairs $(w,j)$ with $w$ one of the two words and $0\le j<n$ such that $w_j-w_{(j+s)\bmod n}\equiv r\bmod 3$. The certificate claim is the following table across the full indicated ranges.

| Length | Shifts | Residue 0 | Residue 1 | Residue 2 |
|---|---|---|---|---|
| 119 | 1 through 118 | 78 | 80 | 80 |
| 275 | 1 through 274 | 182 | 184 | 184 |

## C2. Reduction

For a primitive cube root $\omega$, each term with difference $r$ contributes $\omega^r$. Write the table row as $(t-2,t,t)$. Its combined autocorrelation is $t-2+t(\omega+\omega^2)=-2$ since $1+\omega+\omega^2=0$. This is the required equality at every nonzero cyclic shift in both cases.
