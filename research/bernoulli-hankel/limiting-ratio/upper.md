# Every limiting ratio of failing parameters is at most the predicted constant

Let $H_d(m)=(B_{i+j+1}(m)/(i+j+1))_{0\le i,j\le d}$, with $B_1(x)=x-1/2$. Let $m_*(d)$ be the first positive integer where this matrix is positive definite. Let $c\in(0,1)$ solve $c\operatorname{artanh}c=1$. We prove $\limsup_{d\to\infty}m_*(d)/d\le c$.

## A failed square forces alternating levels

Suppose $H_d(m)$ fails positive definiteness at an integer $m\ge1$. There is a nonzero real polynomial $p$ of degree at most $d$ with $L_m(p^2)\le0$, where $L_m(x^n)=B_{n+1}(m)/(n+1)$.

Take a real polynomial $Q$ with $Q(x+1)-Q(x)=p(x)^2$ and $Q(m)=0$. The difference operator lowers each positive degree by one with nonzero leading coefficient, so this nonconstant primitive exists and has degree $n\le2d+1$. The [discrete primitive identity](lower.md#a-discrete-primitive) gives $\int_0^1 Q\ge0$. Since $Q$ is nonconstant, choose $0<t<1$ with $Q(t)>0$. The unit-shift inequality $Q(x+1)\ge Q(x)$ holds at every real $x$. Thus $Q(j)\le0$ for all integers $0\le j\le m$ and $Q(j+t)>0$ for $j\ge0$. Between $j+t$ and $j+1+t$, for $0\le j\le m-1$, the polynomial has at least two real zeros counted with multiplicity: it is positive at both ends and nonpositive at the intervening integer. These open intervals are disjoint. This alone gives $2m\le n\le2d+1$, so every failing positive integer is at most $d$. In particular the minimum exists and is at most $d+1$.

Now consider any subsequence $m=m_*(d)-1$ for which $m/d\to\mu>0$ and $d\to\infty$. We may take $m\ge1$; these endpoints fail positivity. Bounding every such $\mu$ suffices, by the uniform bound just proved.

Write $A_j=\max_{[j,j+1]} Q$ and $S_j=\max_{[j,j+1]}|Q|$. The $A_j$ are positive and nondecreasing; the negative parts have maxima bounded by the negative maximum on the initial cell. Moreover
$$
 S_j\le C(n+1)^3 A_k\le C(n+1)^3 S_k\qquad(0\le j\le k<m). \tag{1}
$$
Indeed if $S_0$ is a negative peak in absolute value, an interval of length at least $1/[8(n+1)^3]$ around it on one side has $Q\le-S_0/2$. To see the derivative estimate, expand $Q((1+x)/2)$ in Chebyshev polynomials; their cosine Fourier coefficients are bounded by $2 S_0$ and $\|T_j'\|_{[-1,1]}\le j^2$ since $|\sin(j\theta)|\le j|\sin\theta|$. Thus $\|Q'\|_{[0,1]}\le4(n+1)^3 S_0$. The nonnegative integral now implies $A_0\ge S_0/[16(n+1)^3]$. If the largest peak is positive the bound is immediate. Together with unit-shift monotonicity this proves (1).

## The limiting root potential is nondecreasing

Put mass $1/(2m)$ on each zero of $Q(mx)$, counted with multiplicity, and denote the resulting measure by $\nu_m$. Work on the complex plane compactified by the point at infinity. Along a further subsequence there is a weak limit $\nu$ with mass $s\le 1/\mu$, since $n\le2d+1$. The forced real zeros give $\nu\ge \mathbf1_{[0,1]}dx$: apply any nonnegative continuous test function to the two zeros in each interval of length $1/m$ above, then pass to the Riemann integral.

For real $x\in[0,1]$ define
$$
 K(x,z)=\log|x-z|-\tfrac12\log(1+|z|^2),\quad K(x,\infty)=0,
 \qquad U_m(x)=\int K(x,z)d\nu_m(z),\quad U(x)=\int K(x,z)d\nu(z).
$$
The difference between $U_m(x)$ and $(2m)^{-1}\log|Q(mx)|$ is constant in $x$. Two convergence facts are needed:
* $U_m\to U$ in $L^1[0,1]$. For a fixed truncation the kernel $\max(K,-T)$ is continuous and bounded on the compact product, so its integrals converge uniformly in $x$. The discarded tails tend to zero in $L^1(dx)$ uniformly in $z$: for bounded $z$ use $|x-z|\ge|x-\operatorname{Re}z|$ and the integrability of $|\log|x||$ at zero; for large $|z|$ the kernel tends uniformly to zero. The measures have bounded masses.
* For any $x_m\to y$, $\limsup U_m(x_m)\le U(y)$ by the same continuous upper truncations followed by $T\to\infty$.

For Lebesgue points $0<x<y<1$ where $U$ is finite, take a fixed small interval $I$ around $x$ strictly left of $y$. Every cell meeting $I$ precedes the cell containing $y$ for all large $m$. By (1) the supremum of $U_m$ on $I$ is bounded by its maximum on that cell at $y$ plus $\log(C(n+1)^3)/(2m)=o(1)$. Taking the limit, the two facts above give $|I|^{-1}\int_I U\le U(y)$. Shrink $I$ to get $U(x)\le U(y)$. Thus $U$ agrees almost everywhere on $(0,1)$ with a nondecreasing function. In particular $\langle U',\phi\rangle=-\int U\phi'\ge0$ for every nonnegative smooth test function compactly supported there.

## A positive test against the derivative

Fix $0<a<b<1$. Let $w_{a,b}(x)=\mathbf1_{(a,b)}(x)\sqrt{(x-a)/(b-x)}$. For $\operatorname{Im}z>0$,
$$
 \int_a^b \frac{w_{a,b}(x)}{x-z}\,dx=\pi\left(1-\sqrt{\frac{z-a}{z-b}}\right), \tag{2}
$$
where the square root has positive real part and tends to one at infinity. Indeed $w_{a,b}(x)=(x-a)/\sqrt{(x-a)(b-x)}$. Substituting $x=(a+b)/2+(b-a)\cos\theta/2$ in the arcsine integral gives $\int_a^b dx/[(z-x)\sqrt{(x-a)(b-x)}]=\pi/\sqrt{(z-a)(z-b)}$, with the root asymptotic to $z$; this follows also by $u=\tan(\theta/2)$ and analytic continuation from $z>b$. Splitting $x-a=(x-z)+(z-a)$ gives (2).

Let $\phi=w_{a,b}*\eta_\delta$, where $\eta_\delta$ is a nonnegative smooth probability density supported in $(-\delta,\delta)$ and $[a-\delta,b+\delta]\subset(0,1)$. To use (2), replace each finite root location $z$ in $U$ by $z_\epsilon=\operatorname{Re}z+i(|\operatorname{Im}z|+\epsilon)$ inside the logarithm, retaining the same normalizing constant; the atom at infinity still gives zero. The resulting smooth function $U_\epsilon$ tends to $U$ in $L^1[0,1]$. The same uniform logarithmic integrability proves this by truncation, or by dominated convergence since the logarithm increases when a root is moved farther from the real axis. Differentiation at fixed $\epsilon>0$ and (2) give
$$
 \int U_\epsilon'\phi
 =\pi\int_{\mathbb C}\!\int \eta_\delta(v)
 \left(1-\operatorname{Re}\sqrt{\frac{z_\epsilon-a-v}{z_\epsilon-b-v}}\right)dv\,d\nu(z).
$$
The subtracted real part is nonnegative at every root, including nonreal roots. Keep only the Lebesgue part of $\nu$ on $b+v<t<1$ in that subtraction and use $\nu(\mathbb C)\le s$ for the constant term. On taking $\epsilon\downarrow0$, Fatou's lemma on the nonnegative integrand and distributional convergence on the left give
$$
 0\le\langle U',\phi\rangle
 \le\pi\left(s-\int\eta_\delta(v)\int_{b+v}^1
             \sqrt{\frac{t-a-v}{t-b-v}}\,dt\,dv\right).
$$
No boundary values at atoms or interchanges with principal values are required. The inner integral is continuous in $v$ near zero, as seen by setting $u=t-b-v$. Let $\delta\downarrow0$ and then $a\downarrow0$. It follows that for every $0<b<1$,
$$
 s\ge\int_b^1\sqrt{\frac{t}{t-b}}\,dt
   =\sqrt{1-b}+b\operatorname{arsinh}\sqrt{(1-b)/b}.
$$
Choose $b=1-c^2$. The right side equals $c+(1-c^2)\operatorname{artanh}c=1/c$. Combining $1/\mu\ge s\ge1/c$ proves $\mu\le c$. All positive subsequential limits of $(m_*(d)-1)/d$ satisfy this bound, which proves the asserted upper limit.
