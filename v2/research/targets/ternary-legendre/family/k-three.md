# Necessary returns at three changed prime powers

<!-- digest -->
For $k=ST$ and exactly three changed prime powers, the two opposite four-prime blocks control two different missing transforms. If $H=5$ or $7$, both ordinary transforms must be active together at some five-prime order. For every $H$, if $k\ge165^4 H^6$, there must also be an order with both exceptional transforms active. Their exponent tuples must differ in at least two coordinates. In particular, above this bound at least two prime powers must have exponent greater than one. A [separate integer test](k_three.py) excludes square-free $p$ when $H=5$ or $7$. Other cases remain open.
<!-- /digest -->

## Notation and the two missing transforms

Use [the two-prime setup](k-ratio.md#setup) at 17 columns, including $k=ST>10^8$ with $S<T$, $d=8k+e$, $e=\pm1$, $p=kd$, $L=34p+2$ and $H\in\{5,7,35\}$. Suppose there are exactly three changed full powers. Both orientations occur, so write $d=HUVZ$ with $U$ opposite $V,Z$ and $V>Z$. Put $N=VZ$.

The blocks $STUV,STUZ$ are [uniformly mixed](k-ratio.md#the-mixed-four-prime-block). Label the two components so that $A_2,G_1$ are active on $STUV$. Thus $A_1,G_2$ are absent there. Let $\mathcal B$ denote $STUVZ$, with all five exponents positive.

* At each order of $\mathcal B$ the active set must meet $\{A_2,G_1\}$. If $A_1$ returns, its partner $G_1$ is absent, so $A_2$ is required. Thus **both ordinary transforms** are active. If $G_2$ returns, both exceptional transforms are active by the same argument. In particular at a return of $G_2$ the two neighbors $SUVZ,TUVZ$ must each have an exceptional transform, and an ordinary transform by their respective neighbors $SUV,TUV$. Thus they are mixed at those levels.
* If the assignment on $STUZ$ differs from that on $STUV$, then every order of $\mathcal B$ must meet both complementary sets. Consequently $\mathcal B$ is entirely ordinary or entirely exceptional. The choice cannot change with any one exponent, since [orders differing by one exponent must share an active transform](composite.md#two-tools-for-neighboring-orders). Varying one exponent at a time connects the entire block.
* In general every return of $A_1$ and every return of $G_2$ must differ in **at least two** of the five exponents by this same rule. No assertion of uniformity is needed when the two mixed assignments agree.

## Counting the available characters

Fold $\alpha_1,\gamma_2$ to $n=p/H=STUVZ$ positions. Each folded entry is nonzero since it sums $H$ cube roots of unity and $3\nmid H$. The sums of Fourier powers are therefore at least $n^2$ by Parseval. In units of the total number $n$ of characters, the fractions needed for their nonprincipal supports are at least
$$
 b_A=\frac{16(1-4H^2/d^2)}{(34+2/p)H},
 \qquad b_G=\frac{1-H^2/k^2}{(34+2/p)H}.
$$
Indeed the principal powers are $4k^2,d^2$ respectively and the nonprincipal upper bounds are $L/16,L$. In particular $b_A>1/(2.126H)$ and $b_G>1/(35H)$.

Outside $\mathcal B$ the nonprincipal supports of these two words each have fraction at most
$$
 B=1/S+1/T+1/U+1/V.
$$
If all four indicated characters are nonprincipal and the $Z$ character is trivial, the order lies in the missing block $STUV$. When both mixed assignments agree, the same vanishing on $STUZ$ gives the stronger bound
$$
 B'=1/S+1/T+1/U+1/N.
$$
Indeed with the first three characters nonprincipal, outside $\mathcal B$ both $V,Z$ characters must now be trivial for either transform to contribute. Thus the fractions of all $n$ characters at which $A_1,G_2$ return inside $\mathcal B$ are at least $b_A-B,b_G-B$ respectively, and analogously with $B'$ when available.

## Lower bounds for the sizes of the factors

In the two pure exceptional projections, the sides containing $U$ are $C U$ and $D U$ with $CD=H$. The other changed factors $V,Z$ are opposite $U$ in both projections, while each unchanged prime stays with exactly one of the two component labels. Therefore [the single-projection inequality](alternate.md#a-collective-bound-for-each-split) gives
$$
 k<3.3^2 H^2 U^4,\qquad T<3.3 H^2 U^2.
$$
For each projection this uses that its smaller side is no larger than its side containing $U$. With $w=k^{1/4}>100$, we get
$$
 \frac1U<\min\left(\frac{\sqrt{3.3H}}{w},\frac{\sqrt{3.3}\,H}{\sqrt T}\right).
$$
Also [the linear bound](k-two.md#the-linear-bound) gives $U,V,Z<17S$, so
$$
 \frac1N<\frac{17SH}{8ST-1}<\frac{2.126H}{T},\qquad
 \frac1V<\frac{1}{\sqrt N}<\frac{1.46\sqrt H}{w},\qquad
 \frac1S<17\left(\frac{H}{8k-1}\right)^{1/3}.
$$

## At least one ordinary return when $H$ is a prime

If the two mixed assignments differ, the block $\mathcal B$ has just one type throughout. At the largest exponents the order $n$ is adjacent to $p=nH$ because $H$ is prime. The [primitive-order support bound](saturation.md#two-bounds-on-the-support) gives both ordinary transforms at $p$, since there are six distinct primes. Thus $\mathcal B$ is entirely ordinary.

Otherwise apply $B'$. For $S\ge100$, use $T>10^4$ and $H\le7$ to obtain
$$
 B'<0.01+0.0001+\sqrt{23.1}/100+2.126\cdot7/10^4<0.060.
$$
For $S<100$, we have $T>10^6$ and $8k-1<H(17S)^3$, so $S\ge29$ and
$$
 B'<1/29+10^{-6}+7\sqrt{3.3}/1000+2.126\cdot7/10^6<0.048.
$$
In either case $B'<1/(2.126H)$, forcing $A_1$ to return at some order.

## A uniform finite reduction unless both types return

For $H\ge5$ and $w>100$,
$$
 \frac{w}{S}< 8.501 H^{1/3} k^{-1/12}<1.833 H^{1/3},
 \qquad \frac{w}{T}<0.01.
$$
Combining the bounds gives
$$
 w B <1.833 H^{1/3}+0.01+(\sqrt{3.3}+1.46)\sqrt H
 <4.7\sqrt H.
$$
The last comparison follows at $H=5$ after division by $\sqrt H$, and the left side of that comparison decreases with $H$. If $k\ge165^4 H^6$, then $w\ge165H^{3/2}$ and $B<4.7/(165H)<1/(35H)$. Both transforms must return. Therefore the two mixed assignments coincide and at least two of $S,T,U,V,Z$ have exponents greater than one. In particular **different mixed assignments or at most one repeated prime imply $k<165^4 H^6$**, without a bound on any individual prime assumed in advance.

With the equal assignments now known, $B'$ gives a stronger necessary condition for the returns. For any subset of the five axes obtained by omitting just one axis, prescribe the maximum exponent in each of those four axes. At most one return type occurs with those prescriptions, by the exponent separation. Thus at least one type of return must be accounted for entirely by drops in those four axes. For a full power $P=q^a$ set $\delta_P=1/q-1/P$. This is exactly the fraction of characters of $C_P$ with positive but nonmaximal exponent. For **each** choice of omitted axis $J$,
$$
 b_G-B'\le \sum_{P\in\{S,T,U,V,Z\}\setminus\{J\}}\delta_P
$$
whenever the assignments coincide, since $b_A>b_G$. The inequality gives a direct test even below the uniform bound. In particular it needs two genuinely variable exponents when the left side is positive. The remaining question is whether the two separated types of return can coexist with the symbol and power equations.

## Square-free row count with one unchanged prime

This section excludes square-free $p$ when $H=5$ or $7$. Equivalently, a square-free row count with two primes in $k$ and four primes in $d$ is impossible, since [at least three powers must change](k-ratio.md) and [at least one must stay fixed](k-split.md). This additional conclusion uses a finite check.

### Two primes can be removed from the support bound

First suppose just $H$ and $Z$ are prime, allowing arbitrary exponents in $S,T,U,V$. Consider the four orders
$$
 STUV,\qquad STUVH,\qquad STUVZ,\qquad p.
$$
In this display only, the symbols denote **exact orders at full exponents**. The first has active set $\{A_2,G_1\}$, and the last has both ordinary transforms by the [primitive support theorem](saturation.md#two-bounds-on-the-support). Each middle order is adjacent to both endpoints. If $G_2$ were active at a middle order, it would need $G_1$ to meet the first endpoint and would then have no ordinary transform with which to meet the last endpoint. Thus $G_2$ is absent at all four orders. They account for $HZ\varphi(STUV)$ characters since $H,Z$ are prime. The [one-word support argument](k-many.md#a-support-bound-after-removing-any-one-prime) gives
$$
 \frac{\varphi(STUV)}{STUV}<\frac{33}{34}.
$$
Explicitly $p^2-d^2\le L(p-1-HZ\varphi(STUV))$, and the strict conclusion follows from $p^2-d^2>L(p/34-1)$ since $d^2/p=d/k<9$.

Now assume $p$ square-free. Then
$$
 \frac1S+\frac1T+\frac1U+\frac1V>\frac1{34}.
$$
This implies $k<160^4 H^2$ by the earlier $wB$ estimate, but we can avoid a scan of that interval. Since $T>10^4$, if all three of $S,U,V$ exceeded 102 the sum would be below $3/103+1/10^4<1/34$. Therefore one of $S,U,V$ is at most 102.

### Three bounded enumerations

The [checker](k_three.py) splits these alternatives into disjoint branches, retaining some extra candidates to avoid unnecessary factorizations. The primes are coprime to $2\cdot3\cdot17$. Use $e=\pm1$ and $k\equiv-e\pmod{24}$ in every branch. For any row prime $P$ and integer $R$ coprime to $24P$, the two congruences
$$
 PQ\equiv-e\pmod{24},\qquad 8PQ+e\equiv0\pmod R
$$
give one residue for $Q$ modulo $24R$ by the Chinese remainder theorem.

* **Small $S$.** For $S\le102$ take prime $U,V<17S$. We need $HUVZ=8ST+e$ with $T\equiv-eS\pmod{24}$, using $S^2\equiv1\pmod{24}$. This determines $Z$ modulo $192S$, since $HUV$ is a unit there. Since $Z<V<17S$, only the least nonnegative residue can occur. Test $Z$ prime and recover $T$. Retaining composite $T$ in this branch is harmless.
* **Small $U$.** For $U\le102<S$ let $P$ be the row prime whose split has the factor $U$ alone. Let $Q$ be the other row prime. The factors at these projections are $(U,HN)$ and $(HU,N)$ since $H$ is a single unchanged prime. Thus $P<3.3U^2$ and $Q<3.3(HU)^2$ by the single-projection inequality. For each eligible prime $P$ enumerate prime $Q$ in its one residue class with $R=HU$. Recover $N=(8PQ+e)/(HU)$. We need not test whether $N$ actually factors into two eligible primes.
* **Small $V$.** For $V\le102<\min(S,U)$ also $Z<V$, so take both primes and form $N=VZ$. From $U<17S$ and $8ST+e=HUN$ we get $T<(17HN+1)/8$. For each eligible prime $S$ below this cap, use $P=S$, $Q=T$ and $R=HN$. Since the cap is below $24R$, only the least nonnegative residue can occur. Recover $U$ and allow it to be composite.

In the first and last cases either row prime may receive the first split, so both orders are tested. All uses of primality in the replay are within a sieve through $\lfloor3.3\cdot7^2\cdot102^2\rfloor$, which covers every displayed upper bound where a primality test is used.

### Testing the two splits

For a split $(F,G)$ at row prime $P$, the [pure exceptional projection](projection.md#consequences) requires positive integers $x,y$ with
$$
 3G^2 x+3F^2 y=L,\qquad P\mid 3x-F^2.
$$
Thus $x$ lies in a single residue class modulo $F^2$ since $F,G$ are coprime. The checker tries every positive representative with $3G^2x<L$ and tests the divisibility. It first takes $(F,G)=(U,HN)$ and then $(HU,N)$ at the other row prime.

Run from this directory.

```sh
python3 -IB k_three.py
```

| $H$ | Branch | Candidates | Orientations passing first split | Passing both |
|---|---|---:|---:|---:|
| 5 | Small $S$ | 7,923 | 121 | 0 |
| 5 | Small $U$ | 601,872 | 169 | 0 |
| 5 | Small $V$ | 10,669 | 2 | 0 |
| 7 | Small $S$ | 9,306 | 156 | 0 |
| 7 | Small $U$ | 836,802 | 278 | 0 |
| 7 | Small $V$ | 16,333 | 4 | 0 |

The first count is after the size, coprimality and branch tests in the script. The second counts orientations, since the first and third branches can each give two. The code raises on any survivor or coverage mismatch. This excludes the square-free two-by-four distribution only. The corner argument requires $H,Z$ prime, and the reciprocal test involving full powers additionally requires $S,T,U,V$ prime.
