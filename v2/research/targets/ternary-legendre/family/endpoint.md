# Excluding the next exceptional-column dimensions

<!-- digest -->
For every $p\ge7$ and $q=2p-3$ the product model with one arbitrary exceptional column per word is impossible. The main argument uses just two compressions and a four-value arithmetic check. At $p=7$ a second possible column shape is excluded by comparing two horizontal shifts.
<!-- /digest -->

## Statement and column shapes

Use coprime dimensions $p,q$ and the [arbitrary exceptional-column model](product119.md#allowing-an-arbitrary-exceptional-column). Each word $i=1,2$ has values $\alpha_i(x)\beta_i(y)$ when $y\ne0$ and $\gamma_i(x)$ at $y=0$. Put $\beta_i(0)=0$. We show that $q=2p-3$ is impossible for $p\ge7$.

The preceding reduction applies since $q>p+2$. Thus $p\equiv1\pmod3$ and for all nonzero horizontal shifts the row correlations sum to $-1$, while the exceptional-column correlations sum to $2p-6$. Write $a_i,b_i,c_i$ for the sums of $\alpha_i,\beta_i,\gamma_i$ and put $A_i=|a_i|^2$, $B_i=|b_i|^2$, $B=B_1+B_2$. We have

$$ A_1+A_2=p+1,\qquad S_i=a_ib_i+c_i\in\{-1,-\omega,-\omega^2\}. $$

The first identity follows by summing the row correlations. The second uses the unit-norm and residue argument from [the rigidity theorem](../beyond/rigidity.md). Both $A_i$ and $B_i$ are positive integers congruent to 1 modulo 3, since the respective sums reduce to $p$ and $q-1$ modulo $1-\omega$, each nonzero.

There are four mismatches across the two exceptional columns at every nonzero horizontal shift, since each mismatch costs $3/2$ in real part. Thus the total over shifts is $4(p-1)$. A column with frequencies $f_j$ contributes $p^2-\sum f_j^2$. If its largest frequency is at most $p-3$, the minimum contribution is $6(p-3)$, attained only at $(p-3,3,0)$ up to permutation, by concentrating the counts as much as possible. This exceeds the budget for $p>7$ and uses all of it for $p=7$. With exactly two minority positions a column contributes either $4p-8$ or $4p-6$, short of the target alone and excessive with any nonconstant partner. A single minority position contributes $2(p-1)$. Hence there are only two cases.

1. Both columns have a single minority position.
2. At $p=7$ one column is constant and the other has counts $(4,3,0)$ up to permutation.

## Two singleton deviations

By independent phase changes and horizontal translations arrange $\gamma_i=1$ except for $\gamma_i(0)=r_i\in\{\omega,\omega^2\}$. Since $c_i=p-1+r_i$, taking norms in $a_ib_i=S_i-c_i$ gives

$$ A_i B_i=p^2-L_i(p-1)+E_i,\qquad
(L_i,E_i)\in\{(1,0),(4,0),(4,3)\}. $$

The cases correspond respectively to $-S_i=1,\bar r_i,r_i$. In particular $z=2-2\Re(S_1+S_2)$ is three times the number of indices with $L_i=1$.

Sum the pair equations over shifts $(0,t)$, including $t=0$. The left side after summing over $t$ is a squared norm in each horizontal position. Thus

$$
\begin{aligned}
 2pq-2q+2
 &=\sum_{i,x}|b_i\alpha_i(x)+\gamma_i(x)|^2\\
 &=pB-2p+6+2\Re(S_1+S_2)
   +2\Re\sum_i b_i(\bar r_i-1)\alpha_i(0).
\end{aligned}
$$

Cauchy–Schwarz and $|r_i-1|^2=3$ give

$$ [p(B-4p+8)-z]^2\le24 B. $$

For $p\ge19$, necessarily $B=4p-8$. Indeed $B\equiv2\pmod3$. If $B\le4p-11$ the left side is at least $9p^2>24(4p-11)$. If $B\ge4p-5$, then $[p(B-4p+8)-6]^2-24B$ is already positive at $4p-5$ and increases thereafter.

Write $x=2A_1-p-1$, $y=B_1-2p+4$ and $D=L_2-L_1$, all multiples of three. Since the minimum possible product is $(p-2)^2$,

$$ 4p-8=B\ge(p-2)^2\left(\frac1{A_1}+\frac1{A_2}\right),\qquad x^2\le3(p+1). $$

Subtract the two product formulas to obtain

$$ (2x+y-D)(p+1)=6x-2D+E_1-E_2. $$

The right side has absolute value at most $6\sqrt{3(p+1)}+9<3(p+1)$ for $p\ge19$. The left side is a multiple of $3(p+1)$, so both vanish. Now $|6x|\le9$ forces $x=0$, and $|2D|\le3$ forces $D=0$, hence $y=0$. Both products would be $(p+1)(p-2)$, distinct from all three permitted values for $p\ge7$.

For the four smaller dimensions, the following complete Python loop tests the same product identities and compression inequality. It returns the empty list.

```python
from itertools import product

cases = [(1, 0), (4, 0), (4, 3)]
survivors = []
for p in (7, 10, 13, 16):
    for a in range(1, p + 1, 3):
        for (l1, e1), (l2, e2) in product(cases, repeat=2):
            b1, r1 = divmod(p*p - l1*(p-1) + e1, a)
            b2, r2 = divmod(p*p - l2*(p-1) + e2, p+1-a)
            if r1 or r2:
                continue
            total = b1 + b2
            z = 3 * ((l1 == 1) + (l2 == 1))
            if (p*(total-4*p+8)-z)**2 <= 24*total:
                survivors.append((p, a, b1, b2))
print(survivors)
```

## The second shape at seven

After rotations and simultaneous conjugation, take $\gamma_1=1$ and let $\gamma_2$ equal $\omega$ on a three-set $T$, and 1 elsewhere. At every nonzero shift $T$ intersects its translate in one position, because the number of mismatches is four. The products $A_iB_i=|S_i-c_i|^2$ now belong to

$$ A_1B_1\in\{64,43\},\qquad A_2B_2\in\{19,16,7\}, $$

using $c_1=7$ and $c_2=4+3\omega$. We have $A_1+A_2=8$ and $A_i\equiv1\pmod3$. The first product excludes $A_1=7$. If $A_1=1$, then $B_1\ge43$ and the first word alone contributes at least $7B_1+7-2\sqrt{B_1}$ to the vertical compression. This exceeds the available $2pq-2q+2=134$. Thus $A_1=A_2=4$, forcing $B_1=16$, $B_2=4$, $S_1=-1$ and $S_2=-\omega$.

Normalize $a_i=-2$ as in [the seven-point row classification](product119.md#row-factors). It follows that $b_2=-2\omega^2$. Translate the second row and apply a common horizontal unit change so $\alpha_2(0)=1$, $\alpha_2=\omega$ on $\{1,2,4\}$ and $\alpha_2=\omega^2$ on $\{3,5,6\}$. Write $Z(s)=\sum_{x\in T}\alpha_2(x+s)$. The same vertical compression now gives

$$ 134=7B+14+2\Re(S_1+S_2-c_1-c_2)+2\Re\bigl(b_2(\bar\omega-1)Z(0)\bigr). $$

The first three terms sum to 134. The coefficient $b_2(\bar\omega-1)=-2(\omega-\omega^2)$ is imaginary and nonzero. Thus $Z(0)$ is real, so $T$ contains zero, one square and one nonsquare. A square multiplier puts its square at 1. The remaining entry is 3 or 5, since 6 would repeat a difference.

Finally compare the pair equations at shifts $(1,t)$ and $(2,t)$ for any $t\ne0$. The two row autocorrelations are unchanged by doubling the horizontal shift, since 2 is a square and both rows are translates of the two quadratic colorings. All cross terms from a constant column are independent of the horizontal shift. At shift $(s,t)$ the additional cross terms from $T$ are

$$ (\bar\omega-1)\beta_2(-t)Z(-s)
 +(\omega-1)\overline{\beta_2(t)Z(s)}. $$

Their equality at $s=1,2$ requires $|Z(-1)-Z(-2)|^2=|Z(1)-Z(2)|^2$. Direct substitution gives the two sides as $(3,12)$ for $T=\{0,1,3\}$ and $(9,3)$ for $T=\{0,1,5\}$. Neither agrees. This excludes the final shape.
