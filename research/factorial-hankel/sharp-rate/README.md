# The sharp order of the factorial Hankel gap

<!-- digest -->
Replace the top-left entry of $(((i+j)!)^2)_{0\le i,j\le n}$ by $a$, and denote the unique zero of its determinant by $a_n$. There are absolute constants $0<c<C<\infty$ such that, for all sufficiently large $n$,
$$
c\,\frac{\log\log n}{(\log n)^2}
\le 1-a_n\le
C\,\frac{\log\log n}{(\log n)^2}.
$$
This establishes the order suggested in the [original proof, §7](../README.md#7-remarks). The multiplicative asymptotic constant remains open. [Original question](https://mathoverflow.net/questions/426204/determinant-of-hankel-matrix-with-a-n-n2)
<!-- /digest -->

## The two weights

For a weight $u$ on the line let $\Lambda_m(u)$ be the minimum of $\int p^2u$ over real polynomials of degree at most $m$ satisfying $p(0)=1$. The Schur complement and the change of variable $x=t^2$ give $1-a_n=\Lambda_{2n}(w)$ for $w(t)=2|t|K_0(2|t|)$. Indeed $\int t^{2k}w(t)\,dt=(k!)^2$ and taking the even part of a polynomial preserves its value at zero and can only decrease the norm. [Moment derivation](../README.md#2-reduction-to-a-symmetric-weight-on-the-line)

Use the probability density $v(t)=1/\cosh(\pi t)$. Its orthonormal polynomials $p_k$ satisfy $p_0=1$, $p_{-1}=0$ and
$$
t p_k=\tfrac{k+1}{2}p_{k+1}+\tfrac{k}{2}p_{k-1}.
$$
This is the symmetric Meixner–Pollaczek recurrence at parameter $1/2$, with $\phi=\pi/2$. For small $r=|t|$, $w(t)\asymp r\log(e/r)$, while at infinity $w(t)\asymp \sqrt r\,e^{-2r}$. We use $v$ for a lower comparison and its dilation $v(t/\pi)$ for an upper comparison. [Model and normalization](../README.md#4-the-model-weight-πcoshπt) · [Bessel function near zero](https://dlmf.nist.gov/10.30.E3) · [Bessel function at infinity](https://dlmf.nist.gov/10.40.E2)

Write $H_j=\sum_{k=1}^j 1/k$, $H_0=0$, $L=H_{n+1}$ and $\ell=\log(eL)$. Put
$$
g_j=4^{-j}\binom{2j}{j},\qquad h_j=((2j+1)g_j)^{-1}.
$$
The central binomial estimates give $1/[4(j+1)]\le g_j^2\le 1/(j+1)$ and $h_j^2\le4/(j+1)$. For example, the lower estimate follows from Wallis, and the upper follows by induction using $g_{j+1}/g_j=(2j+1)/(2j+2)$. In particular $G_n=\sum_{j=0}^n g_j^2\le L$.

## Lower bound: how little mass can a polynomial put outside the origin?

Normalize consecutive even and odd polynomials by
$$
U_j=(-1)^jp_{2j}/g_j,\qquad V_j=(-1)^jp_{2j+1}/h_j .
$$
Then $U_0=1$, $V_{-1}=0$ and the three-term recurrence gives
$$
V_j=V_{j-1}+2t g_j^2U_j,\qquad U_{j+1}=U_j-2t h_j^2V_j.
$$
Each shear multiplies the maximum norm of the pair by at most $1+2|t|g_j^2$ or $1+2|t|h_j^2$. Their product through $j=n$ is bounded by $\exp(10|t|L)$. Consequently the diagonal evaluation kernel satisfies
$$
K_{2n}(t,t)=\sum_{k=0}^{2n}p_k(t)^2\ \le\ 5 L\exp(20|t|L).
$$
At zero the shears give $p_{2j}(0)=(-1)^jg_j$, $p_{2j+1}(0)=0$. Thus every admissible $p$ has $\|p\|_v^2\ge 1/G_n\ge1/L$ by Cauchy–Schwarz.

Set $a=1/(100L)$. Evaluation in the same orthonormal basis gives $|p(t)|^2\le K_{2n}(t,t)\|p\|_v^2$. Since $v\le1$, the interval $[-a,a]$ contains at most $10aL e^{20aL}\|p\|_v^2<\tfrac12\|p\|_v^2$. For $|t|\ge a$ we have $w(t)/v(t)\ge c_1a\log(e/a)$ with an absolute $c_1>0$: near zero use the monotonicity of $r\log(e/r)$ for $0<r\le1$, and away from zero use positivity, continuity and $w/v\to\infty$. Integrating off the interval now gives $\int p^2w\ge c_2\ell/L^2$ uniformly over the admissible polynomials.

## Upper bound: one polynomial with two small norms

Let $b_j=(L-H_j)/L$ for $0\le j\le n+1$ and
$$
Q=\sum_{j=0}^n b_jp_{2j}(0)p_{2j}.
$$
Then $b_{n+1}=0$ and $b_j-b_{j+1}=1/[L(j+1)]$. Moreover $\sum_{j=0}^n b_j/(j+1)=(L^2+\sum_{k=1}^{n+1}k^{-2})/(2L)$ by summing over $1\le k\le r\le n+1$. Hence $Q(0)=\sum b_jg_j^2\ge L/8$, while $\|Q\|_v^2=\sum b_j^2g_j^2\le L$.

Only odd coefficients occur in $tQ$. Its coefficient at $p_{2j+1}$ is $\frac{2j+1}{2}p_{2j}(0)(b_j-b_{j+1})$, including $j=n$ because the taper ends at zero. This cancellation follows by evaluating the recurrence for $p_{2j+1}$ at zero. Thus
$$
\|tQ\|_v^2=\sum_{j=0}^n \frac{(2j+1)^2g_j^2}{4L^2(j+1)^2}\le \frac1L .
$$
For $q=Q/Q(0)$ we obtain $q(0)=1$, $\|q\|_v^2\le64/L$ and $\|tq\|_v^2\le64/L^3$ simultaneously.

There is an absolute $C_1$ such that
$$
w(t)\le C_1\ell\,(L^{-1}+Lt^2)\,v(t/\pi) .
$$
For $r\le1/L$ use $r\log(e/r)\le\ell/L$. For $1/L\le r\le1$ use $r\le Lr^2$ and $\log(e/r)\le\ell$. On $r\ge1$ the ratio $w(t)/v(t/\pi)$ is bounded since $v(t/\pi)=1/\cosh t$ has the slower exponential tail. Continuity gives the same estimates on any compact transition interval. Test the minimum with $p(t)=q(t/\pi)$. The two integrals against $v(t/\pi)$ acquire factors $\pi$ and $\pi^3$ after rescaling the variable, giving $\int p^2w\le C_2\ell/L^2$. Together with the lower bound and $H_{n+1}\sim\log n$, this proves the claimed order.

## Reproduction and scope

Run `python3 -I -B check.py` in this directory. It checks the signed shear equations and both norms of the tapered trial polynomial against a direct moment calculation in rational arithmetic. The proof covers all sufficiently large degrees without extrapolating from that check. This note does not settle priority for the rate or determine an equivalent with a leading constant.
