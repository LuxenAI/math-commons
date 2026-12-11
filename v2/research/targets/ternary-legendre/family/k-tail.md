# Additional restrictions on the remaining two-prime row factors

<!-- digest -->
In the [two-prime setting](k-split.md) both orientations of the changed factors of $d$ must occur. Both exceptional transforms are active throughout $ST$ for every $H$. At any order involving exactly two primes of $d$, both ordinary transforms must be active, with possible exceptions only for same-orientation changed prime pairs $\{5,13\}$ and $\{11,19\}$. This does not assert that either exception occurs.
<!-- /digest -->

Keep $k=ST$ with $S<T$ the two full powers of distinct primes, $d=8k+e$, $p=kd$, $L=2(17p+1)$, $W=L/48$, $k>10^8$. The product of unchanged powers of $d$ is $H\in\{5,7,35\}$, and $D=d/H$. A changed power $R$ has opposite mixed assignments at $SR$ and $TR$. Its orientation is the choice of active ordinary row at $SR$. Write $X_i$ for the ordinary powers.

## Both orientations occur

If all changed powers have the same orientation, at $T$ the split of $d$ by its two assignments has a side dividing $H$. Both sides are nonempty by [the projection theorem](projection.md#infinite-exclusions). The smaller side $V$ therefore satisfies $V\le H$. The [single-projection inequality](alternate.md#a-collective-bound-for-each-split) gives $T\le |3x-V^2|<3.3V^2$ for a positive integer $x$ with $3x-V^2\equiv-1\pmod3$. This contradicts $T>10^4$ since $3.3\cdot 35^2<10^4$. In particular $d$ needs at least two changed prime divisors in addition to every prime of $H$.

## Both exceptional transforms are active at every order in $ST$

Write $S=s^a$, $T=t^b$. Suppose the first exceptional transform vanishes at a single order $s^i t^j$ with $i,j>0$. At any character of order $s^i$ its value is divisible by $t$, by monic division by $\Phi_{t^j}$ and evaluation of the new variable at 1. The same argument applies at $t^j$ with $s$ in place of $t$. The pure exceptional powers are rational integers constant across all positive levels by [the projection theorem](projection.md#consequences). Thus
$$
 t^2\mid Y_1(S),\qquad s^2\mid Y_1(T).
$$
The squares are important. The transform and its conjugate are both divisible by the rational prime in the ring of algebraic integers, even though absence was assumed at just one mixed order.

Use [the difference identity](k-two.md#unchanged-assignments-and-a-common-divisor)
$$
 3nD^2=Y_1(S)+Y_1(T)-L,\qquad
 -3.3 H^2<H^2+3n<5.3 H^2.
$$
Reduce it modulo $s^{\min(a,2)}$. The first term on the right is congruent to $d^2\equiv1$ by the pure projection congruence, the second vanishes, and $L\equiv2$. Multiplying by $H^2$ and using $H^2 D^2=d^2$ gives the first factor of
$$
 s^{\min(a,2)} t^{\min(b,2)}\mid H^2+3n.
$$
The second follows by exchange. The right side is nonzero modulo 3.

Since $T>10^4$, $b=1$ is impossible. For $H=5$ or 7, the product on the left is at least $11\cdot 5^2=275$, as one of 5 and 7 is excluded and the bases are distinct. This exceeds $5.3\cdot7^2$. For $H=35$ both bases are at least 11, so $a=1$ since $(11\cdot13)^2>5.3\cdot35^2$. Thus
$$
 S=s,\qquad st^2\le6492.
$$

For a quick conclusion use [the independent smaller-factor bound](cofactor.md), which gives $s\ge37$. Then $4477\le st^2\le6492$, so $H^2+3n=st^2$ and $s\equiv1\pmod3$. This leaves $(s,t)=(37,11),(43,11),(37,13)$. Since $t^2\equiv1\pmod{24}$, the congruence $st^b\equiv-e\pmod{24}$ requires odd $b$ and either $(37,11,1)$ or $(37,13,-1)$ for $(s,t,e)$. In the first case $8st^b+e\equiv2\pmod5$. In the second it is $3^b-1$ modulo 5, again nonzero. Both contradict $5\mid d$.

### Short replay avoiding the smaller-factor bound

One can also finish using only the linear bound in [the two-prime argument](k-two.md#the-linear-bound). From $st^2\le6492$ we have $s\le53$ and $t\le23$. Both are coprime to $2\cdot3\cdot5\cdot7\cdot17$. Testing $b$ modulo 12 suffices for $t^b$ modulo 24 and 35, since the multiplicative orders divide 2 and $\operatorname{lcm}(4,6)$ respectively.

```python
from math import factorial

possible = []
for t in (11, 13, 19, 23):
    for s in (11, 13, 19, 23, 29, 31, 37, 41, 43, 47, 53):
        if s == t or s*t*t > 6492:
            continue
        for b in range(1, 13):
            for e in (1, -1):
                k = s*t**b
                if (k+e) % 24 == 0 and (8*k+e) % 35 == 0:
                    possible.append((s, t, b, e))
assert possible == [(13, 11, 3, 1), (13, 11, 9, 1)]
cap = factorial(220)
assert not any(cap % (104*11**b+1) == 0 for b in range(9, 660, 6))
```

Indeed the only remaining family has $d=104\cdot11^b+1$ with $b\equiv3\pmod6$, and $b\ge9$ since $k>10^8$. Each full prime power of $d$ is less than $17S=221$, so their pairwise coprime product divides $220!<11^{660}$. This gives the claimed finite interval.

The same reasoning applies after exchanging the components. Thus both exceptional transforms are active at all orders involving both row primes, and the two ordinary words folded onto $C_k$ are identically $2e$ since their nonprincipal transforms all vanish.

## A single missing row at any two positive exponent levels

Take full powers $R=r^a,Z=z^b$ of two distinct primes dividing $d$, with $1\le i\le a$ and $1\le j\le b$. If either power is unchanged, both ordinary transforms are active at order $r^i z^j$ by [the unchanged-pair result](k-split.md#a-pair-including-an-unchanged-power-is-ordinary). Suppose both are changed and the first ordinary transform vanishes at that one order. At each character of order $r^i$ the first ordinary transform is divisible by $z$, by monic division using $\Phi_{z^j}(1)=z$. Likewise at order $z^j$ it is divisible by $r$.

Let $P_R$ be the member of $\{S,T\}$ for which the first ordinary transform is absent at $P_R R$, and $Q_R=k/P_R$. Define $P_Z,Q_Z$ in the same way. At order $r^i$ we have
$$
 X_1=3P_R^2 z^2 x,\qquad X_2=3Q_R^2 y,\qquad P_R^2 z^2 x+Q_R^2 y=W
$$
for algebraic integers $x,y$, using all positive levels of the row primes and only the one indicated level of $z$. As in [the opposite-pair calculation](k-split.md#opposite-changed-powers-cannot-have-this-interaction), differences of conjugate $x$ values divided by $Q_R^2$ are algebraic integers of absolute value at most $W/(k^2z^2)<1$ in every embedding. Thus both powers at order $r^i$ are rational integers. Call them $A_1,A_2$. Call the corresponding integers at order $z^j$ $B_1,B_2$. Then
$$
 A_1+A_2=B_1+B_2=3W,\qquad
 A_1\equiv A_2\equiv4k^2\pmod r,\qquad
 B_1\equiv B_2\equiv4k^2\pmod z.
$$
The congruences follow by reducing the powers at a prime ideal above the base prime, where the character becomes trivial. We claim no congruence modulo the full powers $R,Z$ here. Also $z^2\mid A_1$ and $r^2\mid B_1$.

If the orientations are opposite, $A_1-B_2=B_1-A_2=3nk^2$ for an integer $n$, since the two expressions give divisibility by $3P_R^2$ and $3Q_R^2$. Both are congruent to $-4k^2$ at the respective base primes $z,r$. Thus $rz\mid3n+4$, impossible since $|n|<W/k^2<5.667$ and $rz\ge35$.

For equal orientations, $A_1-B_1=B_2-A_2=3nk^2$ by the same two divisibilities. Now
$$
 r\mid3n-4,\qquad z\mid3n+4.
$$
Exchange the two primes if needed to make $n\ge0$. The complete list is

| $n$ | $3n-4$ | $3n+4$ | Possible $(r,z)$ |
|---:|---:|---:|---|
| 0 | $-4$ | 4 | none |
| 1 | $-1$ | 7 | none |
| 2 | 2 | 10 | none |
| 3 | 5 | 13 | $(5,13)$ |
| 4 | 8 | 16 | none |
| 5 | 11 | 19 | $(11,19)$ |

The first pair requires $H=7$ since the prime 5 must be changed. In either surviving pair another changed prime of the opposite orientation is necessary by the first section. These are necessary restrictions at the indicated order only.
