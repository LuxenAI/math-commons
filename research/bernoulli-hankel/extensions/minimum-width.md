# Minimum boundary width for maximal-order full-norm summation by parts

<!-- digest -->
For the standard centered first derivative of interior order $2s$ on the uniform half-line grid, the least boundary block size attaining boundary order $2s-1$ is $2s$ for every $s\ge2$. For $s=1$ it is one.
At width $2s-1$ a polynomial that vanishes on all boundary nodes gives an exact scalar obstruction. Its terms are a Gregory coefficient and the leading centered-difference error.
The existing Bernoulli–Hilbert positivity theorem gives the matching upper bound through Coulombel's construction. The lower bound already applies to symmetric norm blocks before requiring positive definiteness.
<!-- /digest -->

## Statement

In Coulombel's first-derivative SBP class, the first $r$ grid values have a symmetric positive-definite norm block $H$, and the remaining norm is the identity. The rows from index $r$ onwards use the centered stencil of interior order $2s$ and half-width $s$, on nodes $0,1,\ldots$. The boundary order is the degree through which every one of the first $r$ rows differentiates polynomials exactly. The largest possible boundary order is $2s-1$. Width here counts the grid values in the norm block. A boundary row may also use exterior grid values. [Coulombel, Definitions 5 and 7 and Theorem 6.1](https://hal.science/hal-05699271v1/document)

**Theorem.** The smallest admissible $r\ge s$ giving boundary order $2s-1$ is $2s$ for $s\ge2$, and one for $s=1$.

Width $2s$ suffices by the [Bernoulli–Hilbert positivity corollary](summation-by-parts.md). At $s=1$ the one-row forward difference with norm weight $1/2$ attains order one. To prove necessity at $s\ge2$, it suffices to exclude $r=2s-1$. Any smaller feasible block can be enlarged to this size by adjoining identity weights while leaving the derivative unchanged. Each reclassified interior row is exact through degree $2s$. [Coulombel, §4.2](https://hal.science/hal-05699271v1/document#page=47)

## An identity forced by a vanishing polynomial

Put $N=2s$ and $r=N-1$. Write $\alpha_h$ for the coefficient at offset $+h$ in the centered stencil, with coefficient $-\alpha_h$ at $-h$, $1\le h\le s$. Put $K=\operatorname{diag}(H,I)$ and $Q=KD$. The SBP identity $Q+Q^T=-e_0e_0^T$ forces the boundary-to-exterior block of $Q$. At a pair of nodes $(k,k+h)$ with $r-h\le k<r$ it equals $\alpha_h$, since the opposite entry of the fixed interior row is $-\alpha_h$. Denote this $r\times s$ block by $C$ and the $r\times r$ boundary block by $Q_B$. Let $E=e_0e_0^T$ restricted to the first $r$ coordinates. [SBP identity, Coulombel's (3.21)](https://hal.science/hal-05699271v1/document#page=43)

Use basis polynomials $v_j(x)=x^j/j!$ for $0\le j<N$. The matrices $V,W$ evaluate them at the boundary nodes $0,\ldots,r-1$ and exterior nodes $r,\ldots,r+s-1$. Let $J_{i,j}=1$ if $j=i+1$, zero otherwise, so $VJ$ evaluates the derivatives. If an order-$r$ closure exists, $Q_B V+CW=HVJ$. Add this identity, after multiplication on the left by $V^T$, to its transpose. Since $Q_B+Q_B^T=-E$, the symmetric matrix $S=V^THV$ satisfies

$$ SJ+J^TS=M,\qquad M=V^TCW+W^TC^TV-V^TEV. \tag{1} $$

Take $f(x)=\binom{x}{r}=x(x-1)\cdots(x-r+1)/r!$. Its coefficients $g_j$ in the basis $v_j$ satisfy $g_r=1$. It vanishes at every boundary node, so $Vg=0$ and necessarily $e_0^TSg=0$. We evaluate that scalar from (1) alone.

For the following computations define $M_{i,j}$ for all nonnegative indices by the same moment formula, even where the finite matrix (1) has no entry. Explicitly,

$$ M_{i,j}=\sum_{h=1}^s\alpha_h\sum_{k=r-h}^{r-1}
  \frac{k^i(k+h)^j+(k+h)^ik^j}{i!j!}-\delta_{i0}\delta_{j0}. \tag{2} $$

For $j<r$, equation (1) gives $S_{0,j}=M_{0,j+1}$. For the last entry, set $a_i=S_{i,r-i}$. The equations on anti-diagonal $N$ say $M_{i,N-i}=a_{i-1}+a_i$ for $1\le i\le r$. Since $r$ is odd and $S$ symmetric, alternating this sum gives
$$ S_{0,r}=\frac12\sum_{i=1}^{N-1}(-1)^{i-1}M_{i,N-i}
          =M_{0,N}-\frac12\sum_{i=0}^N(-1)^iM_{i,N-i}. \tag{3} $$
Only the interior $1\le i\le N-1$ equations were used to determine $S_{0,r}$. The introduced terms with index $N$ in the second expression cancel.

## Evaluation from the centered stencil

Let $D(t)=\sum_{h=1}^s\alpha_h(e^{ht}-e^{-ht})$. Exact differentiation of degrees $0$ through $N$ gives $D(t)=t+\mu t^{N+1}/(N+1)!+O(t^{N+3})$. Here $\mu=2\sum_h\alpha_h h^{N+1}=(-1)^{s+1}(s!)^2$. To see the sign, apply the centered stencil to $x\prod_{h=1}^s(x^2-h^2)$ at zero. All its sampled values vanish. Its derivative at zero is $(-1)^s(s!)^2$, and all terms below its monic leading power are differentiated exactly.

The two finite geometric sums in (2) give
$$ \sum_{k=r-h}^{r-1}(e^{kt}+e^{(k+h)t})
       =e^{rt}\frac{e^{ht}-e^{-ht}}{e^t-1}. $$
Consequently $M_{0,j}=[t^j]e^{rt}D(t)/(e^t-1)$ for $j\ge1$. The Bernoulli generating function now gives $M_{0,j}=B_j(r)/j!$ for $1\le j<N$, and $M_{0,N}=B_N(r)/N!+\mu/(N+1)!$. In (2), alternating the binomial sum in $i$ at total degree $N$ produces the two powers $h^N$ and $(-h)^N$ divided by $N!$. There are $h$ choices of $k$ and $N$ is even. Thus the alternating sum in (3) equals $\mu/N!$. [Bernoulli generating function](https://dlmf.nist.gov/24.2.E3)

Write $L_r(x^j)=B_{j+1}(r)/(j+1)$. The first $r$ entries of $e_0^TS$ equal $L_r(v_j)$, and by (3) its last entry differs from $L_r(v_r)$ by $\mu/(N+1)!-\mu/(2N!)$. Since $g_r=1$,
$$
e_0^TSg=L_r(f)+(-1)^s w_s,\qquad
 w_s=\frac{2s-1}{2(2s+1)\binom{2s}{s}}. \tag{4}
$$

The Bernoulli functional satisfies $L_r(P(x+1)-P(x))=P(r)-\int_0^1P(x)\,dx$. For instance, take coefficients of $e^{tx}$ using the Bernoulli generating function. For $P(x)=\binom{x}{2s}$ the difference is $f(x)$ and $P(r)=0$. Set
$$ A_s=-\int_0^1\binom{x}{2s}\,dx>0. $$
This is the magnitude of a Gregory coefficient (a Bernoulli number of the second kind in the power-series normalization). The expression in (4) therefore becomes $U_s=A_s+(-1)^s w_s$. A closure of width $2s-1$ would force $U_s=0$. [Finite-antiderivative form of the functional](../limiting-ratio/lower.md#a-discrete-primitive)

## Sign of the obstruction

Even $s$ gives $U_s>0$. At $s=1$, $A_1=w_1=1/12$. At $s=3$ direct integration gives $A_3=863/60480$ and $w_3=1/56$, so $U_3=-31/8640$. For $s=4$, $A_4=33953/3628800>1/180=w_4$. For $0<x<1$ and $N=2s$,
$$ \frac{|\binom{x}{N+2}|}{|\binom{x}{N}|}
      =\frac{(N-x)(N+1-x)}{(N+1)(N+2)}
      \ge \frac{N(N-1)}{(N+1)(N+2)}>\frac12\qquad(s\ge3). $$
Integrating gives $A_{s+1}>A_s/2$. In contrast the explicit binomial coefficient yields
$$\frac{w_{s+1}}{w_s}=\frac{(2s+1)(s+1)}{2(2s+3)(2s-1)}<\frac12\qquad(s\ge2).$$
Thus $A_s>w_s$ at every $s\ge4$. This exhausts the cases and contradicts $Sg=0$ for all $s\ge2$. Together with the width-$2s$ construction this proves the theorem.

For the tenth-order centered stencil the width-nine obstruction is $U_5=224803/43545600$. The [width-ten generator](check_sbp.py) supplies a rational certificate for the matching upper bound. The obstruction is independent of positive definiteness and uses the specified uniform grid and fixed interior coefficients. Allowing different nodes or changing the interior stencil changes (2).

Hicken and Zingg explicitly credit Kreiss and Scherer with sufficiency at $r=2s$. The obstruction above addresses necessity within this class. An [audit of seven sources and an extension to every odd boundary order](width-priority.md) identifies an earlier optimality statement and the specific missing lower-bound argument. Priority for the proof remains unconfirmed. [Hicken–Zingg, §2](https://arxiv.org/pdf/1103.5182#page=4)

## Verification

Run the [exact checker](check_width.py) with Python 3 and SymPy 1.14 using `python3 -I -B check_width.py`. It compares the finite-matrix value forced by (1) with the elementary integral in (4) for $1\le s\le12$. At width nine and $s=5$, it separately assembles the original 90 boundary equations in 81 unknowns. The coefficient matrix has rational rank 81 and the augmented matrix rank 82. The degree-uniform lower bound follows from the sign proof above.
