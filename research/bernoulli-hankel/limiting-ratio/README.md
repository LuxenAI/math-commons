# The asymptotic positivity threshold for Bernoulli–Hilbert matrices

Coulombel denotes the smallest positive integer by $\rho_d$ in his work on summation-by-parts operators. The limit below refines his bounds (7.22) and (7.23). [Source and terminology](https://hal.science/hal-05699271/document)

Let $m_*(d)$ be the smallest positive integer $m$ for which the matrix
$$ H_d(m)=\left(\frac{B_{i+j+1}(m)}{i+j+1}\right)_{0\le i,j\le d} $$
is positive definite, with $B_1(x)=x-1/2$. Then
$$
\boxed{\displaystyle \lim_{d\to\infty}\frac{m_*(d)}{d}=c,
\qquad c\operatorname{artanh}(c)=1,qquad
0.833556559<c<0.833556560.}
$$
There is a unique solution in $(0,1)$ because $x\operatorname{artanh}(x)$ increases continuously from zero to infinity there. Thus every fixed fraction strictly above $c$ eventually suffices, and every fixed fraction strictly below $c$ eventually fails. The [real threshold](../real-threshold/README.md#moving-the-endpoint) has the same limiting fraction, since its distance from the integer minimum is at most one.

## Why the same number appears on both sides

Given a polynomial $p$ of degree at most $d$, choose a discrete antiderivative $Q$ so that $Q(x+1)-Q(x)=p(x)^2$. The Bernoulli quadratic form is exactly $Q(m)-\int_0^1Q(x)\,dx$. A failure of positivity therefore has a visible signature. On the integers through $m$, $Q$ is at most $Q(m)$. At some point between 0 and 1 it exceeds that level, and it stays above it at every integer translate of that point. This forces at least two crossings per unit interval, counted with multiplicity, between consecutive high points. Because $Q$ has degree at most $2d+1$, this observation alone proves the earlier integer bound $m_*(d)\le d+1$. [Zero-count proof](upper.md#a-failed-square-forces-alternating-levels)

* **Below the threshold**, construct a polynomial with double zeros on the integer grid. Put its remaining zeros in conjugate pairs chosen from an explicit density. They make its unit-step difference nonnegative on the whole real line while its Bernoulli value is strictly negative. The construction works for every sufficiently large degree at every fixed fraction below $c$. [Lower bound](lower.md)
* **Above the threshold**, the forced real zeros already occupy part of the available degree. A failure would also force the positive peaks of $Q-Q(m)$ to grow under unit shifts. Testing the resulting logarithmic potential against an explicit positive weight shows that the total number of roots, divided by $2m$, must approach at least $1/c$ along any sequence of failures. The degree bound then rules out failure at every fixed fraction above $c$. [Upper bound](upper.md)
* A [second upper proof](finite-upper.md) keeps track of the finite mesh error. It gives $m_*(d)\le cd+O(d^{3/5}(\log(d+2))^{2/5})$. New [lower](../extensions/finite-lower.md) and [upper](../extensions/finite-upper.md) estimates give the two-sided bound $m_*(d)=cd+O(\sqrt d)$. The sign and leading term of the correction $m_*(d)-cd$ remain open.

The earlier [equilibrium calculation](../threshold/README.md#5-a-heuristic-for-the-threshold-constant) predicted this constant. The [exact finite certificates](../integer-minimum/sample_thresholds.txt) give $m_*(1024)=853$. The limit theorem follows from the two arguments above.

## Replay and review

Run the following from this directory with Python 3. The first checker tests an explicit failing polynomial and encloses the predicted constant with rational arithmetic. The second checks polynomial crossings and coefficients in the integral used for the upper bound. The manuscripts supply the infinite-degree arguments.

```sh
python3 -I -B lower_check.py
python3 -I -B finite_upper_check.py
```

The [mathematical review packet](review/) pins each reviewed manuscript by SHA-256. Local mathematical reviews and acceptance on the shared ledger by a different GitHub owner are tracked separately.
