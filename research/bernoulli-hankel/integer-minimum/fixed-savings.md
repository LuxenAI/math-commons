# A computable cutoff for every fixed integer saving

Choose any integer saving $g\ge0$. There is an explicit degree beyond which $m=d-g$ always suffices. This gives a finite procedure for finding the **last exception** to any chosen saving. The bound is deliberately conservative. The [sharp one-step result](one-less.md) uses much smaller constants.

Put $R=g+1$, $J=1+6^R$, $K=\lceil256J^2R/6\rceil$ and $T=32K(R+1)^2\,1024^R$. Define $m_0$ as the least positive integer with $m_0^3>T^4$. Equivalently, take one plus the integer cube root of $T^4$ rounded down. Then
$$
d\ge g+m_0\quad\Longrightarrow\quad H_d(d-g)\succ0 .
$$

Indeed set $m=d-g$, so $d-(m-1)=R$. From $m^3>T^4$ we have $m> T\ge 2K$, and hence $m\ge R,J$. The parameter $\eta$ in the [sufficient condition (1)](log-saving.md#an-explicit-sufficient-condition) satisfies $\eta\le K/m<1/2$. With $H=\sum_{j=1}^{2m-1}1/j\le1+\log(2m)$ we get $e^{-H/4}\ge(2em)^{-1/4}>1/(2m^{1/4})$. At $L=1/8$ the right side of (1) is therefore greater than
$$
\frac{1}{16m^{1/4}(R+1)^2 1024^R}.
$$
The left side is at most $2K/m$. The strict inequality $m^{3/4}>T$ puts the left side below the displayed bound. This proves the claim for every $d$ in the stated range.

It follows that the first degree $d_g$ from which the saving $g$ works permanently is exactly
$$
1+\max\{0\le d<g+m_0:\ m_*(d)>d-g\}.
$$
The set is nonempty because $m_*(0)=1$. Each member can be decided by the [rational evaluator](formula.md#practical-exact-evaluation). No monotonicity in $d$ of the deficit $d-m_*(d)$ is assumed. This cutoff gives a termination guarantee. It leaves open the limiting fraction and is impractical for evaluating large savings.
