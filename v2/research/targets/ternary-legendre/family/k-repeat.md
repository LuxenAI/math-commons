# Bounds on the repeated primes in the two-by-four case

<!-- digest -->
Suppose $k$ has two distinct prime factors and $d$ has four in the [17-column model](seventeen.md). Among the primes with exponent at least two in $p=kd$, the smallest is at most **47** and the second is below **1500**. If there are exactly two such primes, the bounds improve to **13 and 293** by a [finite arithmetic check](k_repeat.py). These are bounds on prime bases. The powers can be larger and the remaining configurations are open.
<!-- /digest -->

## The two return densities

Use the hypotheses and [full-power bounds](k-powers.md) for this case:
$$
 k=ST>10^8,\quad S<T,\quad d=8k+e=HUN,\quad N=VZ,\quad
 H\in\{5,7\},\quad V>Z,\quad e=\pm1,\quad k\equiv-e\pmod{24}.
$$
Here $S,T,U,V,Z$ are full powers of distinct primes, coprime to $6\cdot17H$. We have $S>1000$, $U>700$, $V>650$, hence $N>3250$. Also $U,V,Z<17S$. The mixed assignments on $STUV,STUZ$ coincide. Use the [two return sets](k-three.md#counting-the-available-characters) inside $STUVZ$, with sizes measured as fractions of **all** $n=STUVZ$ characters. Write $a$ for the ordinary return fraction and $g$ for the exceptional return fraction. Thus
$$
 a\ge b_A-B',\qquad g\ge b_G-B',\qquad B'=1/S+1/T+1/U+1/N.
$$
The formulas for $b_A,b_G$ give $b_A>1/(2.126H)$ and $b_G>0.0042$, with $b_G>0.0058$ if $H=5$.

If $x,y>c>0$, then $1/x+1/y<1/c+c/(xy)$ by expanding $(x-c)(y-c)$. Apply this with $c=1000$ for $S,T$ and $c=700$ for $U,N$:
$$
 B'<1/1000+1000/10^8+1/700+4900/(8\cdot10^8-1)<0.002445.
$$
In particular
$$
 a>0.064,\qquad g>1/570. \tag{1}
$$
Call a prime **repeated** when its exponent in $p$ is at least two. Say an exponent drops if it is positive and less than its full exponent. For a full power $R=t^i$ this has probability $1/t-1/R$ among all characters of $C_R$. Drops on distinct coordinates are independent. An ordinary and an exceptional return must differ in at least two exponents by [the separation rule](k-three.md#notation-and-the-two-missing-transforms).

## Bounds with any number of repeated primes

Let $h$ be the number of repeated primes, so $2\le h\le5$. Suppose their smallest base is at least 53.

* If some exceptional return has at most one drop, fix an axis containing that drop, choosing any repeated axis if there is none. Every ordinary return must drop in at least one other axis. When $h\le4$ the fraction is at most $1/53+1/59+1/61<0.053$. When $h=5$, all five full powers are at least $53^2$, so $B'<3/53^2+1/53^4$ and $a>0.06612$. Yet the chance of at least one drop among the four other axes is at most $1-\prod_{t\in\{53,59,61,67\}}(1-1/t)<0.06547$.
* Otherwise every exceptional return has at least two drops. The union bound over pairs is $\sum_{i<j}1/(t_it_j)$ for the repeated bases $t_i$. For $h\le4$ this is at most the sum for $53,59,61,67$, below $0.0017<1/570$. For $h=5$ adding 71 gives less than $0.0027$, while $g>0.0042-3/53^2-1/53^4>0.0031$.

Both alternatives fail. The smallest repeated prime is at most 47.

Let $q$ be the second smallest repeated prime. If $h=2$, varying just the smallest axis with all others maximal can account for at most one type of return. The other type needs a drop on the $q$ axis, giving $q<570$ by (1). If $h\ge3$ and $q\ge1500$, at least two powers are at least $q^2$. Either both $S,T$ are that large or one of $U,V,Z$ is, so $S,T>q^2/17$ in either case. Then
$$
 B'<34/q^2+1/700+4900/(8\cdot10^8-1)<0.00145.
$$
Both return fractions exceed $0.00275$. At least one type requires a drop outside the smallest axis, whose probability is at most $4/1500<0.00275$. Consequently $q<1500$.

## Exactly two repeated primes

Now let $r<q$ be the only repeated primes. Any ordinary and exceptional tuple must differ on **both** repeated axes. If some ordinary return attains the maximum exponent of $r$ and some ordinary return attains that of $q$, every exceptional return must drop on both axes. Thus $rq<570$ by (1). Otherwise the ordinary returns always drop on one axis, whose prime is at most 13 by $a>0.064$ and $17\nmid p$. These alternatives imply $r\le19$ since $23\cdot29>570$.

### Removing 19

Suppose $r=19$. Then $q\in\{23,29\}$ and $g<1/(19q)$. Since $B'<0.002445$, this is incompatible with $b_G>0.0058$ for $H=5$. Hence $H=7$. We need
$$
 B'>0.0042-1/(19q)>0.00191.
$$
This forces $S<2300$ and $U<1200$. Indeed otherwise use the reciprocal-product bound in the first section, replacing 1000 by 2300 or 700 by 1200 respectively. If $q=29$, the lower bound exceeds $0.00238$, so the same test with 800 instead of 700 gives $U<800$. In these ranges neither $S$ nor $U$ can be a repeated power of 19 or $q$. The only square near the $U$ interval is $29^2=841$, excluded by the latter test. Thus the two repeated powers occur among $T,V,Z$.

The following checks are in `first_bound()` in [the replay](k_repeat.py).

1. If $T=t^i$ is repeated, let $l$ be the other repeated prime. The [projection bound](k-powers.md#a-necessary-test-on-both-projections) gives $T<3.3\cdot49\cdot1200^2$. Since $7l^2\mid8ST+e$, we have $S\equiv-e/(8T)\pmod{7l^2}$, unique in the range because $7l^2>2300$. Requiring $1000<S<2300$, $ST>10^8$ and $ST\equiv-e\pmod{24}$ leaves just $(S,T,e)=(47^2,19^4,-1)$. The extra repeated prime 47 is impossible.
2. Otherwise $N=19^i q^j$ with $i,j\in\{2,3\}$ since $V,Z<17\cdot2300<19^4$. From $7NU=8k+e\equiv-7e\pmod{192}$ we get $U\equiv-e/N\pmod{192}$. Enumerate these $U$ in the indicated intervals, recover $k=(7NU-e)/8$, and try every integer divisor $1000<S<2300$. None with $k>10^8$ satisfies $B'+1/(19q)>0.0042$.

Therefore **$r\le13$**.

### Removing every second repeated prime from 300 upwards

Suppose $300\le q<570$. An ordinary return must attain the maximum $q$ exponent since $a>1/q$. Every exceptional return must then drop on that axis. Thus
$$
 B'+1/q> b_G>0.0042. \tag{2}
$$
Again $H=5$ would require more than $0.0058$, whereas $0.002445+1/300<0.0058$. Hence $H=7$ and $r\in\{5,11,13\}$. Use $Q=q^b$, $D=r^j$ for the two full repeated powers, $b,j\ge2$. Besides the repeated powers, every full power is prime.

The two exceptional splits are $(U,7N)$ and $(7U,N)$. The projection bounds imply
$$
 \min(S,T)<3.3 U^2,\qquad \max(S,T)<3.3\cdot49 U^2.
$$
Write $C=\lfloor3.3\cdot49\cdot2200^2\rfloor$. Whenever one row power $P$ is known and a factor $R$ must divide $d$, the other row power $B$ satisfies
$$
 PB\equiv-e\pmod{24},\qquad 8PB\equiv-e\pmod R.
$$
These determine one class modulo $24R$, as $P$ is a unit modulo $24R$ and $R$ is coprime to 24. The function `residue` computes its least nonnegative representative. Both signs $e$ are tested throughout.

**Case I.** If $Q\mid d$ then $S>Q/17\ge90000/17$. We must have $U<2200$, since otherwise
$$
 B'<34/90000+1/2200+15400/(8\cdot10^8-1)<0.0042-1/300.
$$
Thus $Q\mid N$, the row powers are at most $C$, and all changed powers are below $17C$. There are three placements of $D$.

1. $D=U$ allows just $1331,2197$. Now $N\ge5Q$, so (2) forces $S<22000$: otherwise $B'+1/q\le2/22000+1/1331+1/(5\cdot90000)+1/300<0.0042$. Enumerate $S$ and recover $T$ using $R=7UQ$. Since $24R>C$ there is just one possible representative.
2. If $D\mid k$, enumerate $D\le C$ and prime $700<U<2200$. Recover the other row power with the same modulus.
3. Otherwise $N=QD$. Enumerate $D\le17C$ and the same prime $U$, then recover $k=(7UN-e)/8$ directly.

**Case II.** If $Q\mid k$ write $k=PQ$. For $P\le4000$ the bound $U,V,Z<17P$ gives $Q<7\cdot17^3\cdot4000^2/8+1$. Enumerate these $Q$ and every $1000<P\le4000$ in the residue class for $R=7$. Try each $700<U<17P$ that is prime or a power of $5,11,13$. This handles all placements of $D$ for this range.

If $P>4000$, we must have $U<2000$. Otherwise
$$
 B'<1/4000+1/90000+1/2000+14000/(8\cdot10^8-1)<0.0042-1/300.
$$
Again both row powers are at most $C$, all changed powers below $17C$. The function `other_cap` enforces the projection bounds for the particular $U$, also using $P<3.3U^2$ if $Q>3.3U^2$. To shorten the loop further, $1/N=7U/(8PQ+e)<U/(PQ)$, so (2) implies
$$
 \frac{Q+U}{PQ}>\frac{21}{5000}-\frac1q-\frac1Q-\frac1U.
$$
When positive, the right side gives an upper bound on $P$ by integer cross multiplication. There are three placements.

1. If $D=U$ only 1331 fits. Enumerate $P$ in the residue class for $R=7U$.
2. If $D=P$, enumerate the eligible powers of $5,11,13$ for $P$ and primes $700<U<2000$.
3. Otherwise $D\mid N$. Enumerate the same primes $U$, each $D\le17C$ and the possible $P$ using $R=7UD$. Here $P$ must be prime and greater than 4000, so discarding multiples of primes through 47 is safe. The code tests a subset of these trial divisors.

### The arithmetic test and coverage

In each branch above, the [two-split check](k-ratio.md#a-necessary-pair-of-congruences) applies without factoring $k$. At split $(F,G)$, enumerate every positive $x$ with
$$
 3G^2x\equiv L\pmod{3F^2},\qquad 3G^2x<L.
$$
The code divides the congruence by three and uses the inverse of $G^2$ modulo $F^2$. Record $\gcd(k,3x-F^2)$ if greater than one. One record from each list must have product divisible by $k$, as the two full row powers are coprime. This test is necessary. The loops deliberately allow extra candidates, including some composite factors.

Run `python3 -IB k_repeat.py` from this directory. The script checks the intermediate counts and raises on a survivor.

| Location of $Q$ | Remaining branch | Tuples tested | Nonempty first list | Passing both |
|---|---|---:|---:|---:|
| $d$ | $D=U$ | 10,033 | 1,520 | 0 |
| $d$ | $D\mid k$ | 5,216 | 1,261 | 0 |
| $d$ | $D\mid N$ | 15,260 | 1,099 | 0 |
| $k$ | $P\le4000$ | 1,543 | 135 | 0 |
| $k$ | $P>4000$, $D=U$ | 0 | 0 | 0 |
| $k$ | $P>4000$, $D=P$ | 2 | 0 | 0 |
| $k$ | $P>4000$, $D\mid N$ | 12,331 | 105 | 0 |

Thus **$q\le293$**. If $q>13$ and $rq\ge570$, the earlier separation argument forces every ordinary return to drop on $r$ and every exceptional return to drop on $q$. The exponents themselves remain unbounded by these arguments.
