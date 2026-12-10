# The two-by-two prime split at seventeen columns

<!-- digest -->
In the [seventeen-column model](saturation.md), $p=kd$ cannot have exactly two distinct primes dividing $k$ and exactly two dividing $d$, with **arbitrary exponents**. The proof uses neighboring character orders and a diameter argument for conditional averages. No enumeration of words or parameters is needed.
<!-- /digest -->

Use the notation, [prime-power rules](saturation.md#prime-powers-and-mixed-orders) and [primitive support bound](saturation.md#two-bounds-on-the-support) at $q=17$. Suppose

$$
 k=ST,\qquad d=RV,\qquad
 S=s^a,\quad T=t^b,\quad R=r^c,\quad V=v^e
$$

for four distinct primes and positive exponents. Thus $p=STRV$, $d=8k\pm1$, $k\ge23$, $3\nmid p$, $p$ is odd, and $L=2(17p+1)$. At every nontrivial character order we have
$16(X_1+X_2)+Y_1+Y_2=L$, where $X_i,Y_i$ are squared transform magnitudes for $\alpha_i,\gamma_i$. At most one of $\alpha_i,\gamma_i$ is active for each $i$. At the primitive order $p$ both $\alpha_i$ are active by the seven-prime support bound.

## Two tools for neighboring orders

If $m>1$ and $m\ell^j\mid p$ for a prime $\ell\nmid m$, the orders $m$ and $m\ell^j$ must share an active transform. Otherwise, at a chosen primitive $m$-th root, each active transform would reduce to zero modulo a prime ideal above $\ell$, by the argument of [the mixed-order proof](saturation.md#prime-powers-and-mixed-orders). This would force $L\equiv0\pmod\ell$, impossible since $L\equiv2\pmod\ell$.

We also need a stronger divisibility observation. If a word vanishes at every order $m\ell^j$ for $1\le j\le h$, its transform at any character of order $m$ is divisible by $\ell^h$ among algebraic integers. Indeed, take a primitive $m$-th root $z$ and write $F$ for the word polynomial. Then $F(zX)$ vanishes at every nontrivial $\ell^h$-th root, so it is divisible by $1+X+\cdots+X^{\ell^h-1}$. Monic division preserves algebraic-integer coefficients. Evaluate at $X=1$.

## The four choices of active components

Every order $s^i r^j$ with $1\le i\le a,1\le j\le c$ has one active $\gamma$ and the opposite active $\alpha$. The assignment is independent of the two exponents. To see this for the $r$ exponent, suppose a single $\gamma$ were inactive at one level and the other inactive at another level. Reducing both at order $s^i$ modulo a prime over $r$ would force $Y_1+Y_2=L$ there to vanish modulo $r$. For the $s$ exponent use the $\alpha$ transforms at order $r^j$ instead. The same argument applies to $SV,TR,TV$. Thus we can speak of the active $\gamma$ for each of the four blocks, with all exponents positive in its two primes.

For fixed $S$, the active $\gamma$ must differ between $SR$ and $SV$. Otherwise the other $\gamma_i$ at order $s$ has transform divisible by both $R$ and $V$, hence by $d$. Its transform is also divisible by $1-\omega$ by subtracting 1 from each symbol at a nontrivial frequency. Therefore $Z=Y_i/(3d^2)$ is an algebraic integer. Every conjugate of $Z$ lies in $(0,L/(3d^2)]$ by activity at order $s$ and the energy identity. This upper bound is below 2 since $d=8k\pm1$ and $k\ge23$. All conjugates of $Z-1$ have modulus less than 1, forcing $Z=1$ by the integral norm. But reduction at a prime above $s$ sends $Y_i$ to the squared whole sum $d^2$, contradicting $Y_i=3d^2$. The same reasoning applies to $T$.

For fixed $R$, if $SR,TR$ have the same active $\gamma_i$, the corresponding $\alpha_i$ vanishes on both. At every nonprincipal character of $\mathbb Z_R$ the transform of its compression to $R$ positions is divisible by $ST=k$ by the divisibility observation. At zero this follows from $|a_i|=2k$ and $a_i$ integral. Each compressed coefficient is then divisible by $k$ in $\mathbb Z[\omega]$. Indeed Fourier inversion shows that $R$ times that coefficient divided by $k$ is an algebraic integer in $\mathbb Q(\omega)$, and $\gcd(R,k)=1$. Each coefficient is nonzero because it sums $p/R$ cube roots and $3\nmid p/R$. Parseval consequently gives

$$
 R^2 k^2\le 4k^2+(R-1)L/16.
$$

Since $L/(16k^2)=17\pm17/(8k)+1/(8k^2)<18$, this forces $R\le17$. The same assignment would also hold in the $V$ column by the preceding paragraph, giving $V\le17$. As $17\nmid p$ by coprimality with $q$, the two largest eligible distinct prime powers are 13 and 11. Thus $d\le143$, impossible since $d\ge8k-1\ge183$.

After exchanging components if needed, the assignments are therefore

| Active exceptional transform | $R$ | $V$ |
|---|---|---|
| $S$ | $\gamma_1$ | $\gamma_2$ |
| $T$ | $\gamma_2$ | $\gamma_1$ |

## Every three-prime order has only the two row transforms

Each order involving exactly three of these primes has, by deleting one prime power at a time, two neighboring mixed orders with complementary sets of active transforms. For example $s^i r^j v^h$ neighbors $s^i r^j$ and $s^i v^h$. It must meet both sets. It cannot activate a row and its own exceptional transform together. Thus it has either both $\alpha$ transforms or both $\gamma$ transforms active.

At the largest exponents for any three primes, this order neighbors $p$ and must have both $\alpha$ transforms active. Decreasing exponents cannot switch to both $\gamma$ transforms. Indeed if two levels of a single exponent had opposite choices, then on deleting that prime altogether every transform would vanish modulo a prime over the deleted prime, contradicting the energy identity at the remaining nontrivial order. This proves the assertion for every choice of positive exponents.

## Two incompatible deterministic slices

Write the position by its four CRT coordinates. Consider the conditional average

$$
 B(x_R,x_S)=\frac1{TV}\sum_{x_T,x_V}\gamma_1(x_R,x_S,x_T,x_V).
$$

At every character with nontrivial $R$ and $S$ parts, the corresponding full transform of $\gamma_1$ is divisible by $TV$ by the three-prime result and the divisibility observation. Thus the transform of $B$ there is an algebraic integer. At characters with nontrivial $R$ part only, it vanishes.

Take a difference $\Delta=B(x_R,x_S)-B(x'_R,x_S)$. Fourier inversion cancels the terms with trivial $R$ part, so $RS\Delta$ is an algebraic integer. Also $TV\Delta\in(1-\omega)\mathbb Z[\omega]$ directly from the symbols. Since $RS,TV$ are coprime and $\Delta\in\mathbb Q(\omega)$, we obtain $\Delta\in\mathbb Z[\omega]$ and then $\Delta\in(1-\omega)\mathbb Z[\omega]$, using $3\nmid TV$.

Some such difference is nonzero because the $RS$ block is active for $\gamma_1$. Its modulus is at least $\sqrt3$. The two conditional averages lie in the convex hull of the cube roots of unity, a triangle with diameter $\sqrt3$. Two points attaining that distance are distinct vertices. For example, the difference is an average of ordered differences of cube roots, all of modulus at most $\sqrt3$, and equality requires all differences to coincide. Each of the six nonzero ordered differences identifies its ordered pair uniquely. Thus there are two fixed choices of $(x_R,x_S)$ on which $\gamma_1$ is constant across all $(x_T,x_V)$, with distinct constants.

The same argument for the active $TV$ block yields a fixed choice of $(x_T,x_V)$ on which $\gamma_1$ is constant across all $(x_R,x_S)$. Its intersections with the two preceding slices would have to carry both distinct constants. This contradiction completes the exclusion.
