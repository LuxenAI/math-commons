# Factoring the remaining four-edit norms

The [supplemental receipt](four-frontier-factor.json) refines cases recorded with composite cofactors in the [original arithmetic census](four-frontier-norm.md). Each row gives a new exclusion, a complete factorization passing the available projections, or a proper factorization of a still-composite cofactor. The verifier reconstructs the integer norm from the edit positions and phases using independent CRT products. Its conclusions use explicit divisibility, primality and quadratic norm calculations.

| Disposition of previously composite cases | 53 | 59 |
|---|---:|---:|
| Newly excluded | 169 | 200 |
| Completely factored and passing projections | 5 | 2 |
| Proper additional split with a composite cofactor | 86 | 116 |

## Finding divisors

One search tested primes $q\equiv-1\pmod{3p}$ between $10^7$ and $10^{11}$ by a segmented sieve in that progression. A product tree and gcd with the combined residual cofactors detect small factors without repeating a Fourier-product evaluation for every trial prime. The other search uses the fact that, at an unramified prime $q\equiv\pm1\pmod{3p}$, the split or inert Eisenstein norm-one group has order $q-1$ or $q+1$, respectively; both orders are divisible by $6p$ for odd $q$.

Take $v=(3+\omega)^2/7$ of norm one. For $E=6p\operatorname{lcm}(1,\ldots,B_1)$ compute $v^E$ in $(\mathbb Z/n)[\omega]$. If its trace is 2 modulo a prime divisor, taking a gcd with the trace minus 2 may split $n$. For a second stage write $P=v^E+v^{-E}$ and use the recurrence $V_0=2$, $V_1=P$, $V_{j+1}=PV_j-V_{j-1}$. A remaining prime-order component $\ell=iD\pm j$ is captured by $V_{iD}=V_j$ modulo the divisor. Evaluate the baby-step polynomial with roots $V_j$ for $0<j<D/2$ and $\gcd(j,D)=1$ at giant-step values $V_{iD}$. The initial search used $B_1=4{,}000$, $D=2{,}310$ and $iD$ up to the first multiple above $10^6$. A further pass at $B_1=16{,}000$ and $B_2=5{,}000{,}000$ tested 943 still-live templates at 53 and 1,316 at 59, using their newest remaining composite factors. A modular polynomial Euclidean pass split 116 and 188 cofactors, respectively; all of those splits recovered an already-available exact square root.

For any divisor found, collect its entire prime support inside $n$ by repeatedly taking gcds with the remaining cofactor. This produces a unitary divisor $u$. When $\gcd(u,3p)=1$ and $u\not\equiv1\pmod{3p}$, the residue-degree condition excludes the template. For a newly complete factorization, test the Eisenstein residues, relative residue degrees, the oriented quadratic generators, their split-prime coupling, and the [biquadratic norm](four-frontier-quartic.md). Unresolved splits are retained with exact prime or composite labels.

~~~sh
python3 -B four-frontier-factor.py
python3 -B four-frontier-factor.py --p 53 --probe 0.1.10.13 0124
~~~

The replay needs python-flint. A listed composite is certified as composite by the same rigorous primality predicate used to prove the listed primes. Other rows retain their dispositions in the original census.
