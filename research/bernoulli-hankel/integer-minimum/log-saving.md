# A growing gap between the degree and the sufficient integer threshold

Let $m_*(d)$ be the smallest positive integer for which the Bernoulli Hankel matrix $H_d(m)$ is positive definite. With natural logarithms, for every
$$
0<c<\frac{3}{8\log 192}
$$
one has $m_*(d)\le d-\lfloor c\log d\rfloor$ for all sufficiently large $d$. In particular one may take $c=1/16$. This is an upper bound on the required sample count. The conjectured linear-order threshold remains open.

## An explicit sufficient condition

Set $k=m-1$, $R=d-k$, $H=\sum_{i=1}^{2m-1}1/i$, $L=1/8$, $J=1+6^R$, and $\eta=256J^2 R/(6m)$. Suppose $1\le R\le m$ and $J\le m$. Then $H_d(m)\succ0$ if
$$
\eta<1,\qquad \frac{\eta}{1-\eta}<\frac{L e^{-2LH}}{(R+1)^2(4/L)^{2R}}. \tag{1}
$$

Use the [shifted-sum averaging identity](../shifted-sums/README.md) at $N=m-u$, $0<u<1$. The monic orthogonal polynomials for $S_N$ have nonzero signed squared norms $h_\ell(N)$ given by [the determinant ratios](../shifted-sums/diagonal.md). The first $k+1$ norms are positive for these $N$, while the remaining $R$ need estimates. All sums and polynomial identities below involve only finitely many coefficients when applied to a fixed test polynomial $p$.

### Projection onto a high-degree grid polynomial

Write $x^{\underline a}$ and $x^{\overline a}$ for falling and rising products, with empty product one, and $b_s(x)=x^{\overline s}/s!$. Let $F=\Delta^kp/k!=\sum_{s=0}^R f_s b_s$, where $\Delta p(x)=p(x+1)-p(x)$. If $F=0$, every translated nonzero $p$ has degree below $k$, hence gives a strictly positive integrand. Otherwise $F$ is a nonzero polynomial of degree at most $R$. The coefficient $c_{k+j}$ of the monic orthogonal polynomial of degree $k+j$ in $p(x+u)$ is
$$
c_{k+j}(u)=\frac{k!}{(k+j)!}\sum_{s=j}^R f_s\,\rho_{k+j,s-j}\,b_{s-j}(u+j),\qquad
\rho_{\ell,a}=\frac{(\ell+1)^{\overline a}}{(2\ell+2)^{\overline a}}. \tag{2}
$$

Here is a derivation that also justifies using (2) at noninteger lengths. First take integer $N>\ell$. The monic degree-$\ell$ polynomial
$$
P_{\ell,N}=\frac{\ell!}{(2\ell)!}\Delta^\ell[x^{\underline\ell}(x-N)^{\underline\ell}]
$$
is orthogonal to lower degrees: in summation by parts all boundary terms vanish because the bracket vanishes at $0,\ldots,\ell-1$ and $N,\ldots,N+\ell-1$. The transferred difference is $\Delta^\ell p(y)$ at $0\le y\le N-1-\ell$. More explicitly its weight there, up to a positive normalizing constant, is
$\binom{y+\ell}{\ell}\binom{N-1-y}{\ell}$. Testing against the monic polynomial $x^\ell$ gives the coordinate
$$
c_\ell=\frac1{\ell!}\,\mathbb E\big[\Delta^\ell p(u+Y)\big]
$$
under these normalized weights. If $M=N-1-\ell$, Vandermonde convolution gives $\mathbb E\binom Ya=\binom Ma\rho_{\ell,a}$: multiply the first weight by $\binom ya$, use $\binom ya\binom{y+\ell}\ell=\binom{\ell+a}a\binom{y+\ell}{\ell+a}$, then sum. Thus, in formal powers of $v$,
$$
\mathbb E(1+v)^Y=\int_0^1(1+t v)^M\,d\mu_\ell(t),
$$
where $\mu_\ell$ has density proportional to $t^\ell(1-t)^\ell$ on $[0,1]$. Its $a$th moment is $\rho_{\ell,a}$ by the beta integral. Each coefficient on the right is a polynomial in $N$. The coordinate formula on the left is a ratio of polynomials, whose possible poles occur only at singular lower moment matrices. Equality on all sufficiently large integers therefore extends to the real lengths considered here.

Now take $\ell=k+j$, so $M=-u-j$. In the expectation for $c_\ell$, apply $\Delta^j$ to $F$. To evaluate on $b_s$, use the generating series $\sum_{s\ge0} b_s(x)z^s=(1-z)^{-x}$. The difference $\Delta^j$ multiplies this by $(z/(1-z))^j$. Substitution of $v=z/(1-z)$ above then gives
$$
(1-z)^{-u}\left(\frac z{1-z}\right)^j
\int_0^1\left(1+\frac{t z}{1-z}\right)^{-u-j} d\mu_\ell(t)
=z^j\int_0^1(1-(1-t)z)^{-u-j}d\mu_\ell(t).
$$
Coefficient comparison and symmetry of $\mu_\ell$ give (2).

### All higher coordinates from one polynomial

Let $Q(u)=c_k(u)=\sum_s f_s\rho_{k,s} b_s(u)$, nonzero because all $\rho_{k,s}>0$. On polynomials of degree at most $R$, put $(EP)(x)=x\Delta P(x)$. The rising basis diagonalizes this operator: $E b_s=s b_s$ and $\Delta^j b_s(x)=b_{s-j}(x+j)$ when $s\ge j$, zero otherwise. Division of the two beta-moment products in (2) gives
$$
\frac{\rho_{k+j,s-j}}{\rho_{k,s}}
=\frac{(2m)^{\overline{2j}}}{m^{\overline j}(2m+s)^{\overline j}}.
$$
Consequently the following identity holds as a polynomial in $u$:
$$
\frac{(k+j)!}{k!}c_{k+j}
=\frac{(2m)^{\overline{2j}}}{m^{\overline j}}
\Delta^j\!\left[\prod_{i=0}^{j-1}(2m+i+E)^{-1}\right]Q. \tag{3}
$$

Equip this polynomial space with the supremum norm on $[0,1]$. For $x\in[1,2]$ the Chebyshev extrapolation inequality gives $|P(x)|\le 6^R\|P\|_\infty$. In detail, for any polynomial $T$ bounded by one on $[-1,1]$ and $y>1$, $|T(y)|\le T_R(y)$, where $T_R$ is the degree-$R$ Chebyshev polynomial. Otherwise an appropriate multiple of $T$ of modulus less than one subtracted from $T_R$ would have a zero in each interval between its $R+1$ alternating extrema and an extra zero at $y$. Scaling gives $1\le y=2x-1\le3$ and $T_R(y)\le (2y)^R$. Thus $\|\Delta\|\le J$ and $\|E\|\le J$. When $J\le m$, each inverse in (3) has norm at most $1/m$ by its convergent geometric series. Also $(2m)^{\overline{2j}}/m^{\overline j}\le16^j m^j$ because $j\le R\le m$. With $X=\|Q\|_\infty>0$ this proves
$$
|c_{k+j}(u)|\le\frac{k!}{(k+j)!}(16J)^j X \qquad (0\le u\le1).
$$

### Comparing the positive mode to the signed tail

Set $w(u)=h_k(m-u)/h_k(m)=\prod_{i=1}^{2m-1}(1-u/i)$. On $[0,L]$, $w(u)\ge e^{-2LH}$ because $\log(1-t)\ge-2t$ for $0\le t\le1/2$. The normalized shifted Legendre basis gives
$$
X\le\frac{R+1}{\sqrt{L}}(4/L)^R\|Q\|_{L^2[0,L]}.
$$
Indeed at each $x\in[0,1]$, the transformed point $y=2x/L-1$ lies in $[-1,2/L]$. Legendre polynomials obey $|P_n(y)|\le1$ on $[-1,1]$ and $|P_n(y)|\le(2y)^n$ for $y\ge1$ by their Laplace integral. Cauchy–Schwarz on the orthonormal basis and $\sum_{n=0}^R(2n+1)=(R+1)^2$ give the displayed estimate. Therefore the contribution of mode $k$, divided by $h_k(m)$, is at least
$$
\int_0^1w Q^2\ \ge\ X^2\frac{L e^{-2LH}}{(R+1)^2(4/L)^{2R}} .
$$

Direct division of the signed norm products gives
$$
\left(\frac{k!}{(k+j)!}\right)^2 \frac{|h_{k+j}(N)|}{h_k(N)}
=\prod_{i=1}^j\frac{|N^2-(k+i)^2|}{4(4(k+i)^2-1)}
\le\left(\frac R{6m}\right)^j .
$$
Each $x=k+i\ge m$ has $0\le x-N\le i\le R$, $x+N\le2x$ and $4(4x^2-1)\ge12x^2$. Since $w\le1$, (3) now bounds the sum of the absolute contributions of all higher modes divided by $h_k(m)$ by $X^2\sum_{j=1}^R\eta^j\le X^2\eta/(1-\eta)$ when $\eta<1$. All lower modes have positive norms. Condition (1) gives strict positivity of the averaged form for every nonzero $p$.

### Consequence for the minimum

Fix $0<c<3/(8\log192)$ and put $m=d-\lfloor c\log d\rfloor$. As $d\to\infty$, $R=c\log m+O(1)$ and $H\le1+\log(2m)$. In particular $1\le R\le m$, $J\le m$, and $\eta=m^{-1+2c\log6+o(1)}\to0$. The right side of (1) is bounded below by $m^{-2L-2c\log(4/L)+o(1)}$. The chosen constant gives $2L+2c\log(24/L)<1$ at $L=1/8$. Thus (1) holds for all sufficiently large degrees.

The standard-library [exact checker](projection_check.py) reconstructs the monic basis independently by Gram–Schmidt at fractional lengths. It compares both (2) and (3) against the actual signed inner-product projections.
