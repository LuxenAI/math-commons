# The smaller prime power in a two-prime row factor

<!-- digest -->
In the [17-column model](projection.md), suppose the auxiliary row factor $k$ has exactly two distinct primes. If $k=ST$ is their full prime-power factorization with $S<T$, then **$S\ge37$** for any further solution. The [integer replay](cofactor.py) imposes no upper limit on $T$. More generally, fixing the part of $k$ outside any one full prime power leaves finitely many candidates.
<!-- /digest -->

## Why a fixed cofactor leaves a finite problem

Retain [the projection notation](projection.md). Write $k=ST$ with $T$ a full prime power. For the present paragraph $S$ can have several prime divisors. Let $R$ be any full prime power of $d=8k+e$, with $e=\pm1$. In the split of $k$ at $R$ choose the row whose divisor $U$ contains $T$, and put $V=k/U$. Thus $V\mid S$. Parseval for this divided row gives
$$
 R^2\le4V^2+(R-1)\frac{L}{16U^2}
 < (4+18(R-1))V^2,
$$
so $R<18S^2$. Here $L=2(17kd+1)$. Each base prime occurs just once with its full exponent. There are only finitely many possible $d$ and therefore finitely many $T$ for fixed $S$.

There is also a bound in terms of the number $h$ of distinct prime divisors of $S$. For each possible $V>1$, a product of full prime powers of $S$, fix $c$ from the [projection congruence](projection.md#a-common-variance-bound) with $U=k/V$. All the $R>8000$ assigned to this $V$ divide
$$
 \prod_{m=-1}^5 ((4-3m)V^2-3c)
$$
by the [seven-residue lemma](sparse.md). None of the factors vanish modulo three, and each has absolute value at most $14S^2$. The case $V=1$ requires $R\le17$. Since the remaining full powers at most 8000 have distinct prime bases, we obtain
$$
 d\le\operatorname{lcm}(1,\ldots,8000)\,(14S^2)^{7(2^h-1)}.
$$
The calculation below uses only the projection test, so does not depend on the seven-residue lemma.

## Reducing to an exact product join

Now suppose $S$ is also a full prime power, $S<T$ and $S\le31$. The possible values of $S$ are $5,7,11,13,19,23,25,29,31$. The [finite projection test](projection.md#finite-replay) implies $k>10^8$. We only use the weaker $k>10^7$ in the enumeration.

For $R>17$ the split of $k$ must have $U=T,V=S$. The bound above now gives
$$
 R^2\le 4S^2+(R-1)(17S^2+\delta),\qquad
 \delta=17eS/(8T)+1/(8T^2)<1 .
$$
Thus $R\le17 S^2$. For smaller $R$ we may allow every eligible prime power without checking the split.

Let $w=eT\bmod 24S^2$. Then $S w\equiv-1\pmod{24}$ and $\gcd(w,S)=1$. The residue used at every $R>17$ and the residue of $d$ are
$$
 c\equiv\frac{17Sw+1}{24w^2}\pmod{S^2},\qquad
 d\equiv e(8Sw+1)\pmod{192S^3}.
$$
Indeed $L/48=(136S^2T^2+17eST+1)/24$. The denominators in the first congruence are units. For each $c$ we check [the two moment inequalities](projection.md#a-common-variance-bound) for every $R>17$ up to the bound, widening the interval to width $5667/1000$. With $N=R-1$ and $M$ as there, $-6N<M<N$, so only the seven lifts from $-6$ through zero of the least residue of $M\bmod R$ need testing.

Group allowed powers by base prime, including the option to omit each prime. Separate the groups into two lists. If the two chosen products are $a,b$, the required residue $v$ of $d$ gives $a\equiv v b^{-1}\pmod{192S^3}$. Both products are units since $d$ is coprime to $6S$. The [replay](cofactor.py) retains **all** left products in each residue class, then visits every right product and every required residue. It recovers $T=(ab-e)/(8S)$ exactly. A small trial divisor is used to exclude $T$ only if a different prime factor remains after removing that divisor to full multiplicity. Unclassified integers are retained.

## A discriminant condition independent of the split of $d$

At $T$, name the two factors in the exceptional-column split $F,G$, so $FG=d$. There must be positive integers $x,y$ with $3F^2x+3G^2y=L$ and integers
$$
 z=(3x-G^2)/T,\qquad j=(3y-F^2)/T.
$$
Set $P=zj$. Both numerators are $-1$ modulo three, so $P\equiv1\pmod3$. Moreover
$$
 Q=zF^2+jG^2=(L-2d^2)/T=18Sd-16eS.
$$
Consequently **$Q^2-4Pd^2=(zF^2-jG^2)^2$ must be a square**.

To bound $P$, put $a=zT/G^2$, $b=jT/F^2$. Both exceed $-1$, and $0<a+b=L/d^2-2<2.3$. Thus $|ab|<3.3$, using $(a+b)^2/4$ for a positive product. It follows that $|P|<3.3(8S+1/T)^2<300S^2$.

We test $P=1-300S^2+3i$ for $0\le i\le200S^2$, a range including one harmless extra upper endpoint. For each prime $q$ from 5 through 109 coprime to $d$, the discriminant divided by $d^2$ reduces to $(Q/d)^2-4P$. This is the same square test as for $-4P$ with the index shifted by $Q^2/(12d^2)$ modulo $q$. The code tests each bit pattern against the direct formula before using it, skips primes dividing $d$ and uses an integer square root on every remaining value.

## Replay

Run `python3 -IB cofactor.py` here to check all nine cases, or `python3 -IB cofactor.py 5 7` for a short control. Each line counts joined products after the size and coprimality checks. The second count retains all possibilities that passed trial division.

| $S$ | Products | Retained | Passed the square test |
|---:|---:|---:|---:|
|5|2,616|1,157|0|
|7|5,008|2,136|0|
|11|20,052|8,608|0|
|13|16,903|7,134|0|
|19|46,347|19,462|0|
|23|60,448|25,082|0|
|25|56,065|24,791|0|
|29|87,196|36,317|0|
|31|98,581|40,913|0|

A separate local check ran the unmasked square test for all 3,293 retained cases at $S=5,7$. It agreed on every case. The [linear bound](k-two.md) further restricts each full prime power of $d$ when $k=ST$. The general case remains open.
