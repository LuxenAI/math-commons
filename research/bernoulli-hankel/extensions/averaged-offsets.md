# Positivity thresholds for Bernoulli moments with averaged grid offsets

<!-- digest -->
Replacing the uniform grid-offset average by a probability measure with a positive density almost everywhere preserves the limiting threshold $c=0.8335565596\ldots$. A single fixed offset gives threshold ratio 1. For a uniform component of mass $\varepsilon_d$, the ratio remains $c$ if $\log(1/\varepsilon_d)=o(d)$. At a half-integer offset it equals $(d+1)/d$ in each degree $d\ge1$ whenever $\varepsilon_d\le50000^{-d}$. The transition at intermediate exponential rates is open. The argument uses the [unweighted lower](../limiting-ratio/lower.md) and [upper](../limiting-ratio/upper.md) proofs. [Exact arithmetic replay](check_offsets.py)
<!-- /digest -->

Let $\mu$ be a Borel probability measure on $[0,1]$. Define a functional on real polynomials by
$$
L_m^\mu(x^j)=
\frac{B_{j+1}(m)-\int_0^1 B_{j+1}(u)\,d\mu(u)}{j+1}.
$$
Write $H_d^\mu(m)=(L_m^\mu(x^{i+j}))_{0\le i,j\le d}$, and let $m_\mu(d)$ be its first positive definite **positive integer** parameter. For Lebesgue probability measure $du$, the integrated Bernoulli polynomial vanishes, recovering the [original matrix](../README.md). For a point mass at $u$ the functional is the polynomial continuation of summation on a grid starting at $u$ and ending at $m-1$ when $m-u$ is an integer. Averaging these functionals changes the boundary term while preserving the step $L_{m+1}^\mu(f)-L_m^\mu(f)=f(m)$. [Bernoulli polynomial identities](https://dlmf.nist.gov/24.4)

## Which averages preserve the original threshold?

Let $c\in(0,1)$ solve $c\operatorname{artanh}(c)=1$. Suppose $\mu$ has full support on $[0,1]$ and there are constants $C_n\ge1$ such that
$$
\|p\|_{\infty,[0,1]}\le C_n\|p\|_{L^2(\mu)}
\quad(\deg p\le n),\qquad \log C_n=o(n).
\tag{1}
$$
Then $m_\mu(d)/d\to c$. Condition (1), the Bernstein–Markov property on the interval, holds whenever $\mu$ dominates $w(u)\,du$ for an integrable $w$ positive almost everywhere. This includes beta densities with any positive parameters and allows an additional singular part.

**Lower bound.** Put $\Delta Q(x)=Q(x+1)-Q(x)$. On monomials, the Bernoulli difference formula gives
$$L_m^\mu(\Delta Q)=Q(m)-\int Q\,d\mu.$$
Indeed for a point mass this follows by telescoping at integer lengths $m-u$ and then by polynomial continuation in $m$. Integration proves the formula for general $\mu$. The [unweighted lower proof](../limiting-ratio/lower.md#finite-polynomial-witnesses) constructs, for every fixed $0<\eta<c$ and all large $d$, a polynomial $Q$ such that $m=\lfloor\eta d\rfloor$, $Q(m)=0$, $Q>0$ on $(0,1)$, $Q(0)=Q(1)=0$, and $\Delta Q$ is a nonzero nonnegative polynomial of degree at most $2d$. It is a sum of squares of real polynomials of degrees at most $d$. Hence $L_m^\mu(\Delta Q)\le0$ contradicts strict positivity on all nonzero squares. This works even for measures concentrated on the endpoints and for measures changing with $d$. The step identity then gives $\liminf m_\mu(d)/d\ge c$. The [quantitative witness](finite-lower.md) has the same endpoint zeros and interior sign with degree cost at most $(m+1)/c+O(\sqrt m)$. It therefore gives $m_\mu(d)\ge cd-O(\sqrt d)$ with an absolute implied constant **uniform over all offset laws**.

**Upper bound.** If $H_d^\mu(m)$ fails at $m\ge1$, choose $0\ne p$ with $L_m^\mu(p^2)\le0$, and choose its discrete primitive $Q$ with $\Delta Q=p^2$ and $Q(m)=0$. Its degree $n$ is at most $2d+1$. We have $\int Q\,d\mu\ge0$. Full support and nonconstancy give $A_0=\max_{[0,1]} Q>0$. The polynomial $R=A_0-Q$ is nonnegative on the first cell, so
$$
\|R\|_\infty^2\le C_n^2\int R^2\,d\mu
\le C_n^2\|R\|_\infty\int R\,d\mu
\le C_n^2\|R\|_\infty A_0.
$$
In particular $\|Q\|_{\infty,[0,1]}\le(1+C_n^2)A_0$.

For the integer cells $[j,j+1]$, write $A_j=\max Q$, $S_j=\max|Q|$. The relation $Q(x+1)\ge Q(x)$ gives $0<A_j\le A_k$ and $S_j\le(1+C_n^2)A_k$ for $0\le j\le k$. Also $Q(j)\le0$ for $0\le j\le m$, while $Q(j+t)>0$ at every nonnegative integer translate of some $0<t<1$. The [crossing argument](../limiting-ratio/upper.md#a-failed-square-forces-alternating-levels) thus gives $2m\le n$, bounding all failing integers by $d$. In the [limiting root-potential argument](../limiting-ratio/upper.md#the-limiting-root-potential-is-nondecreasing), the cell comparison contributes at most $\log(1+C_n^2)/(2m)$ to the normalized logarithm. This tends to zero along every sequence of failures with $m/d$ tending to a positive number, since $2m\le n\le2d+1$. The forced two roots per cell and the ensuing [positive test against the derivative](../limiting-ratio/upper.md#a-positive-test-against-the-derivative) are unchanged. They give $m/d\le c+o(1)$ along every such sequence. Apply this to the last failing integer to get $\limsup m_\mu(d)/d\le c$.

If the $C_n$ grow at most polynomially, the [finite upper proof](../limiting-ratio/finite-upper.md) gives $m_\mu(d)\le cd+O_\mu(d^{3/5}(\log(d+2))^{2/5})$. Indeed that proof replaces $Q$ by $P=Q-A_0/2$. Its positive maxima on successive cells increase and are at least $A_0/2$. Its negative parts are bounded in magnitude by $(C_n^2+1/2)A_0$ from the first-cell estimate. The logarithmic cost of replacing absolute maxima by positive maxima is therefore at most $\log(1+2C_n^2)/(2m)=O_\mu(\log(m+1)/m)$ in the range $d\le2m$ used there. All other terms in its finite-mesh estimate depend only on the degree and the two real zeros per cell.

**Checking the hypothesis.** Suppose $\mu\ge w\,du$ with $w>0$ almost everywhere. Fix $0<\delta<1/2$, and take $a>0$ with $|\{w<a\}|<\delta$, where bars denote Lebesgue length. Outside a set of length less than $2\delta$, $|p|\le (a\delta)^{-1/2}\|p\|_{L^2(\mu)}$ by integration over $\{w\ge a\}$. The classical Remez inequality on $[0,1]$ bounds the supremum over the whole interval by this bound times $T_n((1+2\delta)/(1-2\delta))$, where $T_n$ is the Chebyshev polynomial. Thus the limsup of $n^{-1}\log C_n$ for the optimal constants is at most $\operatorname{arcosh}((1+2\delta)/(1-2\delta))$. Send $\delta$ to zero. [Remez inequality, Theorem 1.1](https://arxiv.org/pdf/0911.1937)

**An entirely atomic example.** Let $\nu_k$ be uniform on the $2^k+1$ dyadic points $j/2^k$, and put $\mu=\sum_{k\ge1}2^{-k}\nu_k$. Any subinterval of length $\ell>0$ contains a grid point at a mesh with $\ell/4<2^{-k}\le\ell/2$, giving $\mu(I)\ge 2^{-k}/(2^k+1)\ge\ell^2/32$. If $\deg p\le n$ with $n\ge1$, the interval Markov inequality gives $\|p'\|_\infty\le2n^2\|p\|_\infty$. On a one-sided interval of length $1/(4n^2)$ adjacent to a maximum of $|p|$, the magnitude stays at least $\|p\|_\infty/2$. Integration against $\mu$ gives $C_n\le32\sqrt{2}\,n^2$ in (1). Thus this probability, supported on countably many atoms in the sense that they carry its entire mass, also gives the constant $c$.

## A vanishing uniform component and a point mass

Suppose $\mu_d\ge\varepsilon_d\,du$ and $\log(1/\varepsilon_d)=o(d)$. The same limit $m_{\mu_d}(d)/d\to c$ holds. The shifted normalized Legendre polynomials on $[0,1]$ have suprema $\sqrt{2j+1}$. Cauchy–Schwarz gives $\|p\|_\infty\le(n+1)\|p\|_{L^2(du)}$, hence the previous cell bound holds with $C_n=(n+1)/\sqrt{\varepsilon_d}$. Its logarithmic cost is $o(d)$ for $n\le2d+1$, as required.

Now take $\mu=\delta_t$, $0<t<1$. At a positive integer $m$, the grid length $N=m-t$ is positive and nonintegral. For the monic orthogonal polynomial of degree $j$ of this continued grid, the squared norm from successive [power-sum Gram determinants](../shifted-sums/README.md#positivity-at-noninteger-lengths) is
$$
h_j(N)=\frac{N\prod_{i=1}^j(N^2-i^2)}{(2j+1)\binom{2j}{j}^2}.
\tag{2}
$$
A translation of the grid preserves the determinants. If $N>d$, all the norms through $d$ are positive. If $0<N<d$, the first negative norm occurs at $j=\lfloor N\rfloor+1\le d$. Thus $m_{\delta_t}(d)=d+1$ for every $d\ge0$. For completeness, summation at $t=0$ gives $m_{\delta_0}(d)=d+1$ and at $t=1$ gives $m_{\delta_1}(d)=d+2$ by counting distinct nodes. For any $\mu$, existence follows at $m=d+2$, where every grid length $m-u>d$. At $m=d+1$ each integrand is positive on nonzero squares for $u<1$ and nonnegative at $u=1$, so every $\mu$ with $\mu([0,1))>0$ is positive there.

Take $\mu_\varepsilon=(1-\varepsilon)\delta_{1/2}+\varepsilon\,du$. At every fixed $d\ge1$ the strict negative direction at $m=d$ persists for sufficiently small $\varepsilon$, while $m=d+1$ always works. Consequently
$$
\lim_{\varepsilon\downarrow0}\lim_{d\to\infty}m_{\mu_\varepsilon}(d)/d=c,
\qquad
\lim_{d\to\infty}\lim_{\varepsilon\downarrow0}m_{\mu_\varepsilon}(d)/d=1.
$$

## An explicit exponential range

For $d\ge1$ and $0\le\varepsilon\le50000^{-d}$, **$m_{\mu_\varepsilon}(d)=d+1$**. The base is a sufficient bound. Determining which intermediate exponential rates change the limiting fraction remains open here.

At $m=d$, $N=d-1/2$, let $p_d$ be the monic orthogonal polynomial of degree $d$ for the grid starting at $1/2$. All squared norms of smaller degree are positive and its norm $h_d$ is strictly negative by (2). Since $N/(2d+1)\ge1/6$,
$\prod_{j=1}^d|N-j|\ge (d-1)!/2^d$, $\prod_{j=1}^d(N+j)\ge d^d$, and $\binom{2d}{d}\le4^d$, we have
$$|h_d|\ge\frac{1}{6d}\left(\frac{d^2}{32e}\right)^d.$$
Here $d!\ge(d/e)^d$ follows by comparing $\sum_{j=1}^d\log j$ with its integral.

The roots of $p_d$ have absolute value at most $2d$. Indeed the grid functional is symmetric about $N/2$, first for integer lengths and then by polynomial continuation of each centered moment. Orthogonality and monicity give the recurrence
$p_{j+1}=(x-N/2)p_j-\beta_jp_{j-1}$ for $j<d$, with $p_0=1$ and $p_1=x-N/2$. To obtain its coefficients, expand $xp_j$ in the monic basis, move multiplication by $x$ to the other factor in each pairing, and use symmetry for the diagonal coefficient. For $1\le j<d$, (2) gives $\beta_j=h_j/h_{j-1}=j^2(N^2-j^2)/(4(4j^2-1))\le N^2/12$. The characteristic polynomial of the symmetric tridiagonal matrix with diagonal $N/2$ and off-diagonals $\sqrt{\beta_j}$ obeys this same recurrence. Its eigenvalues have absolute value at most $N/2+2N/\sqrt{12}<2d$ by the maximum absolute row sum.

Write $p_d=\sum a_kx^k$. Factoring over the roots shows $\sum|a_k|(2d)^k\le(4d)^d$. For the uniform functional $L_d^{du}$, the step formula gives $L_d^{du}(p_d^2)=L_0^{du}(p_d^2)+\sum_{j=0}^{d-1}p_d(j)^2$. The Bernoulli values satisfy $|B_{k+1}(0)|/(k+1)\le k!$ by the Fourier series for even indices, vanishing at odd indices above one, and $|B_1(0)|=1/2$. For $k\le2d$ we have $k!\le(2d)^k$. Expanding $p_d^2$ and bounding the samples yields $|L_d^{du}(p_d^2)|\le(d+1)(4d)^{2d}$. [Bernoulli Fourier series](https://dlmf.nist.gov/24.8.E1)

For $\varepsilon\le1/2$, a negative direction therefore persists whenever $\varepsilon<1/[12d(d+1)(512e)^d]$. Since $12d(d+1)\le24^d$ for all $d\ge1$ and $24\cdot512e<50000$, the stated range suffices. Monotonicity on integers and positivity at $d+1$ finish the proof.

Run [check_offsets.py](check_offsets.py) with standard Python 3 for exact rational tests of the primitive, the point-mass norms, and the perturbation witnesses. The all-degree assertions follow from the arguments above.
