# Two primes in the row factor force repeated prime bases in the four-prime case

<!-- digest -->
Suppose a further [17-column product](seventeen.md) has exactly two distinct primes in $k$ and four in $d$. Then **at least two distinct primes have exponent greater than one** in $p=kd$. Among such repeated primes the smallest is at most 73 and the second is less than 3,000. Both types of return in [the five-prime block](k-three.md) must occur, and the two opposite four-prime assignments agree. This is a necessary condition. The case with repeated primes is still open.
<!-- /digest -->

## Which quantities need checking?

Use the notation of [the three-change argument](k-three.md#notation-and-the-two-missing-transforms). With $S<T$ write
$$
 k=ST>10^8,\qquad d=8k+e=HUVZ,\qquad N=VZ,\qquad V>Z,\qquad e=\pm1.
$$
Here $S,T,U,V,Z$ are full powers of distinct primes and $H=5$ or $7$ is the sole unchanged power. Indeed there are [at least three changes](k-ratio.md#the-ordinary-row-gives-a-stronger-bound) and [at least one unchanged power](k-split.md). Take $U$ opposite $V,Z$ in the assignments. Every changed power is [less than $17S$](k-two.md#the-linear-bound). All six bases are prime to $2\cdot3\cdot17$. The congruence is $k\equiv-e\pmod{24}$.

The finite test below shows
$$
 S>1000,\qquad U>700,\qquad V>650. \tag{1}
$$
The thresholds apply to full powers, allowing their bases to be much smaller. The key consequence is
$$
 B=1/S+1/T+1/U+1/V
 <1/1000+1/10000+1/700+1/650<1/245,
$$
since $T>\sqrt{k}>10^4$. This suffices to force both returns for every $k$ in this distribution.

## A necessary test on both projections

Use $P,Q$ for $S,T$ in the order in which the two unordered exceptional splits are
$$
 (U,HN),\qquad(HU,N).
$$
Such an order exists because $H$ preserves its component assignment and $U,V,Z$ all reverse theirs. For either split $(F,G)$ at a full row power $P$, the [pure projection equations](projection.md#consequences) give
$$
 3G^2 x+3F^2 y=L=34kd+2,\qquad P\mid3x-F^2,\qquad x,y\in\mathbb Z_{>0}.
$$
In particular $P<3.3F^2$, since $-F^2<3x-F^2<(L/d^2-1)F^2<3.3F^2$ and the difference is nonzero modulo 3. Now $4L=17d(d-e)+8$. The test uses
$$
 12 G^2 x\equiv 8-17ed\pmod{F^2}.
$$
The coefficient is a unit. Test every positive representative with $3G^2 x<L$. The corresponding $y$ is integral, which is also checked. The first split is tested before the second. The checker counts a possible orientation if at least one such $x$ satisfies the divisibility.

## Covering every violation of (1)

[The C++ checker](k_powers.cpp) forms the list of prime powers by sieving first for primes and then marking their powers. It uses the bound $\lfloor3.3\cdot49\cdot700^2\rfloor=79{,}233{,}000$. The three branches below are disjoint for genuine solutions. The loops sometimes include extra tuples, so counts are for arithmetic tests and do not count possible word pairs.

1. **Small $S$.** For $S\le1000$, take all eligible $U,V<17S$ coprime to $HS$. Since $S^2\equiv1\pmod{24}$, the congruences determine $HUVZ\equiv e(1-8S^2)\pmod{192S}$. Invert $HUV$ and take the two opposite residues for $Z$. At most one is below $V<17S$. Check it is an eligible power, then recover $T=(HUVZ-e)/(8S)$ and require $T>S$. Retain both orders of the splits. This branch need not factor $T$ or prove that $V,Z$ have different bases.
2. **Small $U$.** Take $U\le700$ and $S>1000$. In split order, $1000<P<3.3U^2$ and $1000<Q<3.3(HU)^2$. For each full power $P$ prime to $HU$ and each sign, use $PQ\equiv-e\pmod{24}$ and $8PQ+e\equiv0\pmod{HU}$ to enumerate $Q$ in one residue class modulo $24HU$. Recover $N=(8PQ+e)/(HU)$. Its factorization is unnecessary. The order of the splits is fixed in this branch.
3. **Small $V$.** With $V\le650$, $Z<V$, $S>1000$ and $U>700$, put $R=HVZ$. Since $U<17S$, we have $S<T<(17R+1)/8$. For each eligible $S$ coprime to $R$ use $ST\equiv-e\pmod{24}$ and $8ST+e\equiv0\pmod R$. There is only one possible residue below the cap for either sign together, since $(17R+1)/8<12R$. The code tabulates the three Chinese remainder contributions modulo $H,V,Z$ for $e=1$, adds the condition modulo 24, then negates for the other sign. Recover $U$ and check $700<U<17S$ without requiring primality. Test both split orders.

All branches impose $k>10^8$, $17\nmid kd$, $\gcd(HU,N)=\gcd(H,U)=1$ and check the defining equations. The first branch has $U<17000$ and $d<7\cdot17000^3$. In the second, $P\le1{,}617{,}000$ and $Q\le79{,}233{,}000$. In the third $T<6{,}300{,}000$ and $U<17T$. Thus $d<1.1\cdot10^{15}$ in all three branches, and $F^2\le(7\cdot17\cdot6{,}300{,}000)^2<2^{60}$. The modular inverse uses signed 64-bit Euclidean coefficients. The computation of $L$, $G^2$, modular products and comparisons with $3G^2 x$ uses signed 128-bit intermediates. Even one step past the last allowed $x$ gives $3G^2x<L+3d^2$ or equality, safely in range.

## Replay

Use a C++17 compiler with signed 128-bit support in this directory.

```sh
c++ -std=c++17 -O3 -Wall -Wextra k_powers.cpp -o /tmp/row-powers
/tmp/row-powers --control
/tmp/row-powers
```

The control uses primes only and all three cutoffs equal to 102. Its six rows reproduce [the smaller Python replay](k-three.md#testing-the-two-splits). The full run counts 1,479,014,368 tuples across the following branches.

| $H$ | Branch | Tuples tested | Orientations passing first split | Passing both |
|---|---|---:|---:|---:|
| 5 | Small $S$ | 6,706,571 | 15,081 | 0 |
| 5 | Small $U$ | 608,410,485 | 9,282 | 0 |
| 5 | Small $V$ | 10,120,281 | 250 | 0 |
| 7 | Small $S$ | 6,792,752 | 15,586 | 0 |
| 7 | Small $U$ | 833,239,695 | 12,611 | 0 |
| 7 | Small $V$ | 13,744,584 | 247 | 0 |

## How two repeated primes are forced

The [return bounds](k-three.md#counting-the-available-characters) give required support fractions $b_A>1/(2.126H)$ and $b_G>1/(35H)$ for the two missing transforms in the fold to $n=STUVZ$. Outside the five-prime block each has support fraction at most $B<1/245$. Therefore **both** must return inside. They cannot both return if the two mixed assignments differ. With equal assignments, the stronger outside bound applies and gives
$$
 B'=1/S+1/T+1/U+1/(VZ)<0.002837,
$$
using $Z\ge5$. Also $b_G>1/239$ directly from $(1-H^2/k^2)/((34+2/p)H)$ for $H\le7$. Thus among all $n$ characters, the ordinary return set has fraction greater than $0.064$ and the exceptional return set has fraction greater than $1/750$.

The positive exponent tuples of any ordinary and exceptional return differ in at least two coordinates by [the neighboring-order rule](k-three.md#notation-and-the-two-missing-transforms). This already requires two repeated bases. For a full power $R=r^a$, the fraction of all characters with a positive but nonmaximal exponent in that coordinate is $1/r-1/R$, zero for $a=1$. Call this a drop. Drops on distinct coordinates are independent under uniform counting.

* If the all-maximal tuple is an ordinary return, every exceptional return needs at least two drops. If the smallest repeated base were at least 79, the union bound over pairs would give a fraction at most $\sum_{i<j}1/(r_i r_j)<0.001259$ for $(r_1,\ldots,r_5)=(79,83,89,97,101)$, smaller than $1/750$.
* Otherwise every ordinary return needs at least one drop. If the smallest repeated base were at least 71, the fraction would be at most $1/71+1/73+1/79+1/83+1/89<0.064$.

Hence the smallest repeated base is at most 73. Fix the other four exponents at their maxima. Among tuples varying only that smallest base, at most one type can return. The other type needs a drop in one of the remaining four coordinates, so the second smallest repeated base $r$ satisfies $1/750<4/r$. This proves $r<3000$. None of these conditions proves that any configuration with repeated primes is attainable.
