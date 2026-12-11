# Seven primes for another square-free row count

<!-- digest -->
For the [17-column construction](seventeen.md), a square-free number of rows other than seven must have **at least seven distinct prime factors**. The new step here excludes the last three-by-three distribution. Only three arithmetic records pass the first two row projections, and each fails the third. This does not settle the general 17-column question.
<!-- /digest -->

## Why this is the last square-free case with six primes

Let $p=kd$ count rows, $d=8k+e$, $e=\pm1$, $k\equiv-e\pmod{24}$. Assume $p\ne7$. The [lower bounds](seventeen.md) require at least two primes in $k$ and three in $d$. With two in $k$, at least four divide $d$ and [two must repeat](k-powers.md) at equality. So if $p$ is square-free and has at most six primes, each factor must have three. The [same-side exclusion](k-same.md) puts the two largest on opposite sides. Write
$$
 q<r<s<t<u<v,\qquad \{X,Y\}=\{u,v\},\qquad
 k=aX,\quad d=cY,\quad a=a_1a_2,\quad c=c_1c_2.
$$
The ordered pairs $a_1<a_2$ and $c_1<c_2$ partition the first four primes. We test all six choices. None of the six primes can divide $6\cdot17$.

## Finite coverage

The [axis argument and integer bounds](k-square.md) give $10^8<k<10^{14}$, $q\le59$, $r\le97$, $s<140q$. Write $\delta(n)=\varphi(n)/n$ and $m=qrs$. Stop increasing $s$ once $\delta(qr)(1-1/s)^4\ge16/17$ or $\delta(r)(1-1/s)^4\ge33/34$. These are increasing lower bounds for the two [strict density tests](k-many.md#consequences-for-six-distinct-primes). They leave 14,896 triples, with $s\le4057$.

Use the missing-transform inequality [(1)](k-square.md#a-missing-transform-along-an-entire-axis) with the omitted product equal to $q$ and $qr$ respectively and the next prime as the free axis. Both products are below $k/10$. Together with the density tests this gives
$$
 \frac1t+\frac1X+\frac1Y>B=\max\left\{
 \frac1{35qr},\ \frac1{35q}-\frac1s,\
 1-\frac{16}{17\delta(m)},\ 1-\frac{33}{34\delta(rs)}
 \right\}.
$$
In particular $t<3/B\le600915$. Also $u<70m$. For $k>10m$ this follows from the same inequality omitting $m$ and taking $t$ as the axis. For $k\le10m$ use $u\le X=k/a\le10m/35$. Thus these cuts apply inside the search interval without assuming $k\ge10^{14}$. The stronger [directional inequalities](k-opposite.md) are optional and unused.

Since each factor has three primes, $X>464$ and $Y>928$. For each choice of $a,c$ impose $X>t$ and $8aX>ct+1$ because $Y>t$ and $c>2$. Use the following upper bounds, rounding outwards at strict endpoints.

* [The exceptional projection](alternate.md#a-collective-bound-for-each-split) at $X$ gives $X<3.3c^2$, since one side of the split omits $Y$.
* [The ordinary projection](cofactor.md#why-a-fixed-cofactor-leaves-a-finite-problem) at $Y$ gives $Y<18a^2$, hence $8aX\le18a^2c+1$.
* From $\min(X,Y)<70m$ we have $X\le\max(70m,(70mc+1)/(8a))$.
* When $B>1/t$, use $1/Y<c/(7aX)$ to get $X<(7a+c)/(7a(B-1/t))$.

The integer progressions come from
$$
 X\equiv-ea\pmod{24},\qquad 8aX\equiv-e\pmod c,
$$
since $a^2\equiv1\pmod{24}$. For $e=1$ start with $v_0=24-(a\bmod 24)$ and solve $X=v_0+24j$ using the inverse of $192a$ modulo $c$. Negating this residue gives $e=-1$. In either progression $X$ advances by $24c$ and $Y$ by $192a$. The first filter rejects divisibility of either variable by a prime between 5 and 113. A second rejects $X$ divisible by $a_1$ or $a_2$ and $Y$ divisible by $c_1$ or $c_2$. These filters can leave composites, which only enlarges the set tested.

## The three projections

At each $P=X,a_2,a_1$, the [split is nontrivial](projection.md#infinite-exclusions). Call the side omitting $Y$ the factor $F$, and write $G=d/F$. Thus $F=c_1,c_2$ or $c$. The [constant powers](projection.md#consequences) require
$$
 3G^2 x+3F^2 y=L=34kd+2,\quad x,y>0,\quad P\mid 3x-F^2.
$$
We allow independent choices of split at the three primes. Since $3\nmid F$, the difference is nonzero, and $L<4.3d^2$ gives $P<3.3F^2$. Also $4L=17d(d-e)+8$, so
$$
 12G^2x\equiv8-17ed\pmod{F^2}.
$$
The coefficient is invertible. Test every positive representative with $3G^2x<L$, keeping any that satisfies the divisibility. The code checks that the resulting $y$ is integral. This is a necessary test only.

### Width of the arithmetic

All divisions of positive bounds use integer floors. The sieve and both factors $a,c$ fit signed 64-bit integers, with $a,c\le4057\cdot600915=2,437,912,155$. In particular $F^2<6\cdot10^{18}$. Extended Euclidean coefficients, including the final coefficient before termination, have magnitude at most the modulus. The products for rational comparisons and projection tests use signed 128-bit integers. The modular product is below $(6\cdot10^{18})^2<2^{127}$, $d\le8\cdot10^{14}+1$, and the last tested $3G^2x$ is below $L+3d^2$. The total number of progression entries is bounded by
$$
 12\cdot14896\left(600915+\frac{10^{14}\cdot15}{24\cdot385}\right)<3\cdot10^{16},
$$
using $ac=mt$, $m\ge385$ and the harmonic sum through 600915. Later counters can only decrease.

## Replay and last three records

From this directory, using Clang or GCC with 128-bit integers, run

~~~sh
c++ -O3 -std=c++17 -Wall -Wextra k_opposite.cpp -o /tmp/k-opposite
/tmp/k-opposite
python3 -IB k_near.py
~~~

The [complete scan](k_opposite.cpp) fails on changed counts or a survivor. Two optional arguments restrict the smallest prime to an inclusive interval. For example, `/tmp/k-opposite 47 59` visits 535,659 progression entries and is a short smoke test. Only the full range checks the totals below.

| Stage | Count |
|---|---:|
| Triples $q,r,s$ | 14,896 |
| Quadruples after the $t$ bound | 20,183,080 |
| Choices of $a,c$ with nonempty integer interval | 84,286,142 |
| Progression entries for both signs | 4,933,462,787 |
| No tested small factor | 566,718,226 |
| No forbidden within-side divisibility | 565,322,080 |
| Projection at $X$ | 1,826 |
| Also at $a_2$ | 3 |
| Also at $a_1$ | **0** |

| $a_1,a_2,X$ | $c_1,c_2,Y$ | $e$ | Failed prime |
|---|---|---:|---:|
| 7, 37, 9477379 | 181, 6007, 18061 | $-1$ | 7 |
| 53, 67, 826151 | 7, 4517, 742253 | $-1$ | 53 |
| 19, 383, 722837 | 37, 43, 26449201 | $-1$ | 19 |

The [short Python check](k_near.py) uses arbitrary-precision integers and a different equation for these three records. Put $Pz=3x-F^2$ and $Pw=3y-G^2$. The second divisibility follows by reducing the power equation modulo $P$, since $P\mid k$, $d^2\equiv1\bmod P$ and $P\nmid F$. Then
$$
 G^2z+F^2w=(k/P)(18d-16e).
$$
Solve for $z$ modulo $F^2$. Positivity, $P\ge5$ and $L<5d^2$ give $-F^2<z<F^2$. There are at most two representatives. Recover $w,x,y$ and test integrality and positivity directly. This short check confirms the final exclusions. It relies on the complete scan for coverage.
