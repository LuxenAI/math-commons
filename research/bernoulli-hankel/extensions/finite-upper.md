# A finite upper bound for the Bernoulli–Hilbert positivity threshold

<!-- digest -->
Let $c\operatorname{artanh}c=1$, $0<c<1$. We obtain $m_*(d)\le cd+O(d^{3/7}\log(d+2)^{4/7})$ by smoothing the two ends of the dual test on different scales. Together with the [finite lower bound](finite-lower.md), this yields $m_*(d)=cd+O(\sqrt d)$.
<!-- /digest -->

## The mesh estimate

Suppose $m\ge1$ is an integer at which $H_d(m)$ fails positive definiteness, with $d\le2m$. From the [finite mesh argument, first two sections](../limiting-ratio/finite-upper.md) take a nonconstant polynomial $P$ of degree $n\le2d+1$ such that $P(mx)$ has at least two distinct real zeros inside every unit mesh cell $[j/m,(j+1)/m]$, $0\le j<m$. Its normalized logarithm $U=(2m)^{-1}\log|P(mx)|$ satisfies for any smooth nonnegative test $\phi$ compactly supported in $(0,1)$
$$
-\int_0^1 U\phi'\ge -C\frac{\log(m+1)}m\|\phi'\|_\infty.
\tag{1}
$$
The constant is uniform under $d\le2m$. The preceding proof constructs $P$ and establishes (1) without choosing a test. Our change is the choice of test.

## Two endpoints on different scales

Set $A=1-c^2$. Choose independent random variables $a$ and $B$ with smooth probability densities of fixed shape, scaled respectively to $(\lambda,2\lambda)$ and $(A-\eta,A+\eta)$, where $\lambda=\eta^2$ and $\eta>0$ is sufficiently small depending only on $A$. Write $b_\eta$ for the density of $B$. For $u=x-a$ define
$$
\phi(x)=\mathbb E\!\left[\mathbf1_{0<u<B}\sqrt{\frac{u}{B-u}}\right],\quad
T(x)=\mathbb E\!\left[\mathbf1_{u>B}\sqrt{\frac{u}{u-B}}\right].
$$
Each integrand is understood as zero off its indicated range. The translated weight is nonnegative and has support bounded away from the endpoints of $(0,1)$. Convolution in $a$ makes $\phi$ smooth. We need the uniform bounds
$$
\|\phi'\|_\infty+\operatorname{Lip}_{[0,1]}(T)\le C_A\eta^{-3/2}.
\tag{2}
$$

For $x\le A/3$ we have $T=0$. On $0<u<A/3$, the derivative in $u$ of $\sqrt{u/(B-u)}$ is bounded by $C_A/\sqrt u$, uniformly in $B$. The extension by zero is continuous at $u=0$ with a locally integrable derivative. Averaging over $a$ with density at most $C/\lambda$ bounds the derivative by $C_A\lambda^{-1/2}$, since the integral of $u^{-1/2}$ over any positive interval of length $\lambda$ is at most $2\sqrt\lambda$.

For $A/3\le x\le1$ we have $u\ge A/4$ for small $\eta$. After averaging over $B$, the two kernels, before averaging over $a$, respectively become
$$
\sqrt u\int_0^\infty b_\eta(u+v)\frac{dv}{\sqrt v},\qquad
\sqrt u\int_0^\infty b_\eta(u-v)\frac{dv}{\sqrt v}.
$$
The integral of $v^{-1/2}$ over the active range of $v$ is at most $2\sqrt{2\eta}$. Bounds $|b_\eta|\le C/\eta$ and $|b_\eta'|\le C/\eta^2$ give derivative bounds $C_A(\eta^{-1/2}+\eta^{-3/2})$. Together with the left endpoint and $\lambda=\eta^2$, this proves (2).

## Why varying the length costs only second order

For each nonreal root $z$ of $P(mx)$, integration of $\log|x-z|$ against $-\phi'$ contributes at most $\pi$. For a real root $y$ the upper bound improves to $\pi(1-T(y))$. Indeed the [arcsine transform identity](../limiting-ratio/finite-upper.md#a-positive-test-with-an-explicit-field) for the interval $(a,a+B)$ gives the real part of $\pi(1-\sqrt{(z-a)/(z-a-B)})$. Its square root has nonnegative real part. For a real root approach vertically, use local $L^1$ convergence of the logarithm on the left, and Fatou's lemma on the nonnegative square-root term on the right, retaining the contribution from $y-a>B$. The compactly supported smooth test permits this limit. The other real roots can only increase the sum of the nonnegative $T$ terms.

The two roots in each cell and (2) consequently give
$$
\frac1{2m}\sum_{y\ {\rm real\ root}} T(y)\ge
\int_0^1 T(x)\,dx-C_A\eta^{-3/2}/m,
$$
counting multiplicities. Integrating the field inequality over the roots and applying (1) yields
$$
\frac n{2m}\ge\int_0^1T(x)\,dx-C_A\eta^{-3/2}\frac{\log(m+1)}m.
$$

For sufficiently small $\eta$, $B<1-a$ throughout the averaging. Tonelli's theorem gives
$$
\int_0^1 T(x)\,dx
=\mathbb E\!\int_B^{1-a}\sqrt{\frac{s}{s-B}}\,ds
=\mathbb E I(B)+O_A(\lambda),\qquad
I(B)=\sqrt{1-B}+B\operatorname{artanh}\sqrt{1-B}.
$$
Indeed the integrand is uniformly bounded near $s=1$ and $I(B)$ is its integral from $B$ to 1 by the substitution $s=B\cosh^2 v$. Writing $z=\sqrt{1-B}$ gives $I'(B)=\operatorname{artanh}z-1/z$. Thus $I'(A)=0$ and $I(A)=1/c$. Since $I''$ is bounded on a fixed compact neighborhood of $A$, varying $B$ costs at most $C_A\eta^2$.

Combining estimates, and taking $\eta=(\log(m+1)/m)^{2/7}$ for large $m$, gives
$$
\frac{2d+1}{2m}\ \ge\ \frac1c-C_A\left(\eta^2+\eta^{-3/2}\frac{\log(m+1)}m\right)
=\frac1c-O\!\left((\log(m+1)/m)^{4/7}\right).
$$
Apply this to $m=m_*(d)-1$. The case $m=0$ is immediate. For $d>2m$ we already have $m<d/2<cd$, and otherwise $m\le d$ by the [shifted-sum theorem](../shifted-sums/README.md). Rearranging and enlarging the constant for bounded degrees proves the stated upper bound. The error term is $o(\sqrt d)$. The lower bound then gives the two-sided $O(\sqrt d)$ estimate, also for the real threshold because the integer and real thresholds differ by at most one. The actual sign, size, and leading term of the correction remain undetermined.
