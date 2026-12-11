# Prime divisors of the energy for an order-four affine copy at 53

<!-- digest -->
Suppose one word of a length-53 ternary Legendre pair is an affine copy of the other. Every odd prime divisor of its real spectral norm must be $1$ or $-1$ modulo 53. The exponent of 2 in that norm is either zero or 26. No bound on the common-phase denominator is assumed. In the even case a binary convolution determines the other two digit classes from the first, up to their interchange. The [separate profile search](affine53-even.md) then excludes the even case. These restrictions do not exclude all affine copies.
<!-- /digest -->

## The thirteen coefficients

Use the [affine-copy reduction](real-pair.md#decimations). It gives counts $(17,18,18)$, real autocorrelations and slope $u=\pm23$ satisfying $u^2=-1$ modulo 53. Let $K=\mathbb Q(\zeta)$ for a primitive 53rd root, and let $K^+$ be its real subfield. The normalized spectral energy $Q=|\widehat X(1)|^2/3$ belongs to $\mathcal O_{K^+}$ and $Q+\sigma_u Q=36$. Both words have positive energy at every nonprincipal frequency. Write $e_a=\zeta^a+\zeta^{-a}$, $h_i=2^i\bmod53$ and
$$
 D=Q-18=\sum_{i=0}^{12}d_i(e_{h_i}-e_{u h_i}),\qquad
 d_i=\frac{M_X(h_i)-17}{2}\in\mathbb Z
$$
where $M_X(s)$ counts equal symbols at displacement $s$. On all nonzero indices the coefficient list $d(s)$ satisfies $d(-s)=d(s)$ and $d(us)=-d(s)$. Its principal Fourier value is zero. The other values have absolute value below 18. By Parseval for this list of 53 coefficients with $d(0)=0$,
$$
 53\cdot4\sum_{i=0}^{12}d_i^2
 =\sum_{k=1}^{52}|\sigma_k D|^2<52\cdot18^2.
$$
Thus $\sum d_i^2\le79$ and $|d_i|\le8$.

Let $N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)$. The prime 53 does not divide it since $Q\equiv18\pmod{1-\zeta}$. The [joint ideal argument](real-pair.md#joint-ideal-restrictions) shows $3\nmid N$. For another prime $q$ the residue degree in $K^+$ is its multiplicative order modulo 53 up to sign, hence $1,2,13$ or 26. If this order is even, the Frobenius subgroup contains the unique involution $\sigma_u$ of $K^+$. At a place dividing $Q$, both $Q$ and $\sigma_u Q$ would vanish, giving $q\mid36$. This excludes both even degrees for odd $q$. It remains to exclude degree 13.

## The two Frobenius orbits

Suppose the residue degree is 13. The Frobenius action together with inversion generates the index-two subgroup of squares modulo 53. Choose a primitive 53rd root $z$ in a residue field on which $Q$ vanishes. Its value is zero at all square powers of $z$. At every nonsquare power it is 36, since $u$ is a nonsquare and $Q+\sigma_u Q=36$. Thus $D$ at frequency $k\ne0$ is $-18\chi(k)$ in this field, where $\chi$ is the quadratic character modulo 53.

Fourier inversion gives
$$
 d(s)\equiv c\chi(s)\pmod q\ (s\ne0),\qquad 53c^2\equiv324\pmod q.
$$
Indeed the quadratic character is even, its Fourier transform equals $g\chi$ where $g=\sum\chi(j)z^j$, and $g^2=53$. The last identity follows from the quadratic character autocorrelation (52 at zero, $-1$ elsewhere), as in the [Gauss calculation](real-pair.md#decimations). Hence $c=-18/g$, which already belongs to $\mathbb F_q$ as the integer coefficient $d(1)$.

For $q\ge17$ the integers in $[-8,8]$ are distinct modulo $q$, so $d(s)=d(1)\chi(s)$ holds as an integer identity. This exact profile is impossible: positivity gives $|d(1)|\le2$, and then $N=(324-53d(1)^2)^{13}$ has possible prime divisors $2,3,7,271$. Their orders modulo 53 are $52,52,26,26$ respectively. All their prime ideals in $K$ are fixed by conjugation, contradicting the nontrivial [common-phase divisor](prime.md#what-a-nonsymmetric-mate-forces) required after the [single-reflection exclusion](replay53.md).

Below 17 the only primes of real residue degree 13 are 7, 11 and 13. At 11 and 13 the least possible absolute residue for $c$ is 5, contradicting $\sum d_i^2\le79$. At 7 choose the overall sign so that the baseline is $2\chi$. In each of the thirteen slots the actual coefficient is either the baseline or $-5\chi$. Two changes would give squared sum $11\cdot4+2\cdot25=94$. Zero changes gives the already excluded exact character. With one change at $h$, multiplying the frequency index by $h^{-1}$ and adjusting the overall sign gives the energies shifted by 18 as
$$
 2g_0\chi(k)-7(e_k-e_{23k}),\qquad
 g_0=\sum_{j=1}^{52}\chi(j)\zeta^j=\sqrt{53}
$$
for the standard complex root $\zeta=\exp(2\pi i/53)$. The positive sign can also be certified by summing the cosine intervals in the replay below. For $k=3$ the character is $-1$, and $e_3-e_{16}>1$. The absolute value exceeds $2\sqrt{53}+7>18$. This excludes 7 and completes the proof that every odd prime dividing $N$ is $\pm1$ modulo 53.

## The exponent at 2

The prime 2 has order 52 modulo 53, so it is inert in both $K$ and $K^+$. If $4\mid Q$ in the ring of integers then all 53 coefficients of $Q$ agree modulo 4. Indeed eliminating $\zeta^{52}$ via $\Phi_{53}$ leaves an integral basis, and $\mathcal O_K\cap K^+=\mathcal O_{K^+}$. The coefficient at zero is 18, so the $d_i$ are 2 modulo 4. The squared-sum bound forces each $d_i=\pm2$ since $12\cdot4+6^2=84>79$.

Fix the overall sign so $d_0=2$. The [exact replay](affine53_norm.py) tests all 4,096 choices of the twelve other signs at the thirteen frequencies $k=h_i$. Each rounded value $c(a)$ for $256e_a$ has error less than $1/2$ by the [certified cosine grid](reflect.py). For
$$
 z=\sum_i d_i(c(kh_i)-c(23 k h_i)),
$$
the absolute error from $256\sigma_k D$ is less than $\sum |d_i|$. The only assignment not ruled out by the strict power ceiling is $d_i=2(-1)^i$. This is the excluded exact character. Hence $v_2(Q)\le1$ and $v_2(N)\in\{0,26\}$.

## Binary conditions in the even case

Write $E,F,G$ for the indicator polynomials of the three digit classes and use the same letters for their values at a primitive root. The [real-energy formula](prime.md#a-common-phase-for-the-three-digit-classes) is $Q=E\bar E(1+F/E+(F/E)^2)$. At 2 the denominator $E$ is a unit: no nonconstant binary indicator of degree at most 52 is zero modulo the irreducible $\Phi_{53}$. If $2\mid Q$, then $F/E$ is one of the two nontrivial cube roots modulo 2.

Here these elements have simple binary polynomials. Set $P(T)=\sum_{j\ne0,\,\chi(j)=1}T^j$ and let $P'$ use the nonsquares. Doubling exchanges the two sets, so at a primitive root modulo 2, $P^2=P'$ and $P+P'=1$. Hence either
$$
 F(T)=P(T)E(T)\quad\text{or}\quad F(T)=P'(T)E(T)
 \quad\text{in }\mathbb F_2[T]/(T^{53}-1).
$$
Vanishing of the difference at the primitive root handles $\Phi_{53}$. It vanishes at 1 as well because $|F|=18$ and both multiplier lists have size 26. These factors are coprime. The equation means cyclic convolution modulo two and requires $E,F$ to be disjoint binary lists of sizes 17 and 18. The other choice of multiplier interchanges $F$ and $G$: on summing both convolutions one gets $1+E_j$ at position $j$ since $|E|$ is odd.

One more bit of precision yields a restriction on the size-17 indicator alone. Interchange $F,G$ so $F=PE$ modulo 2. In the **integer** cyclic group ring define $H=(PE-F)/2$ coefficient by coefficient. Write $\eta=P(\zeta)$, so $2\eta+1=\sqrt{53}$ and $\eta^2+\eta=13$. At $\zeta$ we have $F=\eta E-2H$. Since $E\bar F=\bar E F$, also $E\bar H=\bar E H$. Substituting in the energy gives
$$
 Q/2=7E\bar E-(2\eta+1)H\bar E+2H\bar H.
$$
Thus modulo the prime above 2,
$$
 J=(E+H)\bar E\equiv Q/2\ne0,\qquad \sigma_u J=J.
$$
Here $Q/2$ is a unit by the valuation bound, and $\sigma_u(Q/2)=18-Q/2$. The residue field of $K$ is $\mathbb F_{2^{52}}$; as $u$ has order four, its fixed field is $\mathbb F_{2^{13}}$. For fixed nonzero $E$ the resulting condition puts $H$ in $E+(1/\bar E)\mathbb F_{2^{13}}$, excluding $H=E$. It already implies the reduction of the mixed reality equation since $\sigma_u^2$ is conjugation.

The test can use only the 53 bits of $E$. For $c_j=(PE)_j$ each bit of $H$ equals $\lfloor c_j/2\rfloor\bmod2=\binom{c_j}{2}\bmod2$, a quadratic function of the bits of $E$. Compute the cyclic binary list $j=(E+H)*E^{\rm rev}$, where reversal negates the position. Require this list to be nonconstant and invariant under index multiplication by 23. The nonconstant condition is exactly nonvanishing at the primitive root. Invariance there is equivalent to equality of the lists since the augmentation of their difference is also zero, giving both factors of $T^{53}-1$. These are necessary cubic equations over $\mathbb F_2$. For example the 17-element set in the unit test gives a disjoint $F$ of size 18 but has $j_1\ne j_{23}$, so this lift rejects a partition admitted by the weight and disjointness conditions.

The local energy equations do allow valuation one. In the 2-adic completion of $K^+$ take $Q=18+4\sqrt{53}$, so $Q+\sigma_u Q=36$ and $v_2(Q)=1$. With $E=1$, the equation $F^2+F+1=Q$ has roots by Hensel lifting since the residue field contains $\mathbb F_4$ and the derivative is a unit. Take $G=-1-F$. This is only a local example: it does not have the required binary indicators or satisfy the archimedean bounds. Thus a proof ruling out valuation one must use constraints beyond these local equations. The [complete even-profile search](affine53-even.md) supplies those global constraints. It leaves odd $N$ unresolved.

Run `python3 -IB affine53_norm.py` from this directory. The unit tests cover small orders and residues, the single-change estimate, the complete thirteen-sign control the binary convolution identity and the cubic rejection control. They do not enumerate words or phase denominators.
