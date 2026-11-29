# An obstruction up to the predicted Bernoulli Hankel slope

Let $m_*(d)$ be the least integer $m$ such that $L_m$ is positive on nonzero squares of degree at most $2d$, where $L_m(x^n)=B_{n+1}(m)/(n+1)$. Let $c$ be the solution of $c\operatorname{artanh}c=1$ in $(0,1)$. We prove
$$\liminf_{d\to\infty}m_*(d)/d\ge c.$$

## A discrete primitive

For every real polynomial $Q$, write $\Delta Q(x)=Q(x+1)-Q(x)$. The Bernoulli exponential series gives the formal identity $L_m(e^{zx})=e^{mz}/(e^z-1)-1/z$. Multiplication by $e^z-1$ and coefficient comparison give
$$L_m(\Delta Q)=Q(m)-\int_0^1 Q(x)\,dx.$$
We construct $Q$ zero at $0,\ldots,m$, positive on $(0,1)$, with $\Delta Q\ge0$ on the entire real line. A nonnegative real univariate polynomial of degree $2D$ is a sum of two squares of real polynomials of degrees at most $D$: factor into conjugate pairs of complex roots and even powers of real linear factors, and write the result as a complex polynomial times its conjugate. Thus $\deg Q=2D+1$ implies $H_D(m)$ has a negative direction.

## A compensating root distribution

All lengths in this section are scaled to the unit interval. Put $h=1/c=\operatorname{artanh}c$, $A=1-c^2$. We require a positive measure $\sigma$ supported on $[0,A]$, of mass $h-1$, whose logarithmic field satisfies
$$\lim_{y\downarrow0}\operatorname{Re}\int\frac{d\sigma(s)}{t+iy-s}\ \ge\ g(t):=\log((1-t)/t)\qquad(0<t<1). \tag{1}$$
Here is an explicit construction. In the upper half-plane take $r(z)=\sqrt{1-A/z}$ with positive real part and positive imaginary part, and put
$$G(z)=-2h r(z)+\log\frac{r(z)+c}{r(z)-c}.$$
Use the logarithm real for $z>1$ and continued from above; the fraction has negative imaginary part in the upper half-plane. Extend by complex conjugation below the real axis. It is analytic off $[0,1]$. At infinity $r=1-A/(2z)+O(z^{-2})$; since $\log((1+c)/(1-c))=2h$ and $h c=1$, expansion gives $G=h/z+O(z^{-2})$. Near zero $G=O(|z|^{-1/2}+1)$, near $1$ it has at most a logarithmic singularity, and it is bounded at $A$.

For $0<t<A$, write $v=\sqrt{A/t-1}$. The upper boundary value $r=iv$ gives $-\operatorname{Im}G/\pi=(2/\pi)(h v+\arctan(c/v))$, and $\operatorname{Re}G=0$. For $A<t<1$ the upper value of $r$ is real in $(0,c)$, the logarithm has imaginary part $-\pi$, and $\operatorname{Re}G=2(\operatorname{artanh}(r/c)-r/c)\ge0$. The limits of the real parts from each side at $A$ are zero. By Cauchy's integral formula around the cut, $G(z)=\int_0^1 d\nu(s)/(z-s)$ with density $-\operatorname{Im}G(s+i0)/\pi$. Indeed the two sides of the cut have conjugate values, the large circle contributes zero and the small endpoint circles vanish by the bounds above. In particular $\nu$ has mass $h$ by its expansion at infinity. On $[0,1]$ it is Lebesgue measure plus the positive measure
$$d\sigma(t)=\frac2\pi\left(\frac{v}{c}-\arctan\frac{v}{c}\right)\mathbf1_{(0,A)}(t)\,dt.$$
This uses $\arctan(c/v)+\arctan(v/c)=\pi/2$. The transform of unit Lebesgue measure is $\log(z/(z-1))$, real part $\log(t/(1-t))$ on $(0,1)$. Subtraction proves (1).

## Moving the roots off the real line

Fix an arbitrarily small $\delta>0$. Write $F(z)=\int d\sigma(s)/(z-s)=G(z)-\log(z/(z-1))$. We claim there is $\epsilon>0$ such that
$$2\delta/t+\operatorname{Re} F(t+i\epsilon)\ge g(t)+\delta\qquad (0<t<1). \tag{2}$$
For $0<t\le t_0$, $0<\epsilon\le t_0$ and small $t_0$, the explicit formula at zero gives $\operatorname{Re}F(t+i\epsilon)\ge-C(t^{-1/2}+1+|\log t|)$ with $C$ independent of these choices. Indeed $|t+i\epsilon|\ge t$, $r=O(|z|^{-1/2})$, and the real part of the logarithm in $G$ is bounded there. Since $g(t)\le|\log t|$, choose $t_0$ so $\delta/t$ dominates this loss. For $t$ in any compact subinterval of $(0,1)$ the upper boundary values of $\operatorname{Re}F$ are continuous, including at $A$, and convergence is uniform by the displayed analytic expressions. Near $1$, $F$ itself extends analytically across the real line because $A<1$; if $t>A$ its real part at any positive height is nonnegative. Hence choose an endpoint $t_1>\max(A,1/2)$, where $g\le0$ on $[t_1,1)$. On $[t_0,t_1]$ take $\epsilon$ small enough that the loss from (1) is smaller than $\delta$. As $t\le1$, these three estimates imply (2).

## Finite polynomial witnesses

Let $N=m+1$, $k=\lceil2\delta N\rceil$, and $l=\lfloor N(h-1)/2\rfloor$. Choose $l$ real nodes $s_j$ at the midpoint quantiles of $\sigma/(h-1)$. Define real polynomials
$$P_N(x)=\prod_{j=1}^l((x-Ns_j)^2+(N\epsilon)^2),\qquad
Q(x)=x^{2k+1}P_N(x)^2\prod_{i=0}^{m}(x-i)^2.$$
The measures $(2/N)\sum_j\delta_{s_j}$ converge weakly to $\sigma$. For fixed $\epsilon>0$, continuity of the kernel on the compact rectangle $[0,1]\times[0,A]$ makes convergence of its integrals uniform in $t$. Consequently for every sufficiently large $N$, uniformly for $0<y<N$,
$$\frac{k+1/2}{y}+\frac{P_N'(y)}{P_N(y)}\ge g(y/N).$$
Here $P_N'(Nt)/P_N(Nt)=(2/N)\sum_j\operatorname{Re}(t+i\epsilon-s_j)^{-1}$, and (2) absorbs the uniform approximation error. For $0<x<m$, integration from $x$ to $x+1$ and monotonic decrease of $g$ give
$$
(k+1/2)\log((x+1)/x)+\log(P_N(x+1)/P_N(x))\ge g((x+1)/N)=\log((m-x)/(x+1)).
$$
Squaring the corresponding positive quantities proves
$$(x+1)^{2k+3}P_N(x+1)^2-(x-m)^2 x^{2k+1}P_N(x)^2\ge0.$$
Multiplying by $\prod_{i=0}^{m-1}(x-i)^2$ gives precisely $\Delta Q(x)$. For $x\ge m$, $m>NA$ for sufficiently large $N$; every quadratic factor of $P_N$ increases, $x+1>|x-m|$, and the bracket is nonnegative. For $x\le-1$ each quadratic factor decreases from $x$ to $x+1$, $|x+1|\le |x|$, and $|x+1|\le |x-m|$. The odd power reverses the comparison and again gives $\Delta Q\ge0$. For $-1<x<0$ the change from nonpositive to nonnegative $Q$ suffices. The missing endpoints follow by continuity.

Now $L_m(\Delta Q)=-\int_0^1Q<0$, while $D=(\deg Q-1)/2=m+1+k+2l$ satisfies $D/N\to h+2\delta$. Fix $0<\mu<c$, choose $\delta$ so that $\mu(h+2\delta)<1$, and take $m=\lfloor\mu d\rfloor$. Then $D\le d$ for every sufficiently large $d$. The obstruction and the positive semidefinite rank-one updates $H_d(j+1)-H_d(j)$ give $m_*(d)>\lfloor\mu d\rfloor$. Letting $\mu$ tend to $c$ establishes the lower bound.
