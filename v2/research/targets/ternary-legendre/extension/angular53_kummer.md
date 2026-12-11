# Two unramified characters for the odd length-53 affine search

<!-- digest -->
Two congruences modulo 53 restrict the divisor of the ratio $(E-\omega F)/(E-\omega^2 F)$ in a putative length-53 affine pair. They use the identified energy profile and the proposed divisor of the digit phase. Each character is independent of the other. In a 2,000-profile sample, all 1,719 patterns surviving the quadratic norm test fail these two congruences. [Exact replay](angular53_kummer.py) · [Quadratic norm test](angular53.md)
<!-- /digest -->

## Primary cyclotomic units

Let $p=53$, $\eta=\exp(2\pi i/159)$, $\zeta=\eta^3$, $\omega=\eta^{53}$, $B=\mathbb Q(\eta)$ and $H=\mathbb Q(\zeta+\zeta^{-1},\omega)$. Write $[a]_p$ for the residue in $[0,p-1]$. Define
$$
 g_j=\frac{(1-\omega\zeta^j)(1-\omega^2)}
             {(1-\omega^2\zeta^j)(1-\omega)},\qquad
 U_b=\prod_{j=1}^{52} g_j^{[j^b]_p}\quad (b=7,23).
$$
Both $1-\omega\zeta^j$ and $1-\omega^2\zeta^j$ are units, since the relevant roots have order 159 and $\Phi_{159}(1)=1$. The remaining constant is $1+\omega$, also a unit. Replacing $j$ by $-j$ or interchanging $\omega,\omega^2$ inverts $g_j$.

There is a unique place of $B$ over $53$. The field $\mathbb Q(\zeta)$ is totally ramified there; adjoining $\omega$ gives the unramified quadratic extension since $53=2\bmod3$. Normalize the valuation by $v(\pi)=1$ for $\pi=\zeta-1$, so $v(53)=52$. Both units satisfy $v(U_b-1)=53$. The following computation proves this finite statement in the integral power basis of $\eta$.

1. Work modulo $\Phi_{159}(X)$ and $53^2$, with $\omega=X^{53}$ and $\zeta=X^3$. Compute each $g_j$ as
$$
 \frac{\omega-\omega^2}{3}(1-\omega\zeta^j)
       \sum_{k=0}^{52}(\omega^2\zeta^j)^k .
$$
Multiplication by its denominator $1-\omega^2\zeta^j$ is checked.
2. Form $U_b-1$. All 104 power-basis coefficients vanish modulo 53. Divide them by 53 and reduce their polynomial modulo $\Phi_3(X)^2$ in characteristic 53. The answers for $b=7,23$ are respectively $40(X+1)\Phi_3(X)$ and $32(X+1)\Phi_3(X)$. This gives precisely one further valuation because $\Phi_3(\eta)=(\zeta-1)/(\eta-1)$, and $\eta-1$ and $\eta+1$ are units at 53.

Consequently both Kummer extensions $B(U_b^{1/53})/B$ are unramified. Away from 53 the radicands are units and $Y^{53}-U_b$ has unit discriminant. At 53 write $U_b=1+\pi^{53}c$. Substituting $Y=1+\pi Z$ and dividing the polynomial by $\pi^{53}$ gives a monic integral polynomial with reduction $Z^{53}-Z-\bar c$. Indeed the intermediate coefficients of degrees 2 through 52 have positive valuation; the coefficient of $Z$ reduces to $-1$ by evaluating the expansion of $(1+\pi)^{53}=1$. The reduction is separable, so all roots lift after a finite unramified extension of the residue field. The field $B$ has only complex archimedean places.

The extensions are abelian because $B$ contains the 53rd roots of unity. Unramified Artin reciprocity therefore makes their Frobenius characters vanish on principal divisors. At a prime of residue-field size $s$ away from 53, the Frobenius exponent is given by $U_b^{(s-1)/53}$ in that residue field: Frobenius raises a chosen 53rd root of $U_b$ to its $s$th power modulo the prime. [Unramified Artin reciprocity, MIT 18.785](https://math.mit.edu/classes/18.785/2019fa/LectureNotes24.pdf#page=8)

## Applying the characters to the angular ratio

Use the local valuations of $z=(1-\omega F/E)/(1-\omega^2 F/E)$ from the [quadratic norm proof](angular53.md#projecting-the-divisor-to-a-quadratic-field). For odd $N$, its only possible support is above rational primes $q=1\bmod3$ and $q=\pm1\bmod53$. Every such prime splits completely in $H$. At each real place indexed by $\{j,-j\}$ write $e_j$ for its valuation of the energy and $t_j$ for the proposed signed valuation of the ordinary digit phase $E/\bar E$ at the chosen index. Take $t_j=0$ at inert digit-phase places $q=-1\bmod53$. At the pair of primes in $H$ the valuations of $z$ are $v_j,-v_j$ with
$$
    v_j\in\{-a_j,-a_j+2,\ldots,a_j\},\qquad a_j=e_j-|t_j|.
$$
At a split digit-phase place, the sum of the two exponents of the common ideal equals $|t_j|$ plus an even nonnegative integer. At an inert digit-phase place that sum is even. Subtracting the sum from $e_j$ and allowing either sign gives the asserted set.

For each $q$ choose a cube root $w\ne1$ in $\mathbb F_q$. Choose a primitive 53rd root $s$ in $\mathbb F_q$ when $q=1\bmod53$, or in $\mathbb F_{q^2}$ when $q=-1\bmod53$. Evaluate the product $U_b$ with $(\zeta,\omega)=(s,w)$, writing the value as $V_b$. Define
$$
 c_b(q)=
 \begin{cases}
   \log_s V_b^{(q-1)/53},&q=1\bmod53,\\
   -\log_s V_b^{(q+1)/53},&q=-1\bmod53 .
 \end{cases}
$$
In the second case $V_b^q=V_b^{-1}$ by $s^q=s^{-1}$. The logarithms have order 53 and are exact lookups.

At index $j$ the normalized character is $j^{-b-1}c_b(q)$. In fact permuting the factors by $j$ changes $U_b$ to its $j^{-b}$ power modulo 53rd powers, while the logarithm base changes from $s$ to $s^j$. In particular, the normalized character is even in $j$. At the other choice of $w$ its sign reverses.

For $q=1\bmod53$, a prime of $H$ splits into two primes of $B$ indexed by $j$ and $-j$ with equal normalized characters. For $q=-1\bmod53$, it stays prime in $B$ with residue degree two. Its raw Frobenius value has exponent $(q^2-1)/53$ on $V_b$, which is $-2$ times the logarithm at exponent $(q+1)/53$. Thus in either case the sum of raw characters above a prime of $H$ is twice the normalized character. The complex-conjugate prime in $H$ reverses both valuation and character. Applying reciprocity to the principal ideal $(z)$ in $B$ and dividing by four consequently gives
$$
  \sum_{q,j} v_j j^{-8} c_7(q)=
  \sum_{q,j} v_j j^{-24} c_{23}(q)=0\pmod{53}.
$$
The same $v_j$ must serve in both equations. Independence follows already at $q=211$, with the replay's $c_7=34$ and $c_{23}=36$. The two columns at $j=1,2$ are independent since $2^{-8}\ne2^{-24}\bmod53$. At $q=3181$ the two normalized values are $19,27$.

## Computing and checking the local data

For $q=1\bmod53$ the implementation uses the root convention of the [ordinary phase character](jacobi53.py). For $q=-1\bmod53$ it builds $\mathbb F_{q^2}$ from a quadratic nonresidue and takes a 53rd root of unity by powering an element of the norm-one group. It checks the root order. For fast evaluation it precomputes integer polynomials in $\eta$ for the two units up to 53rd powers, pairing inverse factors $g_j,g_{-j}$ and centering their combined exponents modulo 53. The chosen value of $\eta$ is $s^{18}w^2$ since its cube is $s$ and its 53rd power is $w$.

Real places are indexed by $s^j+s^{-j}$ for $1\le j\le26$. When $q$ occurs to higher exponent, lift $y=s+s^{-1}$ using the monic polynomial $1+\sum_{i=1}^{26}C_i(y)$ with $C_0=2$, $C_1=y$, $C_{i+1}=yC_i-C_{i-1}$. Its roots are distinct modulo $q$ since $q\ne53$. The code directly checks the lifted polynomial and requires the sum of all local valuations to equal the norm exponent.

The API is `test = prepare(factors, profile)`, followed by `test(terms)`. The input must have a verified **odd** norm factorization supported on $q=\pm1\bmod53$, a full 26-entry profile for $18-\sum_i d_i(\zeta^{2^i}+\zeta^{-2^i})$, and valid signed terms in the [ordinary phase convention](character53.md#the-test). Apply the simpler [quadratic filter](angular53.py) first. A failed simultaneous congruence excludes the divisor. Passing provides a candidate for the ordinary phase and binary tests.

Run `python3 -B angular53_kummer.py` with Python 3.12 and python-flint 0.9.0. Controls include both primary-unit computations, symbol values at three primes, the independence determinant, higher-power traces at both splitting types, three actual real-autocorrelation words and a quadratic-norm candidate rejected by the two new characters. One positive word has an asymmetric phase of denominator norm $2,965,351$.

On the first 2,000 profiles of the [quadratic sample](angular53.md#sample-cost), all 1,719 remaining signed patterns failed these two congruences. Reproduce the sample using `python3 -B angular53_kummer.py --sample FILE --count 2000`. These counts concern that sample of odd profiles.
