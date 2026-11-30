# A quadratic cutoff for Zhang's two-parameter Eulerian matrices

**Theorem.** Fix positive integers $b,d$. Among the first $K\ge2$ columns of Zhang's matrix $T_{b,d}$, take any $s$ columns and $s$ consecutive rows starting at its one-based row $n$. If $n-1\ge8(K+b+d)^2$, the determinant is positive. It increases strictly on a one-row shift, with one exception. The single first column is constant when $d=1$. In particular this replaces $C_{b,d}K^3\log K$ by an explicit quadratic sufficient bound for the initial minors in Zhang's Theorem 3.4.1. The row parameter in the bound here is $n-1$. Zhang states the order in terms of $n$. [Zhang, dissertation, (3.13) on p. 37, Theorem 3.4.1 on p. 45, discussion on p. 51](https://doi.org/10.7274/28786115.v1)

The [quasilinear estimate](quasilinear.md) further improves the dependence on $K$ using the same generating series.

## From the recurrence to a positive identity

Put $T_u(i)=T_{b,d}(u+1,i+1)$, so both $u$ and $i$ start at zero. Zhang's (3.13) becomes
$$
T_{u+1}(i)=(i+d)T_u(i)+(u+1-i+b)T_u(i-1),\qquad T_0(i)=\mathbf1_{i=0}.
$$
Entries outside $0\le i\le u$ vanish. The coefficients attached to nonzero entries on this support are positive. Let $A_u(z)=\sum_iT_u(i)z^i$, $B=b+d$, and $G_u(z)=A_u(z)/(1-z)^{u+B}$, all taken as formal series. Multiplication of the recurrence by $z^i$ and summation give
$$
A_{u+1}=(d+(u+b)z)A_u+z(1-z)A'_u.
$$
Substituting the definition of $G_u$ cancels the terms in $u$, giving $G_{u+1}=(d+z\,\partial_z)G_u$. Since $G_0=(1-z)^{-B}$, coefficient extraction gives the identity
$$
 c_j x_j^u=\sum_{i=0}^j \binom{u+B+j-i-1}{j-i} T_u(i),\qquad
 c_j=\binom{B+j-1}{j},\quad x_j=d+j. \tag{1}
$$
This proves the normalization directly from the recurrence.

For $j\ge1$ compare the sum over $i<j$ with (1) at $j-1$. Where $\ell=j-i\ge1$, the ratio of the two binomial weights is $(u+B+\ell-1)/\ell\le u+B$. All summands are nonnegative. Also $c_{j-1}/c_j=j/(j+B-1)\le1$. Therefore
$$
 0\le 1-\frac{T_u(j)}{c_j x_j^u}
 \le (u+B)\left(1-\frac1{x_j}\right)^u .
$$
For $j=0$ the error is zero by (1).

## Controlling the determinant

Set $t=n-1$ and $L=K+B$. Divide each selected column $j$ by $c_j x_j^t$. Each resulting entry in row $a=0,\ldots,s-1$ differs from $W_{a,j}=x_j^a$ by at most $\eta x_j^a$, where $\eta=(t+L)(1-1/L)^t$. The distinct nodes are positive, are separated by at least one, and satisfy $x_j\le L$. The inverse-Vandermonde estimate in [the ordinary case](strip.md) therefore gives
$$
 \|W^{-1}H\|_1\le \eta(4L)^{s-1}/(s-1)! <1/(5L)
 \qquad(t\ge8L^2),
$$
where $H$ is the perturbation. Indeed the left side is at most $(t+L)e^{-t/L}e^{4L}$, decreasing throughout this range, and $5L(8L^2+L)\le45L^3<e^{4L}$ for $L\ge2$. The normalized determinant is strictly between $2\det W/3$ and $4\det W/3$. Under a one-row shift the discarded column factors grow by $\prod_j x_j\ge2$, except for the first column alone when $d=1$. This proves the theorem.

**Real parameters.** Positivity of the tail also holds for every fixed real $b,d>0$. The same generating series works with the coefficients of $(1-z)^{-v}$ given by the rising factorial $(v)_h/h!$. Put $C=\max(1,1/(b+d))$ and $L=\lceil K+b+d+C\rceil$. Now $c_{j-1}/c_j\le C$, and for $u+B\ge1$ the binomial-weight ratio is still at most $u+B$. Accordingly the bound on $\|W^{-1}H\|_1$ acquires a factor $C\le L$. The inequality $45L^4<e^{4L}$ holds for $L\ge2$ and proves the same positivity cutoff $t\ge8L^2$. When $d\ge1$, every product of two or more distinct nodes is at least two and the same strict growth holds. In a single selected column the proof applies when $x_j\ge2$, while the first column is exactly $d^t$. For $0<d<1$ the first column decreases, so the positivity conclusion for that parameter range has been stated separately.

Reproduce the finite rational examples with the [exact checker](check_generalized.py). The all-parameter statement follows from the argument above.
