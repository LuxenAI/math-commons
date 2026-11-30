# A finite-degree lower bound for the Bernoulli Hankel positivity threshold

<!-- digest -->
The first positive integer parameter satisfies $m_*(d)\ge cd-C\sqrt d$, where $c\operatorname{artanh}c=1$ and $C$ is an absolute constant.
The proof makes the degree cost of the [limiting construction](../limiting-ratio/lower.md) explicit by moving conjugate roots a distance proportional to the square root of their position.
The [companion upper bound](finite-upper.md) is $cd+O(d^{3/7}(\log(d+2))^{4/7})$. Together the two bounds give $m_*(d)=cd+O(\sqrt d)$. The size and sign of the actual correction remain open.
<!-- /digest -->

Let $L_m(x^j)=B_{j+1}(m)/(j+1)$, and write $m_*(d)$ for the least integer $m\ge1$ for which $L_m(p^2)>0$ for every nonzero real polynomial of degree at most $d$. Let $c\in(0,1)$ solve $c\operatorname{artanh}c=1$, $h=1/c$, and $A=1-c^2$.

**Theorem.** An absolute constant $C$ satisfies $m_*(d)\ge cd-C\sqrt d$ for every $d\ge1$. The same estimate, with a possibly larger constant, holds for the [real threshold](../real-threshold/README.md#moving-the-endpoint), which differs from $m_*(d)$ by at most one.

## The field and its derivative

Use the measure $\sigma$ from the [lower limiting proof](../limiting-ratio/lower.md#a-compensating-root-distribution), with mass $h-1$, density at most $C/\sqrt{s}$ on $(0,A)$, and Cauchy transform $F(z)=\int (z-s)^{-1}\,d\sigma(s)$. The boundary inequality there says $\Re F(t+i0)\ge g(t)=\log((1-t)/t)$ for $0<t<1$. Set $r=\sqrt{1-A/z}$ on its upper half-plane branch. The explicit field is $F=G-\log(z/(z-1))$ with $G=-2r/c+\log((r+c)/(r-c))$. Differentiation gives
$$
G'=\frac{r}{c z(1-z)},\qquad F'=\frac{r/c-1}{z(1-z)}=-\frac{A}{c z^2(r+c)}.
$$
In $0<\Re z\le1$, $0\le\Im z\le 1$, $|F'(z)|\le C|z|^{-3/2}$ (boundary values from above). Indeed $|r+c|\ge\max(c,|r|)$ as $\Re r\ge0$, and $|r|\ge\sqrt{A/(2|z|)}$ for $|z|\le A/2$. Elsewhere use $|r+c|\ge c$. The last expression for $F'$ extends continuously from above at $A$ and $1$.

## Moving roots a distance proportional to the square root of their position

Set $N=m+1$, $\eta=N^{-1/2}$, and $\ell=\lfloor N(h-1)/2\rfloor$. Take the $\ell$ midpoint quantiles $s_j$ of $\sigma/(h-1)$, and set
$$P_N(x)=\prod_j\big((x-Ns_j)^2+4N^2\eta^2s_j\big).$$
All nodes are in $(0,A)$. The logarithmic derivative at $Nt$ is $(2/N)\sum_j K_t(s_j)$ where
$$K_t(s)=\frac{t-s}{(t-s)^2+4\eta^2s}.$$
We claim, uniformly for $0<t<1$ and all sufficiently large $N$,
$$
t\left[\frac{2}{N}\sum_jK_t(s_j)-g(t)\right]\ge-C\left(\eta+\frac1{N\eta}\right). \tag{1}
$$

For $t\ge4\eta^2$, put $z=t-2\eta^2+iv$ with $v=2\eta\sqrt{t-\eta^2}$. As functions of $s$,
$$K_t(s)=\Re\frac1{z-s}-\frac{2\eta^2}{v}\Im\frac1{z-s}\ \ge\ \Re\frac1{z-s}.$$
The segment from $t+i0$ to $z$ has length $2\eta\sqrt t$ and real part at least $t/2$. Integrating the bound on $F'$ along it yields $\int K_t\,d\sigma\ge g(t)-C\eta/t$. Moreover $\sup|K_t|+\mathrm{Var}_{[0,A]} K_t\le C/(\eta\sqrt t)$, since $2\eta^2/v\le1$ and the derivative of the Cauchy kernel has absolute integral at most $\pi/v$ on the entire real line.

For $t\le4\eta^2$, the negative contribution to the integral of $K_t$ occurs only for $s>t$. On $t<s<2t$, $|K_t|\le1/(4\eta\sqrt{s})$ by $u/(u^2+a^2)\le1/(2a)$ for $u\ge0$. The density bound gives an integral $O(1/\eta)=O(1/\sqrt t)$. On $s\ge2t$, $|K_t|\le2/s$, again giving $O(1/\sqrt t)$. Since $\sqrt t\log(1/t)$ is bounded, $t(\int K_t\,d\sigma-g(t))\ge-C\sqrt t\ge-C'\eta$. Also $\sup|K_t|\le C/t$: for $s\notin[t/2,2t]$ use $1/|t-s|$, and inside use $1/(4\eta\sqrt{s})$. Its derivative is a rational function with numerator of degree at most two and positive denominator. It therefore has at most three monotonicity intervals, giving $\mathrm{Var}K_t\le6\sup|K_t|$.

For any bounded-variation integrand $f$, the midpoint-quantile probability measure has distribution function within $1/(2\ell)$ of the true law. Integration by parts and $|2\ell/N-(h-1)|<2/N$ yield quadrature error at most $C(\sup|f|+\mathrm{Var}f)/N$ against the unnormalized $\sigma$. For large $t$ its product with $t$ is at most $C\sqrt{t}/(N\eta)\le C/(N\eta)$, and for small $t$ at most $C/N$. This proves (1).

## The degree cost of failure

Take $k=\lceil K\sqrt N\rceil$ with $K$ large enough. By (1),
$$(k+1/2)/(Nt)+P_N'(Nt)/P_N(Nt)\ge g(t).$$
Integrate from $x$ to $x+1$ in unscaled units for $0<x<m$, using the decrease of $g$. Apply the [discrete-primitive argument](../limiting-ratio/lower.md#finite-polynomial-witnesses) to
$$Q(x)=x^{2k+1}P_N(x)^2\prod_{i=0}^m(x-i)^2$$
and factor $\prod_{i=0}^{m-1}(x-i)^2$ out of $\Delta Q(x)=Q(x+1)-Q(x)$. The remaining expression is
$$
(x+1)^{2k+3}P_N(x+1)^2-(x-m)^2x^{2k+1}P_N(x)^2.
$$
The integrated inequality gives its nonnegativity on $(0,m)$ because $g((x+1)/N)=\log((m-x)/(x+1))$. For $x\ge m$ each quadratic of $P_N$ increases as $x$ goes to $x+1$ for sufficiently large $m$, since its center is at most $NA<m$. Use $x+1\ge |x-m|$ here. On $x\le-1$ each quadratic decreases because its center is positive. Use $|x+1|\le|x|$ and $|x+1|\le|x-m|$ there. For $-1<x<0$, $Q(x)\le0\le Q(x+1)$. Continuity covers the endpoints.

The Bernoulli primitive identity gives $L_m(\Delta Q)=Q(m)-\int_0^1 Q=-\int_0^1 Q<0$, since $Q$ is strictly positive on $(0,1)$. Factoring the globally nonnegative polynomial $\Delta Q$ into conjugate pairs and real zeros of even multiplicity writes it as a sum of two real squares of degrees at most $D=(\deg Q-1)/2=N+k+2\ell\le hN+C\sqrt N$. At least one has negative Bernoulli value. Choosing $m=\lfloor cd-K'\sqrt d\rfloor$ with $K'$ sufficiently large gives $D\le d$, so $H_d(m)$ fails positive definiteness. Integer steps add a positive semidefinite rank-one matrix, hence $m_*(d)>m$, as claimed. Enlarge constants for finitely many small degrees.


## Exact checks

Run `python3 -I -B check_lower.py` from this directory. The checker verifies the field derivative identity, the shifted-kernel formula and the logarithmic derivative with rational inputs. It also certifies a polynomial with two distinct conjugate-pair heights at $m=24$ by exact interval signs and direct Bernoulli moment evaluation. The illustrative rational nodes are chosen for exact reproduction. The theorem uses midpoint quantiles and the uniform estimates above.
