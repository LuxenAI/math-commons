# A finite range from one missing transform on a prime axis

<!-- digest -->
For a further 17-column product, fixing the number of distinct prime factors of $p$ and bounding the **second-largest exponent** in its factorization leaves only finitely many possibilities. The largest exponent may be arbitrary. When $k$ and $d$ are each products of three distinct primes and $p$ is square-free, we obtain $10^8<k<10^{14}$. This applies to both nonconstant assignment patterns and the case with one constant column. It does not exclude the interval.
<!-- /digest -->

## A missing transform along an entire axis

Use the [projection notation](projection.md) for a further product. Thus $p=kd$, $d=8k+e$, $e=\pm1$, $k>10^8$, $L=34p+2$. The four transforms are $A_1,G_1,A_2,G_2$, with $A_i$ ordinary and $G_i$ exceptional. At a nonprincipal character at most one of $A_i,G_i$ is active for each index $i$, and
$$
 16(|A_1|^2+|A_2|^2)+|G_1|^2+|G_2|^2=L.
$$
At each order activity is independent of the primitive character chosen, since the order is prime to three.

Let $M$ be a product of full prime powers of $p$, possibly the empty product 1. Write $n=p/M=mQ$ where $Q=q^a$ is one remaining full prime power and $m>1$. Consider all orders
$$
 m, mq,\ldots,mq^a.
$$
Their active sets intersect pairwise. Otherwise reduce the two orders with disjoint sets over $q$, fixing the character of order $m$. Every transform there would vanish modulo a prime above $q$, contradicting $L\equiv2\pmod q$ by the [neighbor argument](composite.md#two-tools-for-neighboring-orders).

**One fixed transform is absent at all these orders.** Indeed each active set contains at most one element of each of the two pairs $\{A_i,G_i\}$. If a singleton occurs, all sets meet it, excluding the other element of its pair. Otherwise, two distinct sets must share one element. A set omitting this element would have to contain both alternatives of the other pair, impossible. If all sets coincide the claim is immediate.

Fold the word for this missing transform to $n$ positions. Each folded entry sums $M$ cube roots of unity, so is nonzero since $3\nmid M$ and has squared norm at least one. Parseval gives total power at least $n^2$. The principal power is either $4k^2$ or $d^2$, both at most $d^2$. At least $Q\varphi(m)$ nonprincipal characters cannot contribute, and the others have power at most $L$. With $\delta(m)=\varphi(m)/m$,
$$
 n^2\le d^2+L(n-1-Q\varphi(m)),\qquad
 1-\delta(m)>\frac{1-M^2/k^2}{(34+2/p)M}. \tag{1}
$$
In particular $k>2M$ gives $1-\delta(m)>1/(46M)$. The denominator improves to $35M$ when $k>10M$. If the missing transform is ordinary, one can instead use $16(1-4M^2/d^2)$ in the numerator of (1).

## A uniform finiteness theorem

Suppose $p$ has $h$ distinct prime divisors and at most one of their exponents exceeds a fixed positive integer $b$. Reserve a full power $Q$ of largest exponent, breaking ties arbitrarily. Begin with $M=1$ and remove the other full powers one at a time, in order of increasing base prime. At step $j$, $M$ contains the first $j$ such powers and $m=p/(MQ)$ has $h-1-j>0$ prime divisors. Either $k\le2M$ already, or (1) bounds the least base $r$ remaining in $m$ by
$$
 \frac1{46 M}<1-\delta(m)\le\sum_{\ell\mid m,\ \ell\ \mathrm{prime}}\frac1\ell
 \le\frac{h-1-j}{r}.
$$
The full power removed is at most $[46 M(h-1-j)]^b$. Consequently the recursion
$$
 B_0=1,\qquad B_{j+1}=B_j[46 B_j(h-1-j)]^b
 \quad(0\le j<h-1)
$$
gives $k\le2B_{h-1}$. Indeed if the procedure never stops early then $p=MQ$ and one of the coprime factors $k,d$ divides $M$, giving $k\le M$ since $d>k$. This proves finiteness with no assumed bound on the exponent of $Q$.

## Six distinct primes with three on each side

Now assume $p$ square-free and write its six primes as $q<r<s<t<u<v$. Each of $k,d$ is a product of three. By [the support bounds](k-many.md#consequences-for-six-distinct-primes),
$$
 q\le59,\quad \delta(p)<16/17,\quad \delta(p/q)<33/34.
$$
Also $r\le97$. Otherwise set aside the largest prime of each of $k,d$. They exceed 464 and 928 respectively by the product lower bounds, and neither is $q$. If any of the three remaining primes other than $q$ exceeds 200, then $\delta(p/q)$ is at least the product of $1-1/x$ for $x=101,103,211,464,928$. Otherwise each set-aside prime exceeds 2500 or 20000 respectively, and use $x=101,103,107,2500,20000$. Both products exceed $33/34$.

Take $M=q,Q=r$ in (1). Then $1/(35q)<4/s$, hence $s<140q$. In particular
$$
 qrs<59\cdot97\cdot8260<5\cdot10^7.
$$
The following sharper calculation works **under the assumption $k\ge10^{14}$**. Then each of $M=q,qr,qrs$ is below $k/10$. With $Q$ always the next prime, (1) yields
$$
 \frac1{35q}<\frac1s+\frac1t+\frac1u+\frac1v,\qquad
 \frac1{35qr}<\frac1t+\frac1u+\frac1v,\qquad
 \frac1{35qrs}<\frac1u+\frac1v.
$$
In particular $u<70qrs=:U$. Use the two density bounds to obtain
$$
 \frac1t+\frac2u >
 B:=\max\left\{
 \frac1{35qr},\frac1{35q}-\frac1s,
 1-\frac{16}{17\delta(qrs)},1-\frac{33}{34\delta(rs)}
 \right\}.
$$
Indeed $1-\delta(tuv)\le 1/t+1/u+1/v$. First $t\le T_0=\lfloor3/B\rfloor$. Since one side of $p=kd$ omits $v$, $k\le stu$. It follows that $2/u\le2sT_0/10^{14}$. Set $T=T_0$ and if $B'=B-2sT_0/10^{14}>0$, sharpen to $T=\min(T_0,\lfloor1/B'\rfloor)$.

### The two largest primes

If $u,v$ lie on the same side, the other side is at most $rst$, so $k\le rsT$. Otherwise write $k=aX$, $d=cY$ with $\{X,Y\}=\{u,v\}$. The factors $a,c$ partition $q,r,s,t$ into two pairs. Use three independent bounds.

* At $X$ the smaller side of the split of $d$ is at most the side omitting $Y$, hence at most $c$. The [single-projection inequality](alternate.md#a-collective-bound-for-each-split) gives $X<3.3c^2$, hence $k<3.3ac^2$.
* By the [ordinary projection bound](cofactor.md#why-a-fixed-cofactor-leaves-a-finite-problem), $Y<18a^2$. Thus $k<(18a^2c+1)/8$.
* Since one of $X,Y$ is $u$, we have $k\le\max(aU,(cU+1)/8)$.

All upper bounds increase with each argument. Thus substituting $T$ for $t$ and using the minimum of the three bounds for each of the six partitions is valid. We can keep even triples with $T<s$, which admit no assignment.

### Exact replay

Run `python3 -IB k_square.py` here. The [integer and rational checker](k_square.py) generates primes excluding $2,3,17$ in the indicated ranges. For fixed $q,r$ it stops as soon as the density lower bounds $\delta(qr)(1-1/s)^4$ or $\delta(r)(1-1/s)^4$ violate the corresponding strict bounds. Both increase with $s$.

| Quantity | Value |
|---|---:|
| Candidate triples $(q,r,s)$ before testing the last primes | 14,896 |
| Maximum $s$ | 4,057 |
| Maximum $T$ under the contrary assumption | 78,073 |
| Maximum $U$ | 255,307,010 |
| Largest resulting integer upper bound for $k$ under that assumption | 93,374,886,281,737 |

The last value contradicts $k\ge10^{14}$. It is a bound **under that assumption**, so the unconditional conclusion here is $k<10^{14}$. This proof does not enumerate all smaller $k$.

## A linear test for either nonconstant matrix

Keep the square-free three-by-three setting. A nonconstant column $V\mid d$ has a unique row $S\mid k$ whose entry differs from the other two rows $T,U$. Let $H_T$ be the product of columns where rows $S,T$ agree and define $H_U$ analogously. If
$$
 ST\ge5.3 H_T^2,\qquad SU\ge5.3 H_U^2,
$$
then **$V<17S$**. Indeed by the [dual test](k-many.md#the-dual-test-for-row-powers) at $STV$ and $SUV$ both exceptional transforms must be active. The neighbors with complementary assignments leave only the purely ordinary and purely exceptional possibilities, and the test excludes the former.

The ordinary transform active at $SV$ therefore has divisor $TU$ by vanishing on these two extensions. It also has this divisor at pure $V$ by the opposite assignments $TV,UV$. It vanishes at pure $S$ and the principal value is $2ek$. Fourier inversion on $C_S\times C_V$ gives a fold divisible by $TU$ entrywise. Divide and apply [the linear Parseval argument](k-two.md#the-linear-bound) with divisor $TU$ in place of the second row power. This yields
$$
 V^2\le4+(V-1)\left(17S+\frac{17e}{8TU}+\frac1{8S(TU)^2}\right),
$$
which excludes $V\ge17S$. The test does not require that all columns qualify simultaneously and was not used to obtain the finite range.
