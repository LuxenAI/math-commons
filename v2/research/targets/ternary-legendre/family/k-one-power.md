# Three primes on each side with one repeated base

<!-- digest -->
For a further [17-column product](seventeen.md), suppose $k$ and $d$ each have three distinct prime divisors and exactly one prime $\ell$ occurs with exponent $j\ge2$ in $p=kd$. Then **$k<10^{27}$ and $\ell^j<4\cdot10^{21}$**. The exponent is at most 30 for $\ell=5$, 25 for $\ell=7$, and 20 for $\ell\ge11$. The proof retains the entire repeated power as a Fourier axis. The [short arithmetic check](k_one_power.py) verifies the rational inequalities, without enumerating word pairs or claiming the remaining finite range is empty.
<!-- /digest -->

## Five simple primes

Let $R=\ell^j$ be the repeated full power, and write the other five primes as $q<r<s<t<u$. Thus $p=Rqrstu$, with $p=kd$, $d=8k+e$, $e=\pm1$, $k>10^8$ and $p$ coprime to $2\cdot3\cdot17$. Set $A=qr$, $M=qrs$ and $L=34p+2$. We argue under the hypothesis
$$
 k\ge10^{27}\qquad\text{or}\qquad R\ge4\cdot10^{21}. \tag{1}
$$
In the latter alternative $k>4\cdot10^{21}A/9$, since the two other factors on the side containing $R$ have product at least $A$, and $8k+e=d$. In particular $k>10^{22}$ under either alternative.

Apply [the support bound after removing one full prime power](k-many.md#a-support-bound-after-removing-any-one-prime) with $R$ removed. Then $\delta(qrstu)<33/34$ with $\delta(n)=\varphi(n)/n$. Thus $q\le157$ since the product of $1-1/x$ at $163,167,173,179,181$ exceeds $33/34$. Also
$$
 \frac1{34}<\frac1q+\frac1r+\frac1s+\frac1t+\frac1u. \tag{2}
$$
Reserve **$R$ as the axis** in [the missing-transform inequality](k-square.md#a-missing-transform-along-an-entire-axis) and fold successively over $q,A,M$. This gives
$$
 \frac1{35q}<\frac1r+\frac1s+\frac1t+\frac1u,\qquad
 \frac1{35A}<\frac1s+\frac1t+\frac1u,\qquad
 \frac1{35M}<\frac1t+\frac1u. \tag{3}
$$
The size hypotheses follow successively. We have $k>10q$, then $r<140q$ gives $A<3{,}451{,}000$ and $k>10A$, then $s<105A$ gives $M<105A^2$ and $k>10M$. In particular $t<70M$.

## Placing $u$ and $R$

If $u$ and $R$ belong to the same side of $p=kd$, then the other side has size at most $rst$. Hence $k\le rst$.

Otherwise write $X$ for the member of $\{u,R\}$ dividing $k$ and $Y$ for the one dividing $d$. Let $b$ be the prime among $q,r,s$ lying on the same side as $t$, and put $c=M/b$. The two possibilities are
$$
 (k,d)=(btX,cY)\qquad\text{or}\qquad(k,d)=(cX,btY).
$$
The repeated power $R$ may be smaller or larger than $t$. We adapt the [directional arguments](k-opposite.md) to these powers and keep track of every exponent level.

Use the [row sums and spectrum](saturation.md#row-sums-and-spectrum). At a nonprincipal character write $A_i,G_i$ for ordinary and exceptional transforms. They satisfy $A_iG_i=0$ and $16\sum |A_i|^2+\sum |G_i|^2=L$. Their principal moduli are $2k,d$, respectively. In this range $4<L/(16k^2)<18$, $L/d^2<4.3$ and $L/(16p)<2.126$ by substitution.

A block such as $tXY$ includes every choice of positive exponents on the indicated bases. Activity depends only on the order, by conjugacy over $\mathbb Q(\omega)$ since $3\nmid p$. Call a block ordinary or exceptional when **both** transforms of the indicated kind are active throughout. At a pure row block (positive powers of one prime dividing $k$) both exceptional transforms are active. At a pure column block (positive powers of one prime dividing $d$) both ordinary transforms are active. Each row-column block is [uniformly mixed](projection.md#one-choice-for-every-mixed-block), with one ordinary transform and the opposite exceptional transform. Each row has both assignments by [the nontrivial split rule](projection.md#infinite-exclusions).

The [neighbor rule](composite.md#two-tools-for-neighboring-orders) implies that a block with two complementary mixed neighbors is uniformly ordinary or uniformly exceptional. Every order must meet both neighbors, and the two alternatives are disjoint. Two levels of a single prime with the other positive exponents fixed must share an active transform, since otherwise reduction at that prime would kill all four transforms at the remaining nonprincipal order, contrary to $L\equiv2$ modulo that prime. Thus the choice is uniform. The same reasoning forces a uniform mixed assignment when each order has an ordinary neighbor and an exceptional neighbor. Whenever a transform vanishes on every extension of an order by a new prime to every positive level, monic division by the sum of powers of the new variable gives divisibility by its **full** prime power at the original order.

### When $k=btX$

If rows $t,X$ agree at $Y$, an ordinary transform has divisor $tX$ at every nonprincipal character of the $Y$ projection. At the principal character it also has this divisor. Dividing the fold entrywise by $tX$ gives nonzero Eisenstein integers, by Fourier inversion and coprimality as in [the projection bound](cofactor.md#why-a-fixed-cofactor-leaves-a-finite-problem). Parseval gives $Y^2\le4b^2+18b^2(Y-1)$ and thus $Y<18b^2$. This gives $k<(18bM+1)/8$.

If they disagree and $tXY$ is ordinary, the [full-power dual test](k-many.md#the-dual-test-for-row-powers) gives $tX<5.3c^2$, since every column of agreement divides $c$. In either case we have
$$
 k<5.3Mrs. \tag{4}
$$

In the remaining case $tXY$ is exceptional. Take the ordinary transform absent on $XY$ and fold its word to $n=tXY=p/M$. Only characters trivial on $X$ or trivial on $Y$ can contribute. Each folded entry is nonzero because it sums $M$ cube roots and $3\nmid M$. The power bound $L/16$ applies even at the principal character, since $4k^2<L/16$. Hence
$$
 1\le \frac{34+2/p}{16}M(1/X+1/Y)<2.126M(1/X+1/Y).
$$
Since $Y=(8btX+e)/c>7btX/c$,
$$
 X<2.126M\left(1+\frac{c}{7bt}\right)<45M,\qquad
 k<2.126M(bt+c/7)<4.3Mst. \tag{5}
$$
Here $c\le rs$, $b\ge q$, $t>s$ and $r<140q$. This argument allows arbitrary activity at the intermediate $tX$ orders.

### When $d=btY$

We claim $Y<34M$. Suppose instead $Y\ge34M$. Then $8cX=btY-e\ge34cb^2t-1$, so $X>4b^2t$. The assignments on $Xt,XY$ must differ, since otherwise row $X$ isolates $b$ and [the single-projection inequality](alternate.md#a-collective-bound-for-each-split) gives $X<3.3b^2$.

Let $G$ be the exceptional transform absent at $XY$. If $tXY$ is ordinary, $G$ is divisible by $Y$ at pure $X$ and at $tX$, is zero at pure $t$, and has principal value $\pm d$. Fold to $tX$ positions and divide by $Y$. The entries are integral by Fourier inversion since $\gcd(tX,Y)=1$, and nonzero since the original fold sums $b c Y$ symbols per entry. The principal power is $b^2 t^2$ and only $t(X-1)$ other characters can contribute. Parseval gives
$$
 tY^2(X^2-b^2)\le(X-1)L\le(X-1)(tXY^2+2),
$$
using $Y\ge34M$. This forces $tY^2(X-b^2)\le2(X-1)$, impossible since $X-b^2>X/2$ and $tY^2>4$.

Thus $tXY$ is exceptional throughout. Every order in $tY$ meets this exceptional block and the ordinary block at pure $t$, so $tY$ is uniformly mixed by the neighbor rule. Let $A_i$ be active at $XY$, hence absent at $Xt$. If absent also at $tY$, its nonzero value at pure $t$ would be divisible by $XY$. Every conjugate of the quotient has squared modulus at most $L/(16X^2Y^2)<18c^2/Y^2<1$, contrary to its integral norm. Hence the other ordinary transform is absent on $XY,tY,tXY$ throughout. In the fold to $tXY$ its support has fraction at most $1/Y+1/(tX)$, allowing characters trivial on $Y$ and characters supported on $Y$ alone. But $tX>4b^2t^2>4bM$ because $c<t^2$, giving
$$
 1<2.126M(1/Y+1/(tX))<2.126(1/34+1/(4b))<1.
$$
This proves $Y<34M$ and consequently $k<(34bMt+1)/8<4.3Mst$.

## Two bounds in opposite directions

Outside (4), if $u,R$ are on opposite sides, the member on the side of $t$ is below $70M$, by the preceding bounds. We have
$$
 k<300bM^2,\qquad k<371c^2 M. \tag{6}
$$
The first follows from (5) using $t<70M$ and $c\le M$, or from $k<(34bMt+1)/8$ in the column case. For the second, use the following two arguments.

* If $k=btX$, the three row powers are each below $70M$. If any two have product below $5.3c^2$ then $k<371c^2M$. Otherwise, if column $Y$ is [constant](k-many.md#assignments-and-notation) then $Y\le7$. If nonconstant, let $J$ be its unique dissenting row. The [full-power dual test](k-many.md#the-dual-test-for-row-powers) forces every $JPY$ exceptional for the other two rows $P$, since $JP\ge5.3c^2$ and the rows can agree only in columns dividing $c$. The ordinary transform active on $JY$ has divisor $k/J$ there and at pure $Y$, by vanishing at $JPY$ and at $PY$ for both $P$. At pure $J$ it vanishes, and at the principal character it has the required divisor. The [linear Parseval bound](k-two.md#the-linear-bound) on the divided $JY$ fold gives $Y<17J$ if the small correction is below $1/2$. Here the divisor $k/J$ is a product of two odd primes or prime powers, at least 35, so the correction $17e/(8(k/J))+1/(8J(k/J)^2)$ is indeed below $1/2$. Thus $Y<1190M$ in either case and $k=(cY-e)/8<371c^2M$.
* If $d=btY$, the three column powers are each below $70M$. If any pair has product below $21.001c^2$, we have $d<21.001\cdot70c^2M$ and the result follows. Otherwise let $P$ be the column isolated by $X$. For either other column $Z$, the block $XPZ$ is ordinary. If it were exceptional, $PZ$ would be uniformly mixed by adjacency to the exceptional block and to pure $P$. Its missing ordinary transform would violate [the full-power column-pair test](k-many.md#a-pair-of-columns-at-individual-exponent-levels), since the product of rows agreeing at these two columns divides $c$. The exceptional transform active on $XP$ vanishes on both $XZ$ and both $XPZ$ blocks. It therefore has divisor $d/P$ at every nonprincipal order on pure $X$ and $XP$. At pure $P$ it vanishes and its sum is $\pm d$. Applying [the dual linear fold](k-opposite.md#a-dual-linear-bound) gives $X+1\le (L/d^2)P<4.3P$. In detail, after division by $d/P$, the $XP$ fold has principal power $P^2$ and at most $P(X-1)$ other powers bounded by $L/(d/P)^2$. Thus $k=cX<301cM<371c^2M$.

The full-power tests in these arguments rely on uniform mixed or pure blocks before using the whole divisor. They do not infer divisibility by a full power from a single missing level.

## Closing the numerical bounds

In every case so far
$$
 k<301 A^2 s^3.
$$
Indeed $k\le rst$, (4), or $k<4.3Mst$ applies, and $t<70M$. The following short chain uses only (1)–(4) and this bound. Run `python3 -IB k_one_power.py` for the [exact rational comparisons](k_one_power.py).

1. We have $s>6500$. Otherwise $301A^2s^3<10^{27}$ and $9\cdot301As^3<4\cdot10^{21}$ using $A<3{,}451{,}000$, contradicting either alternative of (1).
2. If $s>L_0$, then (2) gives $2/q>1/34-3/L_0$. For $q\ge37$ it also gives $1/r>1/34-1/37-3/L_0$. For $q\le31$ use $1/r>1/(35\cdot31)-3/L_0$ from (3). With $L_0=6500$ this gives $q\le67$ and $A<68000$.
3. Now $k>4\cdot10^{21}A/9$ under either hypothesis, so $s>27800$. Repeating step 2 at 27800 gives $r<1230$ and $A<39000$. Hence $33000<s<4{,}100{,}000$, using $k<301A^2s^3$ below and $s<105A$ above.
4. Bound (4) is impossible since $5.3rs^2<4\cdot10^{21}/9$ in this range. Thus $k<4.3Mst$ and $t>4\cdot10^{21}/(9\cdot4.3s^2)>6{,}000{,}000$. Using $1/s+1/t+1/u<1/33000+2/6000000$ in step 2 gives $r<1124$ and $A<35000$.
5. Now $s<3{,}675{,}000$. Apply $t>4\cdot10^{21}/(9\cdot4.3s^2)$ and $1/s>1/(35A)-2/t$ twice. The first round gives $s<1{,}810{,}000$ and the second $s<1{,}340{,}000$. Hence $M<4.7\cdot10^{10}$.

If $u,R$ were on the same side, $k\le rst<1124\cdot1340000\cdot70\cdot4.7\cdot10^{10}<4\cdot10^{21}A/9$ since $A\ge35$. Therefore (6) holds. For $b\le r$ the first inequality of (6) gives $k<10^{27}$. For $b=s$ the second gives the same conclusion since $c=A<35000$.

Finally, if $R\ge4\cdot10^{21}$ then it cannot lie on the side of $t$ because $70M<4\cdot10^{21}$. Thus it is the single power on the other side besides the factors of $c$. We have $cR\le8k+1$, so (6) gives
$$
 R<2401 b^2 M,\qquad R<2969M^2/b.
$$
Multiplying the first by the square of the second gives
$$
 R^3<2401\cdot2969^2 M^5<(4\cdot10^{21})^3.
$$
Both alternatives of (1) have failed.

For comparison, the integer bound $k<10^{27}$ alone gives $d=8k+e<8\cdot10^{27}$. The two other factors on the side of $R$ give $R<8\cdot10^{27}/35$ (or $8\cdot10^{27}/77$ for base 5, and $8\cdot10^{27}/55$ for base 7). At base 5 this alone would allow exponent 37. The direct $4\cdot10^{21}$ bound is stronger. Since $5^{31},7^{26},11^{21}$ each exceed $4\cdot10^{21}$, the exponent limits follow. This is a finite reduction. It does not prove nonexistence below these cutoffs.
