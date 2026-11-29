# A finite mesh proof of the upper limiting bound

Let $c\in(0,1)$ solve $c\operatorname{artanh}c=1$. Independently of the lower bound, we prove
$$m_*(d)\le cd+O\big(d^{3/5}(\log(d+2))^{2/5}\big).$$
The proof uses a consequence of positivity on each lattice translate and a test integral for the zeros of a polynomial. All implicit constants below are independent of $m,d$ under the indicated bound $d\le 2m$.

## Two real zeros per cell

Suppose the integer parameter $m\ge1$ fails positive definiteness. Then some nonzero real polynomial $p$, $\deg p\le d$, has $L_m(p^2)\le0$. Choose a real polynomial $Q$ with $Q(x+1)-Q(x)=p(x)^2$. It exists by triangularity of the difference on monomials; its degree $n=2\deg p+1\le2d+1$. The Bernoulli difference identity for the functional gives $Q(m)-\int_0^1Q=L_m(p^2)\le0$. Since $Q$ is nonconstant, $S=\max_{[0,1]}(Q-Q(m))>0$. Replace $Q$ by $P=Q-Q(m)-S/2$. Then
- $P(j)\le-S/2$ for $0\le j\le m$, by monotonicity under integer shifts;
- some $t_0\in(0,1)$ has $P(j+t_0)\ge S/2$ for every $j\ge0$;
- $\int_0^1P\ge-S/2$ and $\max_{[0,1]}P=S/2$.

Thus $P(mx)$ has at least two distinct real zeros inside each cell $I_j=[j/m,(j+1)/m]$, $0\le j<m$. The positive maxima $S_j=\max_{I_j}P(mx)$ are nondecreasing and $S_j\ge S/2$.

There is also a uniform bound $\max_{I_j}|P(mx)|\le16n^2 S_j$. To see it, the magnitude $B$ of the most negative value in the first unscaled interval controls every later negative value by integer monotonicity. If $B\le S/2$ the claim already holds. Otherwise Markov's inequality on $[0,1]$ gives $\sup |P'|\le2n^2 B$. An interval of length at least $1/(4n^2)$ adjoining a minimizer therefore has $P\le-B/2$. Integration shows $-S/2\le\int_0^1P\le S/2-B/(8n^2)$, giving $B\le16n^2(S/2)$.

## Replacing the logarithm by monotone cell heights

Put $U(x)=\log|P(mx)|/(2m)$ and let $V$ take the constant value $\log S_j/(2m)$ on the interior of $I_j$. If $d\le2m$, then
$$\int_0^1|U-V|\,dx\le C\log(m+1)/m. \tag{1}$$
The cell supremum of $U$ differs from $V$ by at most $\log(16n^2)/(2m)$. For a single complex root $z$ and mesh width $b=1/m$, one has
$$\sum_j\int_{I_j}\left(\sup_{I_j}\log|t-z|-\log|x-z|\right)dx
\le Cb\log(m+1).$$
Indeed if the distance of $\operatorname{Re}z$ from a cell is at most $b$, its contribution is bounded by the integral of $\log(2b/|x-\operatorname{Re}z|)$ there, which is $O(b)$ after scaling. A common imaginary part only decreases the ratio of two distances. There are at most four nearby cells. On the others the derivative bound $1/\operatorname{dist}(I_j,\operatorname{Re}z)$ gives a contribution at most $b^2/\operatorname{dist}(I_j,\operatorname{Re}z)$ per cell. Summing a harmonic series, on each side starting with the nearest such cell, gives the claim uniformly for roots anywhere in the plane. Sum over $n\le4m+1$ roots, divide by $2m$ and use that the supremum of a sum is at most the sum of the suprema. This proves (1). For every smooth nonnegative $\phi$ supported in $(0,1)$, monotonicity of $V$ now yields
$$-\int_0^1 U\phi'\ge-C\frac{\log(m+1)}m\|\phi'\|_\infty. \tag{2}$$

## A positive test with an explicit field

Fix $0<A<1$ and set $w(x)=\sqrt{x/(A-x)}$ on $(0,A)$, zero elsewhere. If $z$ is nonreal, then
$$\int_0^A\frac{w(x)}{x-z}\,dx
=\pi\left(1-\sqrt{z/(z-A)}\right),$$
where the square root has positive real part. This follows by writing $w=x/\sqrt{x(A-x)}$ and substituting $x=A(1+\cos\theta)/2$ in the remaining integral; the arcsine Cauchy transform is $\pi/\sqrt{z(z-A)}$ with asymptotic $\pi/z$. This identity also follows by evaluating the rational integral after $t=\tan(\theta/2)$.

Choose a nonnegative smooth probability density $\psi$ supported inside $(1,2)$, put $\psi_\eta(a)=\psi(a/\eta)/\eta$ and use $\phi=w*\psi_\eta$. For $0<2\eta<1-A$ this is an admissible test and $\|\phi'\|_\infty\le C_A\eta^{-3/2}$. Indeed $\|\psi'_\eta\|_\infty=O(\eta^{-2})$ and its translates are supported on intervals of length $\eta$. On any such interval the mass of $w$ is at most $2\sqrt{A\eta}$, by comparison with $\sqrt A/\sqrt{A-x}$ on $(0,A)$. Each zero $z$ contributes $-\int\log|x-z|\phi'(x)\,dx$ to the integral before the normalization $1/(2m)$. For nonreal $z$, integration by parts and the field formula bound this contribution above by $\pi$. For real $z=s$ the upper bound improves to $\pi(1-T_\eta(s))$, where
$$T_\eta(s)=\int\psi_\eta(a)\,\mathbf1_{s-a>A}\sqrt{(s-a)/(s-a-A)}\,da\ge0.$$
Indeed approach $s$ vertically; the logarithms converge in local $L^1$ since their singularities are bounded by an integrable logarithm. Fatou's lemma applies to the nonnegative real part of the square root inside the translation average. Retaining only $s-a>A$ gives the stated estimate.

On $[0,1]$, $T_\eta$ has Lipschitz bound $C_A\eta^{-3/2}$ by differentiating the smooth factor. For $s$ in any interval of length $\eta$, the mass of $\mathbf1_{s>A}\sqrt{s/(s-A)}$ there is at most $\eta+2\sqrt{A\eta}$ since $\sqrt{1+A/(s-A)}\le1+\sqrt{A/(s-A)}$. The integral of $T_\eta$ over $[0,1]$ is
$$\int \psi_\eta(a)\int_A^{1-a}\sqrt{s/(s-A)}\,ds\,da=I(A)+O_A(\eta),\qquad I(A)=\int_A^1\sqrt{s/(s-A)}\,ds.$$
Here $\eta$ is sufficiently small compared with $1-A$. The two real zeros per cell give a lower Riemann bound
$$\frac1{2m}\sum_{z\ {\rm real}} T_\eta(z)
\ge\int_0^1T_\eta(s)\,ds-C_A/(m\eta^{3/2}),$$
where zeros are counted with multiplicity and all additional terms are nonnegative. Combining the individual zero bounds with (2) yields
$$\frac{2d+1}{2m}\ge\frac{n}{2m}\ge I(A)-C_A\left(\eta+\frac{\log(m+1)}{m\eta^{3/2}}\right).$$

Take $A=1-c^2$ and $\eta=(\log(m+1)/m)^{2/5}$ for sufficiently large $m$. Substitution $s=A\cosh^2u$ gives $I(A)=\sqrt{1-A}+A\operatorname{artanh}\sqrt{1-A}=c+(1-c^2)/c=1/c$. Thus whenever $m$ fails and $d\le2m$, $d\ge m/c-O(m^{3/5}\log(m+1)^{2/5})$. For $d>2m$ one already has $m<d/2$. Apply this dichotomy to $m=m_*(d)-1$; $m=0$ is harmless, and the existing $m_*(d)\le d+1$ bounds $m$ by $d$. Absorbing bounded small cases proves the claim.
