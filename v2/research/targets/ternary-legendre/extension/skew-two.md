# Two nonreal autocorrelation lags at periods 53 and 59

<!-- digest -->
Suppose a complementary ternary pair of period $p=53$ or $59$ has exactly two undirected nonreal lags. Every common prime divisor of two of a word's cyclotomic color transforms lies over a rational prime $q\equiv\pm1\pmod p$. Equal winding magnitudes force the three transforms to be pairwise coprime. In the odd-amplitude case a binary invariant shared by the two words has full field degree 52 or 58. At 53 an equal odd amplitude can be at most 5; at 59 an equal amplitude 7 requires a specific relative lag. These are necessary conditions. Two-lag existence remains open.
<!-- /digest -->

## Shapes and rational primes

Use the [transition imbalance and composition conventions](skew-lags.md#the-parity-and-spectral-restrictions). Put $p=3h-1$, $z=\exp(2\pi i/p)$, $s_j=z^j-z^{-j}$ and let $E,F,G$ denote the class indicators evaluated at $z$, with sizes $(h-1,h,h)$. Then $E+F+G=0$. Suppose $D(t)=a$, $D(u)=b$ at distinct nonzero lags modulo sign, with no other skew lags. The coefficients of the skew product give
$$
\bar E F-E\bar F=a s_t+b s_u=:\Delta .
$$
Either both amplitudes are odd or both are even by the [parity lemma](skew-lags.md#the-parity-and-spectral-restrictions). A common prime ideal of two colors divides the third color and $\Delta$. It cannot lie over $p$: at $z=1$ none of the three class sizes vanishes modulo $p$.

The real part of each nonprincipal Fourier power is symmetric in the lag while the skew term reverses sign under $k\mapsto-k$. The total power of the pair is $6h$ at nonzero frequencies. Subtracting powers at $k,-k$ gives
$$
 \sqrt3\,|a\sin(2\pi kt/p)+b\sin(2\pi ku/p)|\le h .
$$
Orthogonality of the two distinct sine functions yields
$$
 3p(a^2+b^2)\le 2(p-1)h^2. \tag{1}
$$

**Short polynomial.** A common dilation sends $t,u$ to representatives $m,n$ with $1\le |m|,|n|\le7$. For each ratio modulo sign the [replay](skew-two.py) tries the at most 29 possible multipliers; the maximum of the least attainable coordinate bound is 7 at both periods. Changing the coefficient sign when a position changes sign gives
$$
 \frac{\Delta}{z-z^{-1}}=\pm a U_{|m|-1}(z+z^{-1})\;\pm b U_{|n|-1}(z+z^{-1}),
$$
after this Galois change of coordinates. Here $U_0=1$, $U_1=X$, $U_{j+1}=XU_j-U_{j-1}$. The right side has degree at most 6. Its two monic summands have different degrees. Consequently a prime $q\ne p$ not dividing both $a,b$ can divide $\Delta$ at a primitive root only if the residue degree of $z+z^{-1}$ is at most 6. That degree is the order of $q$ in $(\mathbb Z/p)^\times/\{\pm1\}$: equality of two root sums $v+v^{-1}$ identifies the same unordered pair of roots of a quadratic.

At 59 the real Galois group has prime order 29. This leaves only $q\equiv\pm1\pmod{59}$ unless $q\mid\gcd(a,b)$. At 53 the real group has order 26, leaving the residues $\pm1$ and $\pm23$ unless both amplitudes vanish modulo $q$.

**Primes dividing both amplitudes.** At 53, (1) restricts such rational primes to $2,3,5,7$. The first three have order 52 modulo 53, so no nonempty proper binary indicator vanishes at their primitive field factor. The binary-code certificate below excludes 7 as well. At 59 there is a stronger statement independent of the number of skew lags. A prime of residue degree 58 cannot divide a single proper nonempty indicator. For degree 29, the two primitive factors modulo $q$ are exchanged by inversion. If all classes vanish on one factor then every $A\bar A$ vanishes on both. Its coefficient list is constant modulo $q$, with value $|A|$ by the coefficient at zero. Augmentation gives $q\mid |A|(59-|A|)$ for each class. Hence $q\mid\gcd(19\cdot40,20\cdot39)=20$. The prime 2 has degree 58, and the certificate below excludes 5. This rules out every degree-29 or degree-58 common divisor for **any** ternary partition of sizes $(19,20,20)$ at period 59, regardless of a mate.

**The order-four primes at 53.** Such a prime has $q\equiv\pm23\pmod{53}$ and cannot divide either nonzero amplitude by (1), since the smallest rational prime in these residues is 23. If $\mathfrak p$ over $q$ divides both $E$ and $F$, inversion fixes $\mathfrak p$ because $q^2=-1\bmod53$. Therefore (unlike mere vanishing of the determinant) $\Delta\in\mathfrak p^2$. Its Frobenius conjugate also belongs to $\mathfrak p^2$. Normalize $t=1$ and write $u=r$ up to sign, $2\le r\le26$. Eliminating one coefficient from the two determinants shows that
$$
 B_r=s_1s_{23r}-s_rs_{23}\in\mathfrak p^2.
$$
Specifically, multiply $\Delta$ by $s_q$ and its Frobenius conjugate by $s_1$, then subtract. The result is $\pm b B_r$, with $b$ invertible at $\mathfrak p$. Conjugation and the automorphism $z\mapsto z^{23}$ both fix $B_r$, since $23^2=-1\bmod53$. Its absolute rational norm in their common degree-13 fixed field is the positive fourth root of its full norm.

| Degree-13 absolute norm | 53 | 1,219 | 4,399 | 16,801 | 38,107 | 10,646,057 |
|---|---:|---:|---:|---:|---:|---:|
| Number of ratios $r$ | 4 | 8 | 4 | 4 | 4 | 1 |

The [exact norm replay](skew-two.py) forms multiplication by each $B_r$ on $1,z,\ldots,z^{51}$, takes its fraction-free determinant, verifies the fourth power and factors the resulting small integer. Among all primes in the two designated residues, only 23, 83 and 719 occur; each has valuation exactly one when it occurs. Thus the full norm has $q$-valuation at most four. The inclusion $B_r\in\mathfrak p^2$ would give valuation at least eight, since $N(\mathfrak p)=q^4$. This eliminates the remaining exceptional residues. At either period every common prime lies over $q\equiv\pm1\pmod p$.

## Equal amplitudes and resonant lags

If $|a|=|b|$, the normalized sum or difference $s_t\pm s_u$ factors as
$$
 (z^{(t\pm u)/2}-z^{-(t\pm u)/2})(z^{(t\mp u)/2}+z^{-(t\mp u)/2}),
$$
where the exponents use the inverse of 2 modulo $p$. The first factor is supported only over $p$, and the second is a unit since $\Phi_p(-1)=1$. Any common prime consequently lies over $p$ or a divisor of $|a|$. Augmentation excludes $p$, and (1) makes the latter too small to be $\pm1\bmod p$. Thus **each two color transforms generate the unit ideal**. This argument works for both parities.

The same coprimality holds whenever the oriented determinant is an integer multiple of $3s_t-s_{3t}$ or $2s_t\pm s_{2t}$. In the first case $3s_t-s_{3t}=-s_t^3$. In the other two cases use $s_{2t}=s_t(z^t+z^{-t})$ and $2\pm(z^t+z^{-t})$: the plus sign gives a unit, and the minus sign has only the prime over $p$. In each case the integer multiplier is bounded by (1).

## The odd case over the binary residue field

Let $K=\mathbb F_{2^{p-1}}$ and use the same symbols for primitive projections in $K$. Inversion, now denoted by a bar, is the $2^{(p-1)/2}$ power because 2 is primitive at both primes. If both amplitudes are odd, then
$$
\delta=(z^t+z^{-t})+(z^u+z^{-u})\ne0,
\qquad
L=E\bar E+F\bar F+\bar E F,
\qquad L+\bar L=\delta .
$$
In particular the two indicators $E,F$ are linearly independent over the fixed field. For a complementary pair the two values of $L$ coincide under the common normalization. Indeed at a primitive root the ordinary spectral power divided by three is $E\bar E+F\bar F-\omega E\bar F-\omega^2\bar E F$. Reducing modulo two gives $L+\omega\delta$ for a fixed choice of the cubic root; the two words have the same $\delta$ and their normalized powers sum to $2h=0\bmod2$.

The degree of $\delta$ is its orbit size under squaring. Any equality of its Frobenius conjugates must already preserve its four-position support: their difference has at most eight nonzero coefficients and cannot be a nonzero multiple of the irreducible $\Phi_p$. On undirected lags the stabilizer of a two-element set has order at most two, because rotations act freely on the individual lags. At 59 this gives degree 29. At 53 it gives 26 except when $u/t=\pm23$, where it gives 13. The field generated by $L$ contains $\delta$ and is not contained in the fixed field. Inspecting the divisors of 52 or 58 now forces $L$ to have **full degree 52 or 58**, respectively. At 53, inversion fixes $\omega\in\mathbb F_4$, so the physical reduced spectral energy $L+\omega\delta$ also has full degree by the same argument. At 59 inversion interchanges $\omega,\omega^2$ and that last energy is fixed by inversion.

The odd case uses a nonhomogeneous binary equation. For fixed $E$, put $R=F/E$ at the primitive root and $A=E\bar E$. Then $R+\bar R=\delta/A$. One particular solution is $R_0=\delta/((1+z)A)$ since $(1+z)^{-1}+(1+z^{-1})^{-1}=1$. All solutions differ by an element of the fixed field. The particular solutions for all pairs of lag positions can be assembled as sums of 26 individual lag contributions. The zero-augmentation lift and the condition $E\cap F=\varnothing$ are still required. An all-real or single-skew homogeneous scan does not cover these words.

## An integer amplitude test

Retain both Gram matrices and the two signs of the test vector from the [single-lag negative-form certificate](skew-lags.md#an-exact-certificate-for-a-negative-mate-form). Write $v_j=C_j+i\sqrt3 H_j$ and $I_s=\sum_j(H_jC_{j+s}-C_jH_{j+s})$. For either word the smaller form on $v,\bar v$ subtracts $9|aI_t+bI_u|$ from its real part. Adding the two nonnegative lower values cancels the unknown agreements and gives
$$
 9|aI_t+bI_u|\le(p+1)\sum_j |v_j|^2-\left|\sum_jv_j\right|^2. \tag{2}
$$
The [replay](skew-two.py) uses the same integer triangular waves and all frequency dilations. It normalizes the larger amplitude to $a>0$, takes $b>0$ by orienting the second lag, and tests every relative position $r=u/t\ne0,\pm1$ and every odd pair allowed by (1). At 53 equal odd amplitudes above 5 all fail. At 59 the only equal odd amplitude above 5 that passes is 7, and its oriented relative position must be 3 or 20, which are mutual inverses modulo 59. Multiple further unequal amplitude/lag combinations fail; the program prints the count of surviving oriented ratios for each amplitude pair. A survivor has passed necessary integer inequalities only.

## Binary-code certificate

Let $\chi$ be the quadratic character, regarded as an integer cyclic vector with value zero at the origin. Its primitive eigenvalues are $\pm\tau$ with $\tau^2=\chi(-1)p$, by the quadratic Gauss sum identity. At $(p,q)=(53,7)$ take $r=2$ and at $(59,5)$ take $r=1$, so that $r^2=\chi(-1)p\bmod q$. At both parameters the order of $q$ is $(p-1)/2$. Thus the two primitive irreducible factors correspond exactly to the eigenvalues $\pm r$. Their binary support counts agree by a common nonsquare dilation. Vanishing on the factor with eigenvalue $-r$ is equivalent to the cyclic congruence
$$
 (\chi-r)A+\frac{r}{p}\,A(1)J=0\pmod q.
$$
The last term imposes no extra requirement on the augmentation. Row reduction gives 26 pivots and 27 free positions at 53, or 29 pivots and 30 free positions at 59. The replay splits the free binary choices into two halves. Each pivot gives two permissible residues; intersecting bit masks tests all right-half assignments for each left half. Every survivor is verified against all the unreduced cyclic equations.

At 53 the only binary supports are empty and full. At 59 there are exactly 120: empty, full, the 59 translates of the nonresidues and their complements for the chosen sign. Neither target color size 19 nor 20 occurs. The technique uses the [split binary assignment method](sharp59.md) on a different cyclic projection. Run `python3 -IB skew-two.py` for the two code censuses, the 25 crossed-product determinants and all geometry and amplitude controls.
