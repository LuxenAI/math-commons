# A quadratic norm test for the length-53 affine search

<!-- digest -->
Suppose the words in a length-53 ternary Legendre pair are affine copies. Let $N$ be the common spectral norm and $R$ the norm of the denominator of either word's common phase. There must be integers $x,y$ with
$$
                 N/R=x^2+xy+40y^2 .
$$
For the remaining odd norms this gives a test using only the prime factors of $N$ and the proposed integer $R$. On a sample of 2,000 profiles, the test excluded 3,687 of 5,406 phase patterns before the Jacobi or binary reconstruction steps. [Implementation](angular53.py)
<!-- /digest -->

## A second norm-one element

Put $K=\mathbb Q(\zeta_{53})$, let $K^+$ be its real subfield, and let $E,F,G$ be the three digit-class sums, with sizes $17,18,18$. The [affine reduction](real-pair.md#decimations) gives real autocorrelation. Thus $t=F/E\in K^+$, $D=(E,F,G)=(E,F)$, and the common phase $r=E/\bar E$ has ideal $D/\bar D$. Write $R$ for the absolute norm of its reduced denominator ideal, $M$ for the ideal norm of $D$, $Q=E\bar E(1+t+t^2)$ and $N=\operatorname{Norm}_{K^+/\mathbb Q}(Q)$. We have $R\mid M\mid N$, $N\equiv R\equiv1\bmod3$, and $M/R$ is a square. The only possible odd prime factors of $N$ are $\pm1\bmod53$. The even case has $v_2(N)=26$ and $2\nmid M$. [Ideal bounds](real-pair.md#joint-ideal-restrictions) · [Prime support](affine53-norm.md)

Let $\omega$ be a primitive cube root of unity. In $H=K^+(\omega)$ consider
$$
        z=\frac{1-\omega t}{1-\omega^2t}.
$$
Complex conjugation sends $z$ to its inverse. Moreover $H$ contains $k=\mathbb Q(\sqrt{-159})$, since $K^+$ contains $\sqrt{53}$ and $\mathbb Q(\omega)$ contains $\sqrt{-3}$.

At a prime $v$ of $K^+$ away from 3 and 53 write $e_v=v(Q)$. Write $w_v$ for the valuation of $D\bar D$ at any prime over $v$ in $K$; both extensions used here are unramified. With $U=E$ or $F$ of smaller valuation, the ratio $t'$ of the other digit transform to $U$ is real and integral at $v$. We have
$$
      e_v=w_v+v(1+t'+t'^2).
$$
Indeed the same choice realizes the smaller valuation at the conjugate prime as the ratio is real. If the ratio was inverted, the signed valuations of $z$ can only reverse: $(1-\omega/t)/(1-\omega^2/t)=\omega^2/z$. Thus the choice of $U$ does not affect their possible magnitudes. [Local valuation lemma](order29.md#common-ideal-valuations)

At a place where $\omega$ is in the residue field, $v$ splits into a conjugate pair in $H$. At most one of $1-\omega t'$ and $1-\omega^2 t'$ can vanish modulo either prime: simultaneous vanishing would require the unit $t'$ to have two distinct inverse values. Consequently the two valuations of $z$ are $\pm(e_v-w_v)$. At a place away from 3 and 53 with $e_v=0$, both valuations vanish. The primes over 3 and 53 contribute zero as well: $Q$ is a unit there, and the same integral-factor argument applies with $v(Q)=0$ even when the factors have a common root in the residue field. For odd $q\mid N$ with $q=2\bmod3$, the real residue degree is one, and $1+t'+t'^2$ is a unit. Such primes contribute zero to the divisor of $z$.

## Projecting the divisor to a quadratic field

For an odd rational $q\mid N$ with $q=1\bmod3$, both $q=\pm1\bmod53$ and $q=1\bmod3$ give complete splitting in $H$. Write $I_q,\bar I_q$ for its two primes in $k$. Under the ideal norm from $H$ to $k$, the pair over $v$ maps to the pair over $q$ with relative residue degree one. After choosing an orientation, the projected valuations are $s_q,-s_q$ where $s_q$ is a sum of the signed local residual exponents $\pm(e_v-w_v)$. Put $a_q=v_q(N/R)$. Summing the $w_v$ gives $v_q(M)$, as follows by taking the norm of $D\bar D$ from $K$. Since $M/R$ is a square,
$$
                    |s_q|\le a_q,\qquad s_q\equiv a_q\pmod 2 .
$$
For odd $q=2\bmod3$, the [valuation lemma](order29.md#common-ideal-valuations) gives $v_q(N)=v_q(M)$, so $a_q$ is even. Also $q$ is inert in $k$: it splits in the quadratic subfield of $K^+$ and is inert in $\mathbb Q(\omega)$.

At 2, if it divides $N$, there is one real place with residue degree 26, and $e_v-w_v=1$. It splits in $H$ since the residue field contains the cube roots. The prime 2 splits in $k$ since $-159=1\bmod8$. Each prime of $H$ above 2 therefore maps to its prime in $k$ with relative residue degree 26. Here $a_2=26$ and $s_2$ must be $26$ or $-26$.

Now form an integral ideal $J$ of $k$ of norm $m=N/R$. At every split $q$ assign the exponents $(a_q+s_q)/2$ and $(a_q-s_q)/2$ to $I_q,\bar I_q$. At the inert primes use the rational ideal $(q^{a_q/2})$. The principal element $\operatorname{Norm}_{H/k}(z)$ generates $J/\bar J$. Therefore $[J]^2=1$ in the ideal class group of $k$.

The fundamental discriminant is $-159$. Its ten reduced forms are
$$
(1,1,40),\ (2,\pm1,20),\ (3,3,14),\ (4,\pm1,10),\
(5,\pm1,8),\ (6,\pm3,7).
$$
They follow from $|b|\le a\le c$ and $a\le\sqrt{159/3}$. Taking successive powers of a prime over 2 gives all ten, as the replay checks. Thus the unique nontrivial class of order two corresponds to $(3,3,14)$. Every integer this form represents is zero or two modulo 3. Our ideal has norm $m=1\bmod3$. By the form–ideal correspondence $J$ is principal. Its generator lies in $\mathbb Z[(1+\sqrt{-159})/2]$, proving the displayed norm identity. In the even case the generator is primitive at 2 because only one of the two dyadic primes occurs. [Quadratic ideals and binary forms, MIT 18.785](https://math.mit.edu/classes/18.785/2018fa/ProblemSet7.pdf#page=4) · [Reduced forms and the form class group](https://flintlib.org/doc/qfb/class-group.html)

## The finite test

For each odd split $q$ in $m$, take an odd square root $b$ of $-159\bmod q$. Reduce the form $(q,b,(b^2+159)/(4q))$ and look up its class, using the prime over 2 as generator. Write $c_q$ for its exponent modulo five. Changing the square root negates $c_q$, which has no effect since the allowed $s_q$ are symmetric. For $q=2$ set $c_2=1$. Try
$$
       \sum_{q\,\text{split in }k} s_q c_q=0\pmod5
$$
with each odd $s_q$ ranging from $-a_q$ to $a_q$ in increments of two, and with the two choices stated above at 2. An inert prime exponent must be even. This search is equivalent to having a class of order dividing two among the ideals with these exponents. Since $m=1\bmod3$, such an ideal must be principal as just proved. A failure excludes the proposed denominator. Passing leaves the individual places in $H$, the original phase, and the binary indicators to be tested.

The [checker](angular53.py) exposes `possible(factors, denominator)`, where `factors` is the complete, already verified mapping $q\mapsto v_q(N)$ and `denominator` is the proposed $R$. For existing signed phase terms use $R=\prod q^{|t|}$. Apply it after confirming the affine odd-prime support and before generating Jacobi vectors. Different support assignments with the same $R$ share the result.

Run `python3 -B angular53.py` using Python 3.12 and python-flint 0.9.0. The controls compare 275 odd cases and four primitive dyadic cases against direct searches for $4m=a^2+159b^2$. They also reconstruct two actual real-autocorrelation words from their stated binary masks, verify every nonzero lag, and verify their factorizations. One has even energy and reflection phase. The other has odd energy and denominator $2,965,351$ verified against an explicit phase.

### Sample cost

On the first 2,000 profiles of the retained phase-pattern stream with SHA-256 `9e5c70ba3555a243f1fdcd13c4feff92642beb27679870ca389b81af4dcec4d1`, 726 profiles and 1,719 of 5,406 signed patterns pass. Their support uses 983 distinct rational primes, down from 2,681 before the test. The filter itself took 0.05 single-process CPU seconds after factorization on this run. Coverage and timings describe this ordered sample. The optional command `python3 -B angular53.py --sample FILE --count 2000` independently recomputes each sample norm and checks its prime factors before timing the filter.
