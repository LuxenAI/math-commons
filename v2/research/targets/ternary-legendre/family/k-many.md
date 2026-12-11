# Multiple row primes require genuinely different projections

<!-- digest -->
For a further 17-column product, the full prime powers of $k$ must induce at least two **different unordered splits** of $d$. This holds for arbitrary numbers of prime powers on either side. We also bound when a pair of prime powers can lose a transform. With three primes in each factor, at most one column of the assignment matrix is constant. If neither 5 nor 7 occurs to the first power in $d$, only two matrix patterns remain up to relabeling. Neither pattern is asserted to be realizable. With six distinct primes the two smallest are at most 83 and 157 respectively, by a separate support bound.
<!-- /digest -->

## Assignments and notation

Use the [17-column problem](seventeen.md), including the [projection bounds](projection.md). We consider a solution other than $p=7$. Write $p=kd$, $d=8k+e$, $e=\pm1$, $k\equiv-e\pmod{24}$, $k>10^8$, $L=34p+2$ and $W=L/48$. The primes in $p$ are at least 5 and exclude 17. Letters $S,T$ denote full powers of distinct primes of $k$, and $R,Z$ full powers of distinct primes of $d$. A block $SR$ includes all character orders with exactly those prime bases at any positive exponents up to their full levels.

Call the ordinary transforms $A_1,A_2$ and the exceptional transforms $G_1,G_2$, with powers $X_i,Y_i$. At each nonprincipal character,
$$
 A_iG_i=0,\qquad 16(X_1+X_2)+Y_1+Y_2=L.
$$
At pure $S$ both exceptional transforms are active, and at pure $R$ both ordinary transforms are active. Make a binary matrix with rows $S$, columns $R$, and entry 1 when $A_1,G_2$ are active at $SR$, 0 when $A_2,G_1$ are active. The [mixed-block rule](projection.md#one-choice-for-every-mixed-block) ensures each entry is independent of both exponents. Each row separates the columns into two nonempty sets, yielding the unordered split of $d$ into the products of the two sets.

A constant column must be 5 or 7. Indeed one ordinary transform is then absent at $SR$ for **every** $S$, so its pure $R$ projection is divisible by $k$. The [size bound](projection.md#infinite-exclusions) gives $R\le17$, and the [small-word moment test](k-split.md#the-two-larger-unchanged-powers-fail-a-moment-test) excludes 11 and 13. That test uses only the divisor $k$, the sum $2ek$ and the power bound $3W$. It needs no limit on the number of factors of $k$.

## A pair of columns at individual exponent levels

For a column $R$ let $K_i(R)$ be the product of the row powers where $A_i$ is absent at $SR$, so $K_1(R)K_2(R)=k$. For two columns $R,Z$ put
$$
 C=\prod_{S:\,SR,SZ\text{ have the same entry}} S,\qquad B=k/C.
$$
Write $r,z$ for the bases of $R,Z$. Suppose one ordinary transform, say $A_1$, vanishes at just one specified order $r^i z^j$ with both exponents positive. Then
$$
 rz<21.001 C^2,\qquad r,z<21.001 B^2. \tag{1}
$$
If the same transform vanishes throughout $RZ$, the inequalities also hold with $R,Z$ in place of $r,z$.

Here is the argument. At order $r^i$ the first transform is divisible by $z$ by monic division using $\Phi_{z^j}(1)=z$. It is also divisible by $K_1(R)$, using all positive levels in each corresponding row prime. Thus
$$
 X_1=3K_1(R)^2 z^2 x,\quad X_2=3K_2(R)^2 y,\quad
 K_1(R)^2 z^2 x+K_2(R)^2 y=W
$$
for algebraic integers $x,y$. The 3 comes from $1-\omega$ dividing every nonprincipal transform. The difference of two conjugate $x$ values divided by $K_2(R)^2$ is integral by coprimality. Every conjugate of this difference quotient has modulus at most $W/(k^2 z^2)<5.667/25<1$. It vanishes by taking its norm. Hence the two powers are rational integers at this level. Write them $P_1,P_2$, and write $Q_1,Q_2$ for the analogous pair at $z^j$. Reduction at the corresponding base prime makes the remaining character trivial, so
$$
 P_i\equiv4k^2\pmod r,\qquad Q_i\equiv4k^2\pmod z,
 \qquad z^2\mid P_1,\quad r^2\mid Q_1.
$$

Because $P_1+P_2=Q_1+Q_2=3W$, the differences have the form
$$
 P_1-Q_1=Q_2-P_2=3C^2 n,\qquad
 P_1-Q_2=Q_1-P_2=3B^2 m.
$$
For example each agreeing row power contributes its square to the first difference via one of its two expressions. The same argument on the second difference applies to all disagreeing powers. Both $n,m$ are integers and satisfy
$$
 |n|<5.667B^2,\quad |m|<5.667C^2,\quad
 r\mid 3n-4B^2,\quad z\mid 3n+4B^2,\quad rz\mid 3m+4C^2.
$$
All three expressions on the right are nonzero modulo three. Since $3\cdot5.667+4=21.001$, this proves (1). For absence throughout the block the divisors $z,r$ in the pure transforms improve to $Z,R$. The same comparison of $x$ works between arbitrary nonprincipal characters of $R$, and likewise on $Z$. Thus the powers are constant throughout each pure projection. Summing each power over the entire projection gives the congruence to $4k^2$ modulo its **full** power by character orthogonality. This proves the stronger version.

In particular complementary columns ($C=1$) always have both ordinary transforms active throughout $RZ$ since $rz\ge35$. Identical columns ($B=1$) can lose one only for the base pairs $\{5,13\}$ or $\{11,19\}$. Indeed exchange the columns to get $0\le n\le5$ and test the prime divisors of $3n-4,3n+4$ as in [the two-row calculation](k-tail.md#a-single-missing-row-at-any-two-positive-exponent-levels).

### The dual test for row powers

For rows $S=s^a,T=t^b$, let $H$ be the product of columns where their entries agree and $D=d/H$. Put $s_*=s^{\min(a,2)}$, $t_*=t^{\min(b,2)}$. If an exceptional transform vanishes at a single order $s^i t^j$ in $ST$, then
$$
 s_*t_*<5.3 H^2,\qquad s_*,t_*<5.3 D^2.
$$
If the same transform vanishes throughout $ST$, these hold with $S,T$ instead. In particular if a column $R$ changes assignment between these two rows and any order of $STR$ has both ordinary transforms active, the full-power inequalities must hold.

To see this, label the absent transform $G_1$. Write $P_i=Y_i(S), Q_i=Y_i(T)$ for the constant positive integer powers from [the pure projections](projection.md#consequences). Thus $P_i\equiv d^2\pmod S$, $Q_i\equiv d^2\pmod T$. We have $t^2\mid P_1$ and $s^2\mid Q_1$ by the same monic division, with full squares $T^2,S^2$ for absence throughout. The agreeing and disagreeing columns give
$$
 P_1-Q_1=Q_2-P_2=3H^2m,\qquad
 P_1-Q_2=Q_1-P_2=3D^2n.
$$
Therefore $s_*\mid3m-D^2$, $t_*\mid3m+D^2$, $s_*t_*\mid3n+H^2$. None of the three right sides vanishes modulo three. The bounds follow from $|3H^2m|,|3D^2n|<L<4.3 d^2$.

For the final assertion, the complementary neighbors $SR,TR$ force either both ordinary or both exceptional transforms throughout $STR$. The choice is uniform by the [neighbor reduction](composite.md#two-tools-for-neighboring-orders) applied one exponent at a time. If both ordinary transforms occur, $ST$ needs an ordinary transform by this neighbor and an exceptional one by $S$. The resulting mixed assignment is uniform by the same reduction, so one fixed exceptional transform is absent throughout $ST$.

## Why a common unordered split fails

Suppose all rows give the same unordered split $d=UV$, $U>V$. There must be two orientations of this split, since otherwise every column would be constant and $d\mid35$. Group the rows by orientation into products $A<B$, so $k=AB$. All four group products are pairwise coprime and greater than one. Fix $P\in\{A,B\}$ and $D\in\{U,V\}$ and put $Q=k/P$, $E=d/D$. For full constituents $S\mid P,R\mid D$ let $F,G$ denote the active ordinary and exceptional transforms at $SR$.

* Every $T\mid Q$ that is a full constituent has the same unordered split as $S$. Thus both exceptional transforms are active throughout $ST$ by the [common-split lemma](alternate.md#a-common-split-forces-both-exceptional-transforms-on-two-prime-orders). Since the neighbors $SR,TR$ are complementary, $STR$ must have either both ordinary or both exceptional transforms. It must meet $ST$, hence has both exceptional transforms.
* Every full constituent $Z\mid E$ gives columns $R,Z$ complementary at **all** rows. Thus $RZ$ has both ordinary transforms by (1). The complementary neighbors $SR,SZ$ and the ordinary neighbor $RZ$ force both ordinary transforms at $SRZ$.

These uses of the [neighbor rule](composite.md#two-tools-for-neighboring-orders) are pointwise in the exponents. It follows that $Q\mid F$ and $E\mid G$. The normalized algebraic integers
$$
 x=|F|^2/(3Q^2),\qquad y=|G|^2/(48E^2)
$$
satisfy $Q^2x+E^2y=W$. Here $16\mid |G|^2$ by the energy equation.

Whenever $W/(Q^2E^2)<2.7$, apply the [small-grid constant-power lemma](k-split.md#constant-powers-even-for-small-constituents) on each individual grid $S,R$. Its two divisors $Q,E$ are coprime to the grid, both missing-axis zeros hold, and all positive exponent levels are present. It gives constant positive integer values $x_{SR},y_{SR}$ with $R\mid x_{SR}$ and $S\mid y_{SR}$. To combine **both** sets of constituents, compare any two grids. The integer
$$
 (x_{SR}-x_{S'R'})/E^2=(y_{S'R'}-y_{SR})/Q^2
$$
has absolute value less than 2.7. If $R=R'$ it is divisible by $R$, and if $S=S'$ it is divisible by $S$. Either forces equality. Connecting any two grids by first changing the row and then the column shows all values coincide. Consequently
$$
 W=Q^2 D a_{PD}+E^2 P b_{PD},\qquad a_{PD},b_{PD}\in\mathbb Z_{>0}. \tag{2}
$$

This is precisely the input to the [grouped-equation contradiction](k-split.md#why-the-grouped-equations-are-incompatible), with the two row labels there replaced by $A,B$. To make explicit why the grouping preserves the hypotheses:

* That argument uses (2) whenever the width is below 2.7 and otherwise only $AB=k$, $UV=d$, coprimality, the congruence and size conditions above. The two widths for $D=V$ ultimately give $k<3.3V^2$ and an integer $j\in\{-e,-23,-25\}$.
* The two large negative alternatives force all four equations (2), excluded by the [four-equation argument](quadratic.md#four-compatible-congruences). In the other alternative the [square calculation](interpolation.md#6-reducing-the-sign-and-obtaining-a-square) starting at (4) gives $e=1$, $z^2=V^2+k$, $24\mid z$, $A=z-V$, $B=z+V$, and the grouped argument yields $k/V^2\ge7/9$.
* The [single-value and Pell steps](interpolation.md#7-the-exceptional-powers-use-a-single-value) require the congruences $S\mid 3x_S-V^2$ with $3U^2x_S+3V^2y_S=L$ for **each individual** row power $S$, not an assumed pure projection on the composite groups. These follow directly from the common split. The ratio satisfies $0.36<k/V^2<3.3$ and $26/9<U/V<26.401$, as required.

Thus a common unordered split is impossible for any number of rows or columns.

## Three primes in each factor

When $d$ has three distinct primes, each row isolates one column from the other two. At least two different columns must be isolated. If just two are isolated, their columns are complementary, so both ordinary transforms are active throughout the corresponding two-prime block.

At most one column can be constant. Two constant columns with the same entry would make the third constant too, by nontriviality of every row. Two constant columns with opposite entries would have to be 5 and 7, and every row would isolate one of these. The [collective bound](alternate.md#a-collective-bound-for-each-split) would give $k<5^4 7^4<10^8$. This part holds with any number of row powers.

Now suppose $k$ also has three distinct primes. If there is **no** constant column, then up to permutations of rows and columns and simultaneous complementation of every entry the only possibilities are
$$
 \begin{pmatrix}1&0&0\\0&1&0\\0&0&1\end{pmatrix},
 \qquad
 \begin{pmatrix}1&0&0\\0&1&1\\0&1&0\end{pmatrix}.
$$
Indeed if all three isolated columns differ, unequal singleton entries would leave the column isolated by the minority row constant. If two rows isolate the same column, those rows must be complementary, since two identical rows and a third isolating a different column leave at least one constant column. Choose the repeated column first and permute its two rows to get the displayed form, using a global complement if necessary. If there **is** a constant column, its full power is 5 or 7, so only the two displayed cases apply when neither occurs to the first power in $d$.

These are necessary conditions within the 17-column product model. They do not exclude the two matrices or the remaining cases with one constant column.

## A support bound after removing any one prime

Independently of the split argument, put $\delta(n)=\varphi(n)/n$. Then
$$
 \delta(p)<\frac{16}{17},\qquad
 \delta(p/Q)<\frac{33}{34}\quad
 \text{for every full prime power }Q\mid p. \tag{3}
$$
These bounds also hold for more than seven distinct prime factors. If $\delta(p)\le1/2$, both are immediate since the smallest prime is at least 5. Otherwise the [support argument](saturation.md#two-bounds-on-the-support) gives both ordinary transforms active and both exceptional transforms absent at primitive order $p$.

For each full power $Q=q^a$, consider orders $(p/Q)q^j$ for $0\le j<a$. Each must have an ordinary transform active. Indeed the active set must meet that at $p$, since otherwise reducing both orders over $q$ would kill all four transforms at the nonprincipal remaining order $p/Q$, contradicting $L\equiv2\pmod q$. In particular at most one exceptional transform can occur there. If the two different exceptional transforms appeared at different levels, the corresponding mixed pairs would be disjoint, again impossible by the same reduction. Thus **one fixed exceptional transform is missing for all $0\le j\le a$**, including primitive order. This accounts for $Q\varphi(p/Q)$ distinct nonprincipal characters.

For each exceptional word Parseval gives total nonprincipal power $p^2-d^2$, and each frequency contributes at most $L$. Together the two words contribute at most $L$ per frequency as well. Hence
$$
 2(p^2-d^2)\le L(p-1-\varphi(p)),\qquad
 p^2-d^2\le L(p-1-Q\varphi(p/Q)).
$$
After dividing by $pL$, use
$$
 \frac{1-1/k^2}{34+2/p}=\frac1{34}-\frac{2+34p/k^2}{34L},
 \qquad 2(2+34p/k^2)<34L/p
$$
since $p/k^2=8+e/k$. This proves the strict bounds (3).

One may also assign every $q$ to one missing index $i(q)$ as above. The missing characters below primitive order coming from different primes are disjoint, giving the stronger simultaneous restrictions
$$
 \delta(p)\left(1+\sum_{q:\,i(q)=i}\frac1{q-1}\right)
 <\frac{33}{34},\qquad i=1,2.
$$
Indeed the $q$ levels below primitive order account for $\varphi(p)/(q-1)$ characters. We do not require that both indices receive a prime.

### Consequences for six distinct primes

For either distribution $(2,4)$ or $(3,3)$ of the six primes between $k,d$, the smallest prime is at most **83** and the second smallest at most **157**. Otherwise one of the bounds (3) fails by the respective exact products
$$
 \prod_{q\in\{89,97,101,103,107,109\}}(1-1/q)>16/17,
 \qquad
 \prod_{q\in\{163,167,173,179,181\}}(1-1/q)>33/34.
$$

For the three-by-three case with $p$ square-free the smallest prime is at most **59**. Suppose instead all primes were at least 61. Set aside the largest prime of $k$ and the largest of $d$. They exceed 464 and 928 respectively, since $k>10^8$ and $d>8\cdot10^8$. If any of the remaining four primes exceeds 100, the density is bounded below by the product of $1-1/q$ for
$$
 q=61,67,71,101,464,928.
$$
Otherwise the set-aside primes exceed 10000 and 80000 by the same product bounds, so use
$$
 q=61,67,71,73,10000,80000.
$$
The last two entries in each list are numerical lower bounds. Both products exceed $16/17$, a contradiction.
