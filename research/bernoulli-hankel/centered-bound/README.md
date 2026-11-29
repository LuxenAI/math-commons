# A uniform bound on the centered Bernoulli correction

For every $d\ge14$, take the least odd integer $a\ge17(d+1)/25$ and set $b=a/2$. The correction in [the threshold reduction, §3](../threshold/README.md#3-a-reduction-of-the-case-m--d1) satisfies

$$
|R_b(p^2)|<\tfrac13\int_0^a p(x)^2\,dx
\qquad (0\ne p\in\mathbb R[x],\ \deg p\le d).
$$

This controls the first of the two estimates proposed in that reduction. For $m=d+1$, the remaining sufficient condition is the following single sampling inequality, with $k=(a+1)/2$:

$$
\int_b^a p^2 \ \le\ 2\int_0^b p^2+3\sum_{j=k}^{d}p(j)^2. \tag{1}
$$

Indeed $k\le d+1$ and $b=k-1/2$. The [junction identity](../README.md#1-three-identities) gives $L_{d+1}(p^2)=\int_0^b p^2+\sum_{j=k}^d p(j)^2+R_b(p^2)$. The strict correction bound and (1) give strict positivity. The auxiliary integration endpoint $a$ is a real parameter; only the junction $b$ must be a half-integer. An all-degree proof of (1) is open. The range $d<14$ for the original positivity question is already covered by the exact staircase in the threshold note.

A subsequent [all-degree proof of Bernoulli positivity](../shifted-sums/README.md) uses an averaging identity and leaves the sampling inequality (1) open.

A separate [finite certificate](finite-certificates.md) proves the original positivity target for every degree through 1024 and tests (1) at six powers of two through 1024.

## A bound for every interval

Write $w(t)=(e^{2\pi t}+1)^{-1}$, $R_b(q)=-2\int_0^\infty\operatorname{Im}q(b+it)w(t)\,dt$, and let $\Theta_d(a)$ be the supremum of $|R_{a/2}(p^2)|/\int_0^a p^2$ for nonzero real $p$ of degree at most $d$. For any $a>2(d+1)/\pi$ we claim

$$
\Theta_d(a)\le \frac{3}{16}\operatorname{artanh}\!\frac{2(d+1)}{\pi a}
 +\frac{3\,\mathbf1_{d\ {\rm even}}}{8\pi a}. \tag{2}
$$

Expand $p$ in the orthonormal polynomials $\phi_n(x)=\sqrt{(2n+1)/a}\,P_n(2x/a-1)$ on $[0,a]$, where $P_n(1)=1$. Put $u=\operatorname{arsinh}(2t/a)$ and $Y_n(u)=i^{-n}P_n(i\sinh u)$. The real functions $Y_n$ and their derivatives are nonnegative on $u\ge0$. In fact the Legendre recurrence becomes $(n+1)Y_{n+1}=(2n+1)\sinh(u)Y_n+nY_{n-1}$, starting from $1,\sinh u$. The Legendre equation gives

$$
Y_n''+\tanh(u)Y_n'=n(n+1)Y_n.
$$

For $\lambda=\sqrt{n(n+1)}>0$, variation of constants for $Y_n''-\lambda^2Y_n=-\tanh(u)Y_n'$ yields
$Y_n(u)\le Y_n(0)\cosh(\lambda u)+Y_n'(0)\sinh(\lambda u)/\lambda$. The convolution kernel $\sinh(\lambda(u-v))/\lambda$ on $0\le v\le u$ is nonnegative. The case $n=0$ gives $Y_0=1$. [Legendre equation](https://dlmf.nist.gov/18.8) · [Orthogonality](https://dlmf.nist.gov/18.3) · [Recurrences and derivatives](https://dlmf.nist.gov/18.9)

Set $g_j=\binom{2j}j/4^j$. For $n=2j$ the initial data are $(g_j,0)$, and for $n=2j+1$ they are $(0,(2j+1)g_j)$. These follow from $P_{2j}(0)=(-1)^jg_j$ and $P_n'(0)=nP_{n-1}(0)$. The squared initial amplitudes, after multiplication by $2n+1$, are

$$
A_j=(4j+1)g_j^2,\qquad B_j=(4j+3)\frac{2j+1}{2j+2}\,g_j^2.
$$

Here $A_j<B_j\le B_0=3/2$. The first inequality follows by subtraction, and the ratio $B_{j+1}/B_j$ is $(4j+7)(2j+3)(2j+1)/[(4j+3)(2j+4)(2j+2)]$, whose denominator exceeds the numerator by three.

At $x=a/2+it$ the even basis vectors are real and the odd ones imaginary. Let $K_e,K_o$ denote the sums of $|\phi_n(x)|^2$ for the even and odd indices respectively. If $e,o$ are the Euclidean norms of the corresponding coefficient vectors, then $|\operatorname{Im}p(x)^2|\le2eo\sqrt{K_e K_o}$. Using $2eo\le\int_0^a p^2$ and $2\sqrt{K_eK_o}\le K_e+K_o$ gives

$$
\Theta_d(a)\le\int_0^\infty (K_e+K_o)w(t)\,dt.
$$

In $K_e$ the preceding estimate gives a factor $\cosh^2(\lambda u)$, and in $K_o$ a factor $\sinh^2(\lambda u)$, each with prefactor at most $3/(2a)$. Use $u\le2t/a$ and $\lambda\le n+1/2$, then expand both squares. The alternating constant sums to $\mathbf1_{d\ {\rm even}}$. Thus

$$
K_e+K_o\le\frac{3}{4a}\left[\sum_{n=0}^d
\cosh\!\left(\frac{4(n+1/2)t}{a}\right)+\mathbf1_{d\ {\rm even}}\right].
$$

For each $t$, convexity bounds the summand by the integral of $\cosh(4xt/a)$ over $[n,n+1]$. Bound $w(t)\le e^{-2\pi t}$ and integrate the nonnegative terms in either order. For $s<2\pi$ the Laplace integral of $\cosh(st)$ equals $2\pi/((2\pi)^2-s^2)$. Its integral over $0\le x\le d+1$ with $s=4x/a$ is $(a/4)\operatorname{artanh}(2(d+1)/(\pi a))$. This proves (2).

For the stated odd choice of $a$, $d\ge14$ implies $a\ge11$. Using $\pi>3.14$, the argument of $\operatorname{artanh}$ is at most $50/(17\cdot3.14)$. Its inverse hyperbolic tangent is less than $343/200$, since the degree-14 Taylor lower bound for $e^{343/100}$ exceeds $(1+r)/(1-r)$ at that upper argument $r$. Substitution into (2) gives an upper bound below $1/3$ by rational arithmetic.

## Where the centered estimate breaks down

The growth transition suggested in [the threshold note](../threshold/README.md#3-a-reduction-of-the-case-m--d1) also holds for the correction norm itself. If $a_d/d\to c>0$, then

$$
\lim_{d\to\infty}\frac{\log\Theta_d(a_d)}{d}=
\max_{s\ge0}\left[2\operatorname{arsinh}(2s/c)-2\pi s\right]. \tag{3}
$$

For the upper bound retain $u=\operatorname{arsinh}(2t/a_d)$ inside the hyperbolic functions above. Then $K_e+K_o\le 3(d+1)e^{(2d+1)u}/(2a_d)$. Set $t=ds$. On compact intervals the exponent divided by $d$, including the bound $w(t)\le e^{-2\pi t}$, converges uniformly to the expression in (3). For large $d$ and all sufficiently large $s$, $(2+1/d)\operatorname{arsinh}(2ds/a_d)\le3\operatorname{arsinh}(4s/c)\le\pi s$. The tail starting at $M$ is thus bounded by a polynomial prefactor times $e^{-\pi Md}$. Integrating on the compact interval gives the upper rate.

For the lower bound take $p(x)=T_d(2x/a_d-1)+T_{d-1}(2x/a_d-1)$, with $T_j$ the Chebyshev polynomial of the first kind. Its squared norm is at most $4a_d$. In $T_j(i\sinh u)$ the factor multiplying $i^j$ is $\cosh(ju)$ for even $j$ and $\sinh(ju)$ for odd $j$, by the cosine formula for $T_j$. Hence $\operatorname{Im}p(a_d/2+it)^2$ has one sign, with magnitude twice a product of these two factors. For each fixed $s>0$, integrate on $ds\le t\le ds+1$. Both factors increase in $t$, and $w(t)\ge e^{-2\pi(ds+1)}/2$ there. Since $\operatorname{arsinh}(2ds/a_d)\to\operatorname{arsinh}(2s/c)>0$, the resulting lower exponential rate is at least $2\operatorname{arsinh}(2s/c)-2\pi s$. Taking the supremum, including $s\downarrow0$, gives (3). [Chebyshev cosine formula](https://dlmf.nist.gov/18.5)

The maximized function is concave, has value zero at the origin and derivative $4/c-2\pi$ there. The rate is positive precisely for $c<2/\pi$. For $c>2/\pi$ equation (2) gives a uniform bound along the sequence for large $d$. At $c=2/\pi$ equation (3) gives only the exponential rate. These are statements about the centered correction; the asymptotic positivity threshold for $H_d$ remains open.

## Exact checks

Run `python3 -I -B check.py` in this directory. The checker verifies the rational cutoff and tests both $\int_0^a p^2\pm3R_b(p^2)>0$ and the strict form of (1) in degrees $12,16,20,24,28,32$. It applies fraction-free elimination to exact rational Hankel forms. In the monomial variable $z=2(x-b)$ the error moment is $(1-2^n)B_{n+1}/(n+1)$, by the midpoint identity on translating a monomial. The checker compares this with direct evaluation of $2^n B_{n+1}(1/2)/(n+1)$. These finite sampling tests leave (1) open in arbitrary degree.
