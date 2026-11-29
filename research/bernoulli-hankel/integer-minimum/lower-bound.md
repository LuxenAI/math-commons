# A linear lower bound from symmetric test polynomials

Let $m_*(d)$ be the smallest positive integer at which $H_d(m)$ is positive definite. Let $0<\theta_0<\pi/2$ solve $\theta_0=\cos\theta_0$. Then
$$
\liminf_{d\to\infty} \frac{m_*(d)}{d}\ \ge\ \frac{1}{2\theta_0}=0.6765\ldots .
$$
This strengthens the earlier asymptotic lower bound $1/2$. The predicted value near $0.83356$ remains open.

## A polynomial with a correction of one sign

Fix $0<\mu<1/(2\theta_0)$, put $m=\lfloor\mu d\rfloor$, and choose $0<B<R$ with $B+R=\mu$, as specified below. Set $k=\lfloor Bd\rfloor$, $b=k-1/2$. The [junction identity](../README.md#1-three-identities) gives
$$
L_m(p^2)=\int_0^b p(x)^2\,dx+\sum_{j=k}^{m-1}p(j)^2
 -2\int_0^\infty\frac{\operatorname{Im}p(b+it)^2}{e^{2\pi t}+1}\,dt .
$$
Take $p(b+dx)=(1+x)E_d(x)$ with $E_d$ even, real, and of degree at most $d-1$. Then $\operatorname{Im}p(b+it)^2=2(t/d)|E_d(it/d)|^2\ge0$. Place a pair of roots at $\pm(j-b)/d$ for every $k\le j<m$ with $(j-b)/d>B$. All surviving positive terms now use only $x\in[-B,B]$ in these scaled coordinates, since $b/d\le B$.

## Designing the other roots

In the limit the prescribed roots have density one on $[-R,-B]\cup[B,R]$. We complete them to an even probability measure $\nu$ whose logarithmic potential $U(z)=\int\log|z-x|\,d\nu(x)$ is constant, say $C$, on $[-B,B]$, and whose density at zero exceeds one. These properties yield exponential growth of the negative term relative to the positive terms.

Let $\omega$ have density $1/(\pi\sqrt{B^2-x^2})$ on $(-B,B)$. For $|t|>B$ set $D(t)=\operatorname{sgn}(t)\sqrt{t^2-B^2}$, and define the probability measure $\omega_t(dx)=D(t)\omega(dx)/(t-x)$. Its mass follows from the substitution $x=B\cos v$, which gives the Cauchy transform $\int\omega(dx)/(z-x)=1/D(z)$ for $D(z)=\sqrt{z^2-B^2}$ with $D(z)/z\to1$. Put
$$
\nu=\omega+\int_{B<|t|<R}(\delta_t-\omega_t)\,dt.
$$
Writing $A=\sqrt{R^2-B^2}$ and $s=\sqrt{B^2-x^2}$, its density inside the central interval is
$$
\rho(x)=\frac{1-2A}{\pi s}+\frac2\pi\arctan(A/s).
$$
Indeed the two swept densities contribute the factor $2\int_B^R t\sqrt{t^2-B^2}/(t^2-x^2)\,dt=2[A-s\arctan(A/s)]$ relative to $\omega$. If $1>2A+2B\arctan(B/A)$, then $\rho$ is positive and $\rho(0)>1$. There are no atoms.

For clarity, the potential really is constant on the whole central interval. Partial fractions give the Cauchy transform of $\delta_t-\omega_t$ as $D(t)/[(z-t)D(z)]$. Hence that of $\nu$ is $[1+\int_{B<|t|<R}D(t)/(z-t)\,dt]/D(z)$. Its real part tends uniformly to zero on every compact subinterval of $(-B,B)$ as $z$ approaches from above, since the numerator is real on the interval and the boundary value of $D$ is purely imaginary. Integrating this real part along horizontal segments proves constancy of $U$. The potential extends continuously to the endpoints: the density is bounded by a constant times one plus an integrable inverse square-root singularity at each endpoint. Integrating $|\log r|/\sqrt r$ near zero controls the logarithmic singularity uniformly (equivalently apply Hölder with $\rho\in L^{3/2}$). In the perpendicular direction the derivative of $U(iy)$ is $\int y/(x^2+y^2)\,d\nu(x)$, which tends to $\pi\rho(0)$ as $y\downarrow0$, by continuity of the density at zero and the mass of the Poisson kernel. Thus $U(iy)-\pi y>C$ on some compact interval of positive lengths $y>0$, with a strictly positive uniform margin.

Choose $B=R\sin\theta_0$, $R=\mu/(1+\sin\theta_0)$. The required condition becomes $1>2R(\cos\theta_0+\theta_0\sin\theta_0)=2\mu\theta_0$. More generally this construction admits $\mu<(1+\sin\theta)/[2(\cos\theta+\theta\sin\theta)]$. Differentiation gives the maximizing $\theta=\cos\theta$.

## Passing back to polynomials

Take $E_d$ monic of degree $2\lfloor(d-1)/2\rfloor$ with the exterior roots prescribed above. Fill the remaining pairs using symmetric quantiles of $\rho(x)\,dx$ on $[-B,B]$, normalized to its own mass. There are enough pairs for large $d$: the number of exterior roots divided by $d$ tends to $2(R-B)<1$ because the strictly positive central density carries the remaining mass. Riemann sums and quantiles show that the root counting measures divided by $d$ converge weakly to $\nu$. All their supports lie in a fixed compact interval.

Uniformly on $[-B,B]$, $\limsup_d \sup_x d^{-1}\log|E_d(x)|\le C$. Indeed select any subsequence of maximizers converging to $x_*$, replace $\log|x-t|$ by $\max(\log|x-t|,-M)$, use continuity and weak convergence, and then let $M\to\infty$. On the compact imaginary interval found above, $d^{-1}\log|E_d(iy)|\to U(iy)$ uniformly because the logarithmic kernel there is continuous a positive distance from the real support.

The positive terms of the junction identity are therefore at most $O(d)\exp(2d(C+o(1)))$. On that imaginary interval, substitute $t=dy$ and use $(e^{2\pi dy}+1)^{-1}\ge e^{-2\pi dy}/2$. Its contribution to the magnitude of the negative term is at least a positive constant times $d\exp(2d(C+\eta))$ for some $\eta>0$. All the rest of that term has the same sign. This proves $L_m(p^2)<0$ for every sufficiently large $d$. Integer-shift monotonicity gives $m_*(d)>\lfloor\mu d\rfloor$, and letting $\mu$ increase to $1/(2\theta_0)$ proves the bound.
