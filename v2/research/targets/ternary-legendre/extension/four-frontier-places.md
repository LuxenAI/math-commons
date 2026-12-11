# Odd valuation at an individual real prime

Fifty-six four-edit templates at length 53 and 21 at length 59 fail an individual-prime test. For every certificate the rational norm is divisible by precisely $q^2$, but the real spectral polynomial vanishes at **two distinct degree-one primes** above $q$. Each valuation is one. This explains why testing the rational norm exponent for evenness misses these cases.

Let $K=\mathbb Q(\zeta_{3p})$, $F=K^+$, and $H=4(p+1)/3-DD^\dagger$. For any true pair, $H=V\bar V$ in $K$. For an unramified rational prime $q$ with $-1\in\langle q\rangle\pmod{3p}$, complex conjugation preserves each prime of $K$ above $q$. Therefore every $F$-prime $P$ above $q$ has even $v_P(H)$.

Write $F=\mathbb Q(t)$ for $t=\zeta_{3p}+\zeta_{3p}^{-1}$, with real cyclotomic polynomial $f$ and integral ring $\mathbb Z[t]$. Represent $H=h(t)$ using the trace polynomials. The reduction of $f$ modulo $q$ is square-free. Consequently
$$
 g=\deg\gcd(f,h\bmod q)=\sum_{P\mid q,\,v_P(H)>0} f_P,\qquad
 v_q(N_{F/\mathbb Q}H)=\sum_{P\mid q} f_Pv_P(H).
$$
If all positive local valuations were even, the second sum would be at least $2g$. The [witnesses](four-frontier-places.json) give $v_q(NH)=2$ and $g=2$. In each case $q\equiv-1\pmod{3p}$ so the two real prime factors have degree one. The degree test itself also works for higher residue degrees.

~~~sh
python3 -B four-frontier-places.py --controls
~~~

The replay requires python-flint, proves each rational prime, derives the full integer norm via the independent CRT computation, and checks the polynomial gcd. At each length a positive control takes $h=(t-a)^2$ with rational norm valuation two and gcd degree one; it survives. A negative control takes two distinct simple roots with the same rational valuation and gcd degree two; it fails. The [coverage checker](four-frontier-coverage.md) removes overlapping exclusions before counting unresolved templates.
