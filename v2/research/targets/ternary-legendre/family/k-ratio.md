# A missing ordinary transform rules out two changed prime powers

<!-- digest -->
In the [two-prime setting](k-tail.md), at least **three** full prime powers in $d$ must change assignments. In particular $d$ needs at least four distinct primes, and at least five when both 5 and 7 are unchanged. A bound on one ordinary row rules out two changes for every allowed $H$. Two integer programs give an additional check when $H=35$. The fold bounds apply to any opposite pair. Three or more changes remain open.
<!-- /digest -->

## Setup

Suppose a further [17-column product](seventeen.md) has $k=ST$ with $S<T$ the full powers of two different primes. Write $d=8k+e$ with $e=\pm1$, $p=kd$, $L=2(17p+1)$ and $W=L/48$. We have $k>10^8$, $k\equiv-e\pmod{24}$, and $p$ coprime to 6 and 17. A block names the prime bases present at a character order, with all positive exponents up to their maximum allowed. At every nonprincipal character the ordinary and exceptional transforms $A_i,G_i$ have
$$
 A_iG_i=0,\qquad 16(|A_1|^2+|A_2|^2)+|G_1|^2+|G_2|^2=L.
$$

Use [the assignment rules](k-split.md) and [the two-prime consequences](k-tail.md). The product $H$ of the unchanged full prime powers in $d$ belongs to $\{5,7,35\}$. The remaining full powers change assignments between the two row primes, and both orientations occur. Each full power of $d$ is [less than $17S$](k-two.md#the-linear-bound).

## A deterministic fold at each unchanged prime

This step holds for **any number of changed powers**. Let $R$ be unchanged and choose labels so that $A_2,G_1$ are active at $SR,TR$. At every order in $STR$ there must be an exceptional transform by the neighbor $ST$, since both ordinary transforms vanish there. If $G_1$ were absent at $STR$, then $G_2$ would be active and $A_2$ absent, leaving no active transform in common with $SR$. This contradicts [the neighboring-order rule](composite.md#two-tools-for-neighboring-orders). Thus $G_1$ is active and $A_1$ vanishes throughout $STR$.

Fold $\alpha_1$ to $C_k\times C_R$ by summing over the other coordinates. The only possibly nonzero Fourier coefficients have trivial $C_k$ character. Indeed the other orders lie in $S,T,ST,SR,TR,STR$. Fourier inversion makes the fold independent of its $C_k$ coordinate. For every $x\in C_k$ and $r\in C_R$ the folded entry is exactly
$$
 \frac1k\sum_{j\equiv r\pmod R}\alpha_1(j)=e v(r),
$$
where $v$ is the small integral word of [the unchanged projection](k-split.md#the-two-larger-unchanged-powers-fail-a-moment-test), with sum 2. This determines the sums over the omitted coordinates, without asserting that the individual symbols there are constant.

## The mixed four-prime block

Let $U,V$ be two changed full powers of opposite orientations. At $STU$ both exceptional transforms are active by [the three-prime rule](k-two.md#an-ordinary-three-prime-block-is-impossible-when-the-assignments-change). At $SUV$ both ordinary transforms are active by [the opposite-pair rule](k-split.md#a-pair-including-an-unchanged-power-is-ordinary). Consequently at $STUV$ we need one exceptional and one ordinary transform of opposite indices. The choice is uniform. Two different choices with just one exponent varied would be disjoint, which is impossible by reduction over that prime at the common remaining order. Varying one exponent at a time connects the whole block. In particular **one fixed exceptional transform vanishes throughout $STUV$**.

Write $M=d/(UV)$ and $n=p/M=STUV$. Fold this exceptional word to $n$ positions. Every entry is a sum of $M$ cube roots of unity. Since $3\nmid M$, each entry is nonzero and has squared norm at least one. Each nonprincipal Fourier power of the folded word is at most $L$, and the principal power is $d^2$ by [the row sums](saturation.md#row-sums-and-spectrum). Among all $n$ characters only those trivial on at least one of $C_S,C_T,C_U,C_V$ can contribute. There are at most $n(1/S+1/T+1/U+1/V)$ such characters. Parseval therefore gives
$$
 1\le \frac{M^2}{k^2}
   +\left(34+\frac2p\right)M
   \left(\frac1S+\frac1T+\frac1U+\frac1V\right). \tag{1}
$$
This inequality applies separately to **every** opposite pair, even when more changed powers are present.

## The ordinary row gives a stronger bound

A mixed block also omits **one fixed ordinary transform**. Fold the corresponding ordinary row to the same $n$ positions. The lower bound of one on the squared norm of each entry still applies. Its principal power is now $4k^2$, and every nonprincipal power is at most $L/16$. The same count of characters and Parseval give
$$
 1\le \frac{4M^2}{d^2}
   +\frac{34+2/p}{16}M
      \left(\frac1S+\frac1T+\frac1U+\frac1V\right). \tag{2}
$$
In detail the sum of the powers is at least $n^2$. The principal contribution after division by $n^2$ is $4k^2/n^2=4M^2/d^2$. Counting the principal character again in the upper bound for the other terms only increases the right side.

Suppose there are just two changed powers. Then $M=H\le35$ and $HUV=8ST+e$. Put $x=\sqrt{T/S}$. Since $U,V<17S$, we have $8ST<289HS^2+1$, so $1<x<36$. The strict inequality $(17S-U)(17S-V)>0$ gives
$$
 \frac1U+\frac1V<\frac{17S}{UV}+\frac1{17S}
 \le\frac{17SH}{8ST-1}+\frac1{17S}
 <\frac{2.126H}{T}+\frac1{17S}
$$
using $ST>10^8$. Thus $\sqrt{k}$ times the reciprocal sum in (2) is less than
$$
 \frac{18}{17}x+\frac{1+2.126H}{x}<78.
$$
The last expression is convex in $x$ and its endpoint values at 1 and 36 are both less than 78 even for $H=35$. Since $d\ge8k-1$, the right side of (2) is below
$$
 10^{-12}+\frac{2.126\cdot35\cdot78}{10^4}<0.581.
$$
This contradiction eliminates two changes for all three choices of $H$. Together with [both orientations being necessary](k-tail.md#both-orientations-occur), it gives at least three changes, hence at least four distinct prime factors in $d$. No further enumeration is needed beyond the earlier lower bound on $k$.

## A second derivation using the exceptional column

The rest of this note checks the same exclusion starting from (1) alone, first for $H=5,7$ and then for $H=35$.

If $d$ has three distinct prime divisors, then exactly two are changed, and $M=H\in\{5,7\}$. More generally suppose there are just two changed powers, so $M=H\le35$ and $HUV=8ST+e$. Put $x=\sqrt{T/S}$. The linear bounds $U,V<17S$ give
$$
 1<x,\qquad x^2<\frac{289H+1}{8},\qquad
 \frac1U+\frac1V<\frac{34SH}{8ST-1}<\frac{4.251H}{T}.
$$
In the first upper bound use $8ST<289HS^2+1$. The last uses $k=ST>10^8$. Consequently the reciprocal sum in (1) is strictly below
$$
 \frac1{\sqrt{k}}\left(x+\frac{1+4.251H}{x}\right).
$$
For $H\le7$ we have $1<x<16$, and $x+31/x\le32$ because $(x-1)(x-31)\le0$. Thus (1) would imply
$$
 1< \frac{49}{10^{16}}+\frac{35\cdot7\cdot32}{10^4}<0.785.
$$
This excludes **exactly three distinct prime divisors of $d$**, with no upper bound on the primes or their exponents.

## A sharper ratio under the two-change assumption

Here is a separate arithmetic constraint, independent of the use of (1). Suppose $M=H$ and $UV\ge26S^2$. Then $U,V<17S$ implies $U,V>(26/17)S$. On $SU$ the active ordinary transform is divisible by $T$ since it vanishes throughout $STU$. The active exceptional transform is divisible by $V$ since it vanishes throughout $SUV$. At $SV$ exchange $U,V$. With these divisors the widths are bounded by
$$
 \max\left\{\frac{W}{T^2V^2},\frac{W}{T^2U^2}\right\}
 <5.667(17/26)^2<2.7.
$$
Apply [the constant-power argument](k-split.md#constant-powers-even-for-small-constituents) to each block separately. It uses only the two indicated divisors, their coprimality to the grid sizes, the ordinary zero at pure $S$, the exceptional zero at pure $U$ or $V$, and the width bound. There is no need to include $H$ in a divisor. Thus for positive integers $a,b,c,f$,
$$
 W=T^2Ua+V^2Sb=T^2Vc+U^2Sf.
$$
Modulo $V$, $24W\equiv1\equiv64S^2T^2$ since $V\mid8ST+e$. The first equation gives $3Ua\equiv8S^2\pmod V$. The second gives $3Vc\equiv8S^2\pmod U$. Hence
$$
 UV\mid N=3(Ua+Vc)-8S^2,\qquad N\ne0
$$
by reduction modulo three. Yet $-8S^2<N$ and
$$
 N\le 26S^2+\frac{17eST+1-12S(U^2+V^2)}{4T^2}<26S^2.
$$
Indeed $U^2+V^2\ge2UV\ge2(8ST-1)/H$ and $24S(8ST-1)>H(17ST+1)$ since $S\ge5$ and $H\le35$. This contradicts $UV\ge26S^2$. Since $UV$ is an integer, $8ST=HUV-e\le H(26S^2-1)+1<26HS^2$. We have proved
$$
 UV<26S^2,\qquad T/S<13H/4.
$$

## Excluding two changes when both 5 and 7 are unchanged

Here $H=M=35$ and $d=35UV$. The earlier inequality $x^2<(289H+1)/8$ implies $1<x<36$. Hence $x+150/x\le151$ and the reciprocal sum in (1) is less than $151/\sqrt{k}$. In particular
$$
 10^8<k<35\,000\,000\,000.
$$
Indeed if $k$ reached the upper endpoint then $\sqrt{k}>187000$ and the right side of (1) would be below $1225/10^{16}+35^2\cdot151/187000<1$.

### A necessary pair of congruences

Take $U<V$ in this section. At each pure row projection the assignments split $d$ into two factors. Choose the side containing $U$. It excludes $V$ since the orientations are opposite. The unchanged powers 5 and 7 retain their component labels across projections, whereas $U$ changes component. Thus the two splits, as an unordered pair, have the form
$$
 (AU,BV),\qquad (BU,AV),\qquad
 (A,B)\in\{(1,35),(5,7)\}.
$$
This includes both ways to put 5 and 7 together and both ways to separate them, since either projection can come first.

For a split $(F,G)$ at a full row power $P\in\{S,T\}$, the [pure exceptional projection](projection.md#consequences) gives positive integers $a,b$ with
$$
 3F^2 a+3G^2 b=L,\qquad P\mid 3a-G^2.
$$
Since $F,G$ are coprime, all possible positive $a$ are in one residue class modulo $G^2$ and satisfy $3F^2 a<L$. For each such $a$ record $\gcd(k,3a-G^2)$ if greater than one. Some record in the first list must be divisible by one full row power and some record in the second by the other. Hence their product must be divisible by $k$. There is no need to factor $k$ or assume that passing this test is sufficient.

### Coverage and replay

[The checker](k_ratio.py) generates all prime powers coprime to $2\cdot3\cdot5\cdot7\cdot17$ up to $17\lfloor\sqrt{35\,000\,000\,000}\rfloor$. This suffices by $V<17S$ and $S<\sqrt{k}$. It takes coprime $U<V$ with $UV\le\lfloor(8\cdot35\,000\,000\,000+1)/35\rfloor$, using sorted lists modulo 192 to enforce
$$
 35UV=8k+e\equiv-7e\pmod{192}.
$$
That congruence follows from $k\equiv-e\pmod{24}$ and tests just one list per $U,e$. The checker recovers $k=(35UV-e)/8$ and omits $k\le10^8$ or $17\mid k$.

For the shorter run there are two extra size tests.

* $V^2<289k\le289(35UV+1)/8<1265UV$ since $UV>10^7$. Thus $V<1265U$.
* Since $T>S>V/17$, the reciprocal sum in (1) is below $1/U+35/V$. Thus $UV\le1226(V+35U)$. Otherwise the right side of (1) would be less than $1225/10^{16}+1225/1226<1$.

Run from this directory.

```sh
python3 -IB k_ratio.py
python3 -IB k_ratio.py --unpruned
c++ -std=c++17 -O3 k_ratio_check.cpp -o /tmp/k-ratio-check
/tmp/k-ratio-check
```

| Size tests | Triples $(U,V,e)$ | Split pairs reaching second projection | Surviving split pairs |
|---|---:|---:|---:|
| Both extra tests | 706,138 | 56,718 | 0 |
| Neither extra test | 8,658,820 | 699,059 | 0 |

The two Python runs share the projection code. A [second implementation](k_ratio_check.cpp) enumerates $V$ first, recognizes powers by dividing out the largest prime divisor and solves for $b$ in place of $a$. It uses $4L=17(FG-e)FG+8$ to solve $12G^2 b\equiv 8-17eFG\pmod{F^2}$, then tests $\gcd(k,3b-F^2)$. The two gcd tests agree because $F,G$ are units modulo $k$ and $L\equiv2F^2G^2\pmod{k}$, so $F^2(3a-G^2)+G^2(3b-F^2)\equiv0\pmod{k}$. The C++ replay uses signed 128-bit intermediates and checks both rows of the table. These checks share a research team and do not substitute for external review.
