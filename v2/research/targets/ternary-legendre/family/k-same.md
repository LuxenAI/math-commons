# The two largest primes must lie on opposite sides

<!-- digest -->
In the 17-column product model suppose $p=kd$ is square-free, with three primes in each of $k,d$. The two largest primes of $p$ cannot both divide $k$, by size alone. If both divide $d$, all 2,624 remaining arithmetic candidates fail a single row projection. This leaves only opposite sides in this distribution.
<!-- /digest -->

## Ordering and the two cases

Use the [square-free bounds](k-square.md#six-distinct-primes-with-three-on-each-side). We have $k>10^8$, $d=8k+e$ with $e=\pm1$, $k\equiv-e\pmod{24}$ and $\gcd(kd,6\cdot17)=1$. Write the primes of $p$ as $q<r<s<t<u<v$. The bounds used here are
$$
 q\le59,\qquad r\le97,\qquad s<140q,\qquad
 \delta(p)<16/17,\qquad \delta(p/q)<33/34,
$$
where $\delta(n)=\varphi(n)/n$. In particular $qrs<59\cdot97\cdot8260<10^8$. No bound on $k$ from the contrary assumption in the square-free replay is used here.

Suppose $u,v$ are on the same side. The third prime on that side cannot be $t$, since the other side would be $qrs$. Denote the third prime by $m\in\{q,r,s\}$ and put $a=qrs/m$. The other side is $at$.

### Both in the row factor $k$

Then $k=muv$ and $at=8muv+e>8mt^2$. Consequently
$$
 t<\frac{a}{8m}\le\frac{rs}{8q}<\frac{97\cdot140}{8}<1698.
$$
Since $t>s$ we also have $8q<r\le97$, hence $q\le11$ and $s<1540$. This gives
$$
 k\le\frac{rst+1}{8}<\frac{97\cdot1540\cdot1698+1}{8}<32\,000\,000,
$$
which is impossible.

### Both in $d$

Here $k=at$ and $muv=8at+e$. Since $u>t$ and $mv>1$ we have $mvt<muv-1\le8at$. Thus
$$
 v<8a/m\le 8rs/q<8\cdot97\cdot140=108640.
$$
This bound covers every prime in the search. In particular $t$ lies in the range
$$
 \max\{s,\lfloor10^8/a\rfloor\}<t\le\lfloor(8a-1)/m\rfloor.
$$
For each sign the two necessary congruences
$$
 at\equiv-e\pmod{24},\qquad 8at\equiv-e\pmod m
$$
specify one residue class modulo $24m$ because $m$ is distinct from the primes in $a$ and coprime to 24.

## One projection suffices

For each surviving factorization the [exceptional projection theorem](projection.md#consequences) at the largest row prime $t$ requires a nontrivial split of $d$ into two coprime sides. Up to exchanging components, these must be $f,g$ with $f\in\{m,u,v\}$ and $g=d/f$. Write $L=34kd+2$. For one of the three splits there must be positive integers $x,y$ with
$$
 f^2 x+g^2 y=L/3,\qquad 3x\equiv g^2\pmod t.
$$
Both components obey the corresponding congruence, so choosing the singleton side first loses no orientation. To try every $x$, start at the least positive residue of $(L/3)(f^2)^{-1}$ modulo $g^2$ and add $g^2$ while $f^2x<L/3$. This tests positivity of $y$ and gives it automatically as an integer. **No split passes** for any of the candidates.

## Replay

Run `python3 -IB k_same.py`. The [checker](k_same.py) sieves all primes through 108640. It generates $q,r,s$ under the bounds above, omitting a triple if either $\delta(qr)(1-1/s)^4\ge16/17$ or $\delta(r)(1-1/s)^4\ge33/34$. These are lower bounds on the corresponding densities, increasing with $s$. It visits the indicated progression for every choice of $m,e$. Trial division finds the least prime factor $u$ of $d/m$ when composite, and the sieve tests the other quotient $v$. A prime cofactor, a repeated prime or any failure of $t<u<v$ is rejected.

| Stage | Count |
|---|---:|
| Ordered triples $q<r<s$ | 14,896 |
| Progression entries before primality of $t$ | 770,582 |
| Prime $t\ne17$ | 278,683 |
| Also $17\nmid d$ | 261,257 |
| Factorizations with distinct primes $t<u<v$ | 2,624 |
| Singleton splits tested at $t$ | 7,872 |
| Passing splits | 0 |

The SHA-256 digest of the 2,624 sorted sextuples $q,r,s,t,u,v$, each written as decimal integers separated by single spaces and terminated by LF, is `cc890f17087cdc77564b9c860ea99747aa2966e8de11b3f91815e58449185420`. This checks the candidate list before the projection test. The result is confined to this factor distribution and the 17-column product model.
