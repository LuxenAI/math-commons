# The exact transition for positivity at one below the degree

For integer $d\ge0$, $H_d(d-1)$ is positive definite exactly when $d\ge8$. In particular $m_*(d)\le d-1$ for every $d\ge8$, with no unspecified cutoff. The [reflected-basis identity](../real-threshold/README.md#moving-the-endpoint) also gives positivity at all real $m\ge d-1$ for these degrees.

Set $m=d-1$, $k=m-1$, $N=m-u$, $0<u<1$, and let $P_j$ be the monic orthogonal polynomials of the continued finite-sum form $S_N$. Their signed squared norms are $h_j(N)$. We use [the grid projection and norm formulas](log-saving.md) at $R=d-k=2$. The modes below $k$ have positive norms, the mode $k+1$ has negative norm and the highest mode $k+2$ has positive norm because $N^2-(k+1)^2$ and $N^2-(k+2)^2$ are both negative. Dropping this last mode is sufficient for the large-degree proof.

Let $Q(u)=a+bu+cu^2$ be the coefficient of $P_k$ in $p(x+u)$. The rising-binomial expansion of $Q$ has coefficients $a,b-c,2c$. In formula (3) of the linked note only the last two survive the first difference. The respective adjacent-mode factors are $2$ and $(2m+1)/(m+1)=2-1/(m+1)$. Thus the coefficient of $P_{k+1}$ is
$$
\frac2m X_t(u),\qquad X_t(u)=b+(1-t)c+(2-t)cu,\qquad t=\frac1{m+1}.
$$
The adjacent norm ratio after extracting $m^{-2}$ is $-u(2m-u)/(4(4m^2-1))$. Write $w_m(u)=h_k(m-u)/h_k(m)=\prod_{i=1}^{2m-1}(1-u/i)$. By the [shifted-sum averaging identity](../shifted-sums/README.md), the two-mode contribution to $L_m(p^2)/h_k(m)$ is
$$
\int_0^1w_m(u)\left[Q(u)^2-\frac{u(2m-u)}{4m^2-1}X_t(u)^2\right]du.
$$
If $Q=0$, the diagonal projection formula (2) shows that $\Delta^k p=0$, so a nonzero $p$ then has degree below $k$ and is already strictly positive. Otherwise it suffices to prove
$$
(2m-1)\int_0^1 w_m Q^2>\int_0^1 u w_m X_t^2. \tag{1}
$$

Let $M=128$ and $m\ge M$. On $[0,1]$,
$$
\frac{2m-1}{2m+1}\,w_m\le w_{m+1}
= w_m(1-u/(2m))(1-u/(2m+1))\le w_m .
$$
For fixed coefficients $a,b,c$, the left side of (1) is therefore at least $(2M-1)\int w_MQ^2$, while the right side is at most $\int u w_M X_t^2$. This last expression is convex in $t$ since $X_t$ is affine in $t$. On $0\le t\le1/(M+1)$ it suffices to verify (1) at the two endpoint forms, both with $w_M$. Their $3\times3$ rational matrices in $(a,b,c)$ are computed by expanding $\prod_{i=1}^{255}(i-u)$ and integrating monomials. After normalization by the mass of this weight, the first, second and third leading determinants at both endpoints are respectively at least $255$, greater than $1170$, and greater than $35$. These rational comparisons prove strict positivity by Sylvester's criterion. The [standalone checker](one_less_check.py) reproduces the endpoint test. It follows that $H_{m+1}(m)\succ0$ whenever $m\ge128$.

For $0\le d\le128$, the [archived exact staircase](../threshold/staircase_220.txt) and its [determinant verifier](../reviews/staircase.py) give $m_*(d)>d-1$ precisely for $d=0,\ldots,7$. The checker also verifies the claimed finite ranges against that table. Together these arguments prove the classification.
