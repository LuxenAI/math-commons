# One unequal opposed pair against two

Assume each row has an ordinary reflection center. The first row has exactly one unequal opposed pair and the second has exactly two. At periods **53 and 59**, the two unequal pairs in the second row cannot use the same unordered pair of colors. Thus every color in the second row must participate in an unequal opposed pair. This statement permits arbitrarily many nonreal autocorrelation lags. [One-plus-one argument](one-split-pair.md) · [Counts and replay](one-split-pair-same.txt)

## When the two splits use the same color edge

Center both rows independently. Cyclically rotate each alphabet to call its unsplit color digit 0. Write $A,C$ for these two symmetric indicator polynomials, $h=(p+1)/3$, $P_i=Z^i-Z^{-i}$ and $S_i=Z^i+Z^{-i}$. The first anchor has size $h$ by parity. Use a common decimation to put its digit 1 at $+1$ and its digit 2 at $-1$. In the double-split row write $-j,-k$ for the two sites carrying digit 1 in the two unequal pairs. These are distinct nonzero residues with $j\ne-k$. Winding cancellation says
$$A P_1=C(P_j+P_k).$$
Put $t=j+k$, $u=t/2$, $v=(j-k)/2$ in $\mathbb F_p$. Differentiating the cyclic identity at 1 modulo $p$ yields $h=|C|t$. Thus $t=1$ if $|C|=h$, and $t=-1/2$ if $|C|=h-1$. Using $P_j+P_k=P_u S_v$, $P_t=P_u S_u$ and $P_{2t}=P_u S_u S_t$, cancellation of $P_u$ at a primitive root gives
$$
 S_u A=S_vC\quad (|C|=h),\qquad S_u S_t A+S_v C=2J\quad (|C|=h-1).
$$
All expressions here are full cyclic identities: the multiple of $J$ after division is fixed by the sizes. In particular $4h+2(h-1)=2p$.

The [enumerator](one-split-pair-same.cpp) takes all unordered signed $j,k$ with the required $t$, and every symmetric $C$ of the required size outside the two splits. Its center is included exactly for odd $|C|$. Modulo 2, multiplication by $S_u$ and $S_t$ on the even-augmentation binary words is invertible. In fact $S_u x=y$ gives $x_{i+2u}=x_i+y_{i+u}$ and the only two lifts differ by $J$, of odd size. Therefore each $C$ gives at most one binary $A$, which is then checked for size $h$, disjointness from $0,1,-1$, and the full integer translate-sum identity. This covers every possible anchor pair.

For any fixed surviving $A,C$, specifying the colors at the centers leaves binary choices on the full opposed pairs. The winding is already correct for every filling. In characteristic two write $B$ for the one-digit indicator of one row with zero anchor $A$. Its physical word is $X=\omega^2J+\omega A+B$. Changing the secondary color on both sites of an unsplit pair adds $V=S_d$ to $X$. With dagger denoting conjugate reversal, the change in $XX^\dagger$ is
$$
V^2+(A+P)V,\qquad P=B+B^* .
$$
Here $VJ=0$ since $V$ has two sites. The change depends only on the anchor and the fixed split pattern. For the two rows, $P$ is respectively the binary reduction of $P_1$ and $P_j+P_k$. Thus the real binary autocorrelation equation is one affine linear system on the full-pair bits. At lag $s$ the combined agreement count $M$ is even because the windings cancel. The residual binary coefficient is $M/2-(h-1)\bmod2$, since the integer physical sum is $(3M-2p)/2$. Only lags $1,\ldots,(p-1)/2$ need be retained. Its value at zero is prescribed because every physical digit is a root of unity.

The solver enumerates all center colors, solves that system over $\mathbb F_2$, visits every solution by its nullspace basis, and checks both exact color compositions. For the single split the secondary count is $h$ if the center has that secondary color and $h-1$ otherwise. In the double-split row it is $h-1$ if the center has the secondary color and $h$ otherwise. Each surviving filling is checked for agreement $2h-2$ at every lag. Winding cancellation makes this equivalent to the full Legendre condition.

| $p$ | $|C|$ | Signed geometries | Candidate $C$ | Integer anchor pairs | Balanced binary solutions | Exact pairs |
|---:|---:|---:|---:|---:|---:|---:|
| 53 | 18 | 25 | 32,687,600 | 68,222 | 675,360 | 0 |
| 53 | 17 | 25 | 18,386,775 | 18,372 | 182,076 | 0 |
| 59 | 20 | 28 | 236,215,980 | 341,244 | 6,012,936 | 0 |
| 59 | 19 | 28 | 131,231,100 | 66,722 | 1,172,184 | 0 |

At period 17 the two anchor sizes give respectively 12 and 8 balanced binary solutions. The direct small checker groups literal rows by winding and their agreement residues and recovers these positive counts. The integer target has no hits at periods 11 or 17. Compile with `c++ -O3 -std=c++17 one-split-pair-same.cpp -o /tmp/one-split-same` and run the resulting binary. [All stage counts](one-split-pair-same.txt)
