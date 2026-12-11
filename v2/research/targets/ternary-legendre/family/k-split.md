# A necessary small unchanged factor for two row primes

<!-- digest -->
In a further [17-column product](seventeen.md) with $k=ST$ supported on two distinct primes, at least one full prime power of $d=8k+e$ must have the same assignment at $S$ and $T$. **The product of all such powers is $5$, $7$ or $35$.** Each pair of powers of $d$ including an unchanged one has both ordinary transforms active at all positive exponent levels. Every three-prime block $PRZ$ with $P\in\{S,T\}$ and opposite choices at $PR,PZ$ also has both ordinary transforms active. The exclusion of unchanged powers $11,13$ uses an [exact short finite check](k_two.py). The remaining configurations are open.
<!-- /digest -->

## Setup and the contrary hypothesis

Use [the two-prime row-factor result](k-two.md) for a further product with 17 columns. Write $k=ST$ with $S<T$ the two full prime powers, $d=8k+e$ with $e=\pm1$, $p=kd$, $k\equiv-e\pmod{24}$, $k>10^8$, and $W=(17p+1)/24$. All primes of $p$ are at least 5. A block such as $PRZ$ denotes all orders whose prime divisors are precisely the three indicated bases, with each exponent varying from 1 to its full exponent.

Assume every $R$ changes assignment. In other words, if the ordinary transform of one component and the exceptional transform of the other are active on $SR$, the opposite choices hold on $TR$. Group the full powers of $d$ by their two assignments at $S$. Let the resulting products be $U>V$. Both groups are nonempty by [the nontrivial split rule](projection.md#infinite-exclusions). The unordered split at $T$ is the same. Products $U,V$ may each have several prime divisors.

Take full powers $R,Z$ in opposite groups. At $PRZ$ for $P=S$ or $T$, the two neighboring blocks $PR$ and $PZ$ have complementary active sets. Since the two transforms from the same component cannot both be active, the three-prime block has either both ordinary transforms or both exceptional transforms. Its choice cannot change with any positive exponent: if two levels of a prime had disjoint active sets, reduction over that prime would kill all four transforms at the remaining nontrivial order, contradicting the energy $2(17p+1)\equiv2$ there modulo the prime. This is the [neighboring-order argument](composite.md#two-tools-for-neighboring-orders).

Suppose for contradiction that **every** such $PRZ$ block has both ordinary transforms active.

## Grouping the divisibilities

Fix $P\in\{S,T\}$ and $D\in\{U,V\}$. Write $Q=k/P$ and $E=d/D$. Choose any full prime power $R$ in $D$. On $PR$, denote the active ordinary and exceptional transforms by $F,G$. Then

* $F$ is divisible by $Q$, since both ordinary transforms vanish on every extension $PQR$ by [the three-prime result](k-two.md#an-ordinary-three-prime-block-is-impossible-when-the-assignments-change).
* $G$ is divisible by every full prime power $Z$ in $E$ since it vanishes on every $PRZ$ by the contrary hypothesis. Thus it is divisible by $E$.

In each step we use all positive exponent levels of the added prime. At a fixed character of order $m$ on $PR$, evaluate the word polynomial at the product of that character and a variable $X$. If it vanishes at every nonidentity $Z$-th root in the variable, it is divisible by $1+X+\cdots+X^{Z-1}$ by monic polynomial division, giving divisibility by $Z$ at $X=1$. This reasoning holds at each choice of the two exponents in $PR$.

The nonprincipal transforms are divisible by $1-\omega$, where $\omega$ is a primitive cube root. Also $16\mid |G|^2$ by the energy equation. Since $3$ and $16$ are coprime to each other and to $Q,E$, the powers
$$
 x=|F|^2/(3Q^2),\qquad y=|G|^2/(48E^2)
$$
are algebraic integers with $Q^2x+E^2y=W$. They are positive. At pure $P$ the ordinary transform vanishes, and at pure $R$ the exceptional transform vanishes.

## Constant powers even for small constituents

We claim that whenever
$$
 \frac{W}{Q^2 E^2}<2.7,
$$
there are positive integers $a_{PD},b_{PD}$ satisfying
$$
 W=Q^2 D a_{PD}+E^2 P b_{PD}. \tag{1}
$$
In particular the whole composite factor $D$ occurs, even though the mixed frequencies used here each involve only **one** prime of $D$.

Let $c$ be the least nonnegative residue of $W/Q^2$ modulo $E^2$ and $c'=(W-Q^2c)/E^2$. Use [the integral matrix argument](interpolation.md#1-an-integral-matrix-for-the-mixed-values) on $C_P\times C_R$, with the present $Q,E$ as divisors. Only the size of the second grid has changed from the individual prime-power setting. The coefficient denominator $3Q^2 E^2$ is coprime to $PR$, both axis zeros hold, and the mixed values
$$
 H=(x-c)/E^2=(c'-y)/Q^2
$$
are real algebraic integers in an interval of length below $2.7$. The matrix represents all nonprincipal characters in each coordinate, including the lower positive prime powers.

For clarity the small grid requires only the initial part of [the sparse-column calculation](interpolation.md#2-sparse-columns-of-zero-sum). On the $R-1$ nonzero column indices, take differences from one reference column and center each resulting vector to sum zero. The vectors are Eisenstein integral by the trivial-$P$ congruence from the axis zero of $G$. Their total squared deviation from their mean is at most $2.7^2/4<2$, by Parseval first over $R$ and then over $P$. Two distinct vectors are at squared distance at least 2. If the largest multiplicity is $R-1-m$, the sum of squared deviations is at least $m$ by the pairwise-distance identity. Thus $m\le1$. Since $R-1\ge4$, the majority is unique. Conjugate reversal permutes the vector classes, taking each column index to its negative, and must preserve the majority. Its complement has even size, since $R$ is odd. Hence $m=0$, including at $R=5$.

Subtract the common column as in [the axis construction](interpolation.md#3-one-integer-for-the-two-missing-axes). There are now no nonzero-index columns, so for each nonprincipal $P$ character $H$ is independent of the second character, including the value at 1. By the ordinary axis zero, $c+E^2H\equiv0\pmod R$ there. Any two of these values of $H$, including any conjugates, have difference divisible by $R$ and of absolute value below $2.7$ under every embedding. As $R\ge5$, the integral norm forces the difference to vanish. Thus the common value is an integer $n_R$. Replacing the single remaining column by $n_R$ times the point mass at index zero preserves the mixed values. The exceptional axis zero now gives $c'-Q^2n_R\equiv0\pmod P$.

All constituents $R$ of $D$ use the same $c,c',Q,E$. Thus their integers $n_R$ agree modulo $P$ and lie in one interval of width below $2.7<P$, so they all coincide. The first congruence for each $R$ gives $D\mid x$, and the second gives $P\mid y$. These are actual positive mixed powers after normalization, proving (1).

## Why the grouped equations are incompatible

Put $r=T/S>1$, $w=U/V>1$. The largest width among the four choices is
$$
 W/(S^2V^2)=\frac{17+1/p}{24}\,rw.
$$
The $SV$ width is below 1. If $S\ge V/3$, then $S^2 U^2\ge d^2/9>W$ and the $TV$ width is below 1. If $S<V/3$, then $T^2 V^2>9k^2>W$ and the $SU$ width is below 1. Applying (1) at those choices gives exactly the two equations used in each case of [the quadratic bound](alternate.md#a-quadratic-bound-when-d-has-two-prime-divisors), with $A=S$, $B=T$. That integer argument only uses the equations and coprimality. It gives $k<3.3V^2$ and $V>5504$. In the second case it gives $d<28 S^2$, sharpened to $d<26S^2$ by the [integer $z$ calculation](alternate.md#a-restriction-for-a-smaller-prime-congruent-to-three-modulo-four), which uses no residue condition on the base prime in Case 2.

In particular in that second case $r=(d-e)/(8S^2)<3.251$, so the $TV$ width $(17+1/p)r/(24w)$ is below $2.31$. Thus **both $SV$ and $TV$ satisfy (1) in all cases**. As in the [sign argument](alternate.md#a-restriction-for-a-smaller-prime-congruent-to-three-modulo-four), this gives the integer
$$
 j=\frac{V^2-24(Sb_{SV}+Tb_{TV})}{k},\qquad
 j\equiv-e\pmod{24},\qquad -3.3V^2/k<j<V^2/k.
$$
Since $8k=UV-e>V^2$, this forces $j=-e$ or $j\in\{-23,-25\}$. In the latter alternatives $w<26.4/23+1/V^2<1.15$. In Case 1, $r=k/S^2\le9k/V^2<1.3$ for that range of $w$, and in Case 2 we already have $r<3.251$. Thus the largest width is less than $(17+10^{-8})\cdot3.251\cdot1.15/24<2.7$. All four equations (1) follow, contradicting [the four-equation Pell argument](quadratic.md#four-compatible-congruences). That argument requires only positive integers in the equations. It does not require primality of $U,V$.

It remains to handle $j=-e$. In [the sign and square calculation](interpolation.md#6-reducing-the-sign-and-obtaining-a-square), begin at equation (4), which follows directly from $j=-e$ and the two equations (1) at $SV,TV$. The lower bound $k/V^2>0.36$ used earlier in that calculation can here be replaced by $k/V^2>1/8$. Indeed the integer $m_1m_2\equiv-e\pmod{24}$ still lies strictly between $-2e-k/V^2$ and 8, forcing $m_1m_2=-e$. Hence $e=1$, $z=24|t|$, $z^2=V^2+k$ and $|m_1|=|m_2|=1$. The definitions of $m_1,m_2$ give $S=z-V$ and $T=z+V$, since $z>V$ and $S<T$. If $S<V/3$, this makes $T/S=1+2V/S>7$, contradicting $r<3.251$. Thus $S\ge V/3$, giving $k/V^2=S(S+2V)/V^2\ge7/9$.

The [single-power proof](interpolation.md#7-the-exceptional-powers-use-a-single-value) and [final Pell contradiction](interpolation.md#8-the-pell-obstruction) now apply without change. Indeed both prime powers of $k$ have the same unordered split $U,V$, the pure exceptional powers satisfy the required congruences by [the projection theorem](projection.md#consequences), and $0.36<k/V^2<3.3$. With $V>5504$ and $e=1$, we have $26/9<U/V<26.401$. Those arguments use no individual primality assumption on $U,V$. This gives the desired contradiction.

## Location of the forced interaction

There must therefore be opposite constituents $R,Z$ and $P\in\{S,T\}$ such that the entire block $PRZ$ has both exceptional transforms active. At $RZ$ an exceptional transform is required by that neighbor, and an ordinary transform by the neighbor $R$. The assignment is constant since two different mixed assignments are disjoint. At $PR$ the active ordinary transform is divisible by $Q$ as above and additionally by $Z$ by the forced interaction. It is also divisible by $1-\omega$. Thus all conjugates of its nonzero quotient by $(1-\omega)QZ$ have squared modulus at most $W/(Q^2Z^2)$. Taking norms gives $Z\le\sqrt W/Q<2.381P$. Interchanging $R,Z$ gives the same bound for $R$. We next rule out the interaction itself.

## Opposite changed powers cannot have this interaction

For this step only $R$ and $Z$ need to change assignment. Suppose they are opposite at $S$ and that a block $PRZ$ has both exceptional transforms active, for $P=S$ or $T$. As above, at every order in $RZ$ exactly one ordinary transform and the opposite exceptional transform are active. The choices coincide across all positive exponent levels by the neighboring-order argument. Call the absent ordinary transform the second one. Interchange $R,Z$ so it is also absent at $SR$ and $TZ$. The first ordinary transform is absent at $TR$ and $SZ$.

Write $X_i$ for the squared magnitude of the ordinary transform of component $i$. At every nonprincipal character in the pure $R$ projection,
$$
 X_2=3S^2 Z^2 x,\qquad X_1=3T^2 y,\qquad S^2 Z^2 x+T^2 y=W
$$
for algebraic integers $x,y$, by full-level divisibility and the factor $1-\omega$. At pure $Z$ use the same formulas with $S,T$ interchanged and $R$ in place of $Z$ on the right.

For two characters in the pure $R$ projection the difference $(x-x')/T^2$ is an algebraic integer, by the equation and coprimality. Every conjugate has absolute value at most $W/(k^2 Z^2)<5.667/25<1$. The norm forces equality of the two values of $x$. This compares **all** nonprincipal characters in the projection, including all conjugates and all positive exponent levels. Hence both powers are rational integers, constant on that projection. Denote them by $X_i(R)$ and likewise at $Z$. Orthogonality gives
$$
 X_i(R)\equiv4k^2\pmod R,\qquad X_i(Z)\equiv4k^2\pmod Z,
$$
since the sum of powers over the $R$ characters is $4k^2+(R-1)X_i(R)$ and is divisible by $R$ by Parseval for the folded word. The same reasoning applies to $Z$.

Now
$$
 X_2(R)-X_1(Z)=X_2(Z)-X_1(R)=3nk^2
$$
for an integer $n$. The equality follows from the common power sum $3W$, and the two expressions give divisibility by $3S^2$ and $3T^2$ respectively. We have $|n|<W/k^2<5.667$. Modulo $R$ the second expression is $-4k^2$ since $R^2\mid X_2(Z)$. Modulo $Z$ the first expression is $-4k^2$ likewise. Thus $RZ\mid3n+4$, impossible since $RZ\ge35$ and $0<|3n+4|\le19$.

Together with the forced interaction above this proves that **at least one power is unchanged**. It also rules out an exceptional $PRZ$ block for any two opposite changed powers in the presence of other unchanged powers.

## The two larger unchanged powers fail a moment test

By [the projection bound](k-two.md#unchanged-assignments-and-a-common-divisor) an unchanged full power $R$ belongs to $\{5,7,11,13\}$. Name the ordinary transform absent at both $SR$ and $TR$ the first one. Fold its word to $R$ positions and multiply by $e/k$. This gives an Eisenstein integral word $v$ by the same divisibility and Fourier inversion argument as in [the projection bound](composite.md#the-four-choices-of-active-components). Its sum is $2$, since the original sum was $2ek$. Each entry has the same residue modulo $1-\omega$, being $e/k$ times a sum of $p/R$ cube roots. Its residue is therefore $2/R$ in the field of three elements. Every squared norm is $1$ modulo 3. At any nonprincipal character,
$$
 |\widehat v|^2\le\frac{3W}{k^2}
 =17+\frac{17e}{8k}+\frac{1}{8k^2}<17.000001.
$$
Parseval bounds $\sum_j|v_j|^2$ by $(4+(R-1)17.000001)/R$. Its integer part is 15 at $R=11$ and 16 at $R=13$. In either case, at most one entry has norm 4 and all remaining entries have norm 1. Indeed the next possible nonunit norm in the residue class is at least 7. The norm-one elements are the six units, and the norm-four elements twice the units (the norm $a^2-ab+b^2$ is even only when $a,b$ are both even).

Let $\sigma=1$ at 11 and $-1$ at 13. The residue condition therefore says $\sigma v$ has entries in $\{1,\omega,\omega^2\}$, with at most one exception of the form $-2\omega^j$. Its sum must be $2\sigma$. Run the following from this directory.

```sh
python3 -IB k_two.py
```

| $R$ | Generated words | After unit decimation |
|---|---:|---:|
| 11 | 10,080 | 1,016 |
| 13 | 79,002 | 6,602 |

[The replay](k_two.py) enumerates symbol counts with the required sum, translates the exceptional symbol to index zero when present, and otherwise puts a least frequent occurring symbol there. It tries every placement of the remaining symbols and keeps the lexicographically first phase list among unit decimations. Translation preserves the powers and decimation permutes them. If $C$ is the cyclic autocorrelation of a word, the zeroth coefficient of its sixteenth cyclic convolution power is exactly
$$
 \frac1R\sum_\chi |\widehat v(\chi)|^{32}.
$$
Four squarings in the Eisenstein group ring compute this integer. For every retained word it exceeds $(171/10)^{16}$, whereas all powers, including the principal power 4, must be below $17.000001$. The code checks the strict inequality by integer multiplication and also checks both coverage counts. Consequently the nonempty product $H$ of unchanged powers belongs to $\{5,7,35\}$.

## A pair including an unchanged power is ordinary

Let $R\in\{5,7\}$ be unchanged and retain the preceding numbering. Let $Z$ be any other full prime power in $d$, of base $z$. Take any order $Rz^j$ with $1\le j\le v_z(Z)$. If an ordinary transform is absent at this order, its value at a nonprincipal character of $R$ is divisible by $z$. Indeed the word polynomial at this $R$ character times a variable vanishes at all primitive $z^j$-th roots of the variable. Monic division and $\Phi_{z^j}(1)=z$ suffice, without assuming anything at the other levels of $Z$.

At that $R$ character put $\lambda=X_1/k^2=|\widehat v|^2$. The number $a=\lambda/3$ is an algebraic integer because all entries of $v$ have the same residue modulo $1-\omega$. Every conjugate is in $(0,5.667)$. If the first ordinary transform were absent at $Rz^j$, then $z^2\mid a$ since $z\nmid3k$, contradicting the norm bound. If the second were absent, then
$$
 3a\equiv 3W/k^2\equiv8\pmod z.
$$
Here $3W=(17p+1)/8$ and $64k^2\equiv1\pmod z$ by $z\mid d$.

Let $b$ be the least nonnegative residue of $8/3$ modulo $z$. For $z\ge7$, every conjugate of $(a-b)/z$ has absolute value less than 1 because $0\le b\le z-1$ and $0<a<5.667$ at every embedding. At $z=5$, use $b=1$ to obtain the same strict bound. Hence $a=b$ is a positive integer at most 5. Since $R$ is prime, this implies $X_1=3ak^2$ at **every** nonprincipal character of $R$ by conjugacy. The projection congruence gives $R\mid3a-4$, while $z\mid8-3a$. For $a=1,2,3,4,5$ the first expression is $-1,2,5,8,11$ respectively. Only $R=5,a=3$ remains, and then $8-3a=-1$. This is impossible.

Thus both ordinary transforms are active throughout $RZ$. If $PR$ and $PZ$ have opposite assignments, the two possibilities at $PRZ$ are both ordinary or both exceptional, and the latter has no active transform in common with $RZ$. Along with the changed-pair argument this proves the asserted three-prime rule in all cases.
