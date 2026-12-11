# Directional bounds when the largest primes separate

<!-- digest -->
In the square-free three-by-three case let $q<r<s<t<u<v$ and $M=qrs$. The two largest primes lie on opposite sides. If $t$ divides $k$, the largest row prime $X$ satisfies $8X<17M$. If $t$ divides $d$, the largest column prime $Y$ satisfies $Y<34M$. These are optional necessary tests. They do not require a scan of the unknown primes.
<!-- /digest -->

## Setup

Use the [assignment matrix](k-many.md#assignments-and-notation) for a further 17-column product, with $p=kd$ square-free and each side supported on three primes. Write $d=8k+e$, $e=\pm1$, $k>10^8$, $L=34kd+2$. Thus
$$
 \frac{L}{d^2}=\frac{17}{4}-\frac{17e}{4d}+\frac{2}{d^2}<4.3.
$$
Let $X$ be the largest prime of $k$ and $Y$ the largest of $d$. By [the same-side exclusion](k-same.md) we have $\{X,Y\}=\{u,v\}$. In particular $X>t>s$ and $Y>t>s$.

At a mixed row-column order the active transforms are one ordinary $A_i$ and the opposite exceptional $G_j$. A row **isolates** the column with the entry opposite to its other two entries. Every row has such a column because the [split is nontrivial](projection.md#infinite-exclusions). When two mixed orders have complementary assignments, their common three-prime extension must have either both ordinary transforms or both exceptional transforms active. Indeed an active set must meet both neighboring sets and cannot contain $A_i,G_i$ together. We use [neighbor reduction and divisibility](composite.md#two-tools-for-neighboring-orders) throughout.

## A dual linear bound

Write $k=aX$ and suppose $X$ isolates $V$ among the columns $V,R,Z$ of $d$. Put $P=RZ$. If $VR$ and $VZ$ each have both ordinary transforms active, then
$$
 X+1\le \frac{L}{P^2 V},\qquad P<34a. \tag{1}
$$
For each $D\in\{R,Z\}$, the opposite neighbors $XV,XD$ and the ordinary neighbor $VD$ force both ordinary transforms at $XVD$. Let $G$ be the exceptional transform active at $XV$. It vanishes at $XR,XZ$ and at $XVR,XVZ$. Hence $P\mid G$ at pure $X$ and at $XV$. At pure $V$ the transform is zero, and its principal value is $\pm d$.

Fold this exceptional word to $XV$ positions and divide by $P$. Fourier inversion and $\gcd(XV,P)=1$ give integral Eisenstein entries. Before division every entry sums $p/(XV)$ cube roots, a number coprime to three, so none vanishes. The divided principal power is $V^2$. Pure $V$ contributes nothing, leaving at most $V(X-1)$ other characters. Parseval gives
$$
 (XV)^2\le V^2+V(X-1)L/P^2.
$$
This proves the first bound. Its right side after division is $34aX/P+2/(P^2 V)$, strictly below $X+1$ if $P\ge34a$.

For an explicit sufficient condition, let $C_D$ be the product of row primes where columns $V,D$ agree. Since $X$ disagrees, $C_D\mid a$. By the [column-pair test](k-many.md#a-pair-of-columns-at-individual-exponent-levels), it suffices that
$$
 VR\ge21.001 C_R^2,\qquad VZ\ge21.001 C_Z^2. \tag{2}
$$
One can use $a$ in place of both $C_D$. If the only row differing from the other two in column $V$ is $X$ and neither other column is constant, one can instead use the larger of the two prime factors of $a$. Indeed agreement at both remaining rows would make $D$ constant.

## When $t$ is a row prime

Write $k=btX$, $d=cY$, where $c$ is the product of two small column primes and $bc=M$. We prove
$$
 \boxed{8X<17M}. \tag{3}
$$

If rows $t,X$ agree at $Y$, one ordinary transform at pure $Y$ has divisor divisible by $tX$ from its absences on both mixed orders. The [ordinary projection bound](cofactor.md#why-a-fixed-cofactor-leaves-a-finite-problem) gives $Y<18b^2$. Explicitly the divided projection has sum of modulus $2b$, hence $Y^2\le4b^2+(Y-1)L/(16t^2X^2)<(4+18(Y-1))b^2$, which implies this bound. Then
$$
 8X=\frac{cY-e}{bt}<\frac{18b^2c+1}{bt}<17bc
$$
since $t\ge5$ and $b,c>1$.

Suppose the assignments at $Y$ differ. If $tX$ has both exceptional transforms active, then so does $tXY$ by the opposite neighbors $tY,XY$. Choose the ordinary transform absent at $XY$. In the fold to $tXY$ it vanishes at all orders with a nontrivial $X$ coordinate, namely $X,tX,XY,tXY$. Each folded entry is nonzero since $3\nmid M$. The remaining $tY$ characters have power at most $L/16$ each, including the principal character since $4k^2<L/16$. Thus
$$
 (tXY)^2\le tY L/16,
 \qquad 8X\le 17M+1/(tY).
$$
As $8X$ is even and $17M$ odd, this gives $8X<17M$.

It remains to consider a missing exceptional transform $G_j$ at $tX$. Let $H$ be the product of the columns where the rows $t,X$ agree. The [dual row-pair test](k-many.md#the-dual-test-for-row-powers) gives $tX<5.3 H^2$. If $H\ne c$ then $H\le s$, so $X<5.3s<17M/8$, using $qr\ge35$.

Otherwise the two rows differ only at $Y$. Their two common entries in the smaller columns must be opposite, or one of the rows would be constant. On exactly one of $tY,XY$, the transform $G_j$ is absent. Denote that row by $S$, the other by $T$. On row $S$ the transform $G_j$ is absent at one additional column $Z\mid c$. Write $R=c/Z$. By the [pure exceptional projection](projection.md#consequences) at $S$,
$$
 |G_j(S)|^2=3(YZ)^2 x,\quad x\in\mathbb Z_{>0},\qquad
 S\mid3x-R^2,\quad 3x<4.3R^2.
$$
The last bound uses positivity of the other exceptional power. The missing transform at $ST=tX$ implies divisibility of $G_j(S)$ by $T$, whence $T^2\mid x$ by coprimality. Therefore $T<1.2R$ since $4.3/3<1.2^2$. If $T=X$ then $X<1.2R\le1.2s<17M/8$, as required in (3). Otherwise $T=t>R$ implies $x=t^2$, since $x<(4.3/3)R^2<2t^2$. We next exclude this equality.

### The minimum-power case cannot occur

Fold the exceptional word of $G_j$ to $X$ positions and divide by $YZ$, as in the [integral projection](projection.md#one-choice-for-every-mixed-block). Call the resulting Eisenstein vector $w$. Its sum is $\pm R$ and all its nonprincipal powers are $3t^2$ by the constancy at pure $X$. All entries have the same residue modulo $1-\omega$. Also every difference $w_i-w_j$ is divisible by $t$. Indeed every nonprincipal transform is divisible by $t$ by absence at $tX$ and $\gcd(t,YZ)=1$. Inverting the transform cancels the principal term in a difference, and $X$ is a unit modulo $t$. Thus differences are divisible by $t(1-\omega)$ in the Eisenstein integers.

By Parseval,
$$
 \sum_{i<j}|w_i-w_j|^2
 =X\sum_i|w_i|^2-\left|\sum_i w_i\right|^2=3t^2(X-1).
$$
Each unequal pair costs at least $3t^2$. A nonconstant list of length $X$ has at least $X-1$ unequal pairs, with equality only for one outlier. In fact a value occurring $h$ times already gives $h(X-h)\ge X-1$ unequal pairs, and equality leaves all other entries equal. The outlier therefore differs from the common value by $t(1-\omega)\eta$ for an Eisenstein unit $\eta$. Taking the sum gives
$$
 \pm R\equiv t(1-\omega)\eta\pmod{X\mathbb Z[\omega]}.
$$
The coefficient of $\omega$ on the right in the basis $1,\omega$ is $\pm t$ or $\pm2t$, since $\eta\in\{\pm1,\pm\omega,\pm\omega^2\}$. The coefficient on the left is zero. This contradicts the distinct odd primes $t,X$ and proves (3).

## When $t$ is a column prime

Write $k=aX$, $d=CtY$ with $aC=M$ and $C\le s$. The three choices of isolated column on row $X$ give the following tests.

| Isolated column | Necessary conditions |
|---|---|
| $C$ | $X<3.3 C^2$ |
| $t$ | $X<3.3 t^2$ and either $CY<34a$ or $tC<21.001a^2$ |
| $Y$ | $X<3.3 (Ct)^2$ and either $Ct<34a$ or $YC<21.001a^2$ |

The first bound in each row is the [single-projection inequality](alternate.md#a-collective-bound-for-each-split), applied to the indicated side or its complement. The alternatives use (1) and (2), since $C$ is the smaller of the other two columns in the last two rows. The bounds can be used without deciding a priori which row of the table applies.

### A directional cutoff without knowing the assignment

In fact the column case always satisfies
$$
 \boxed{Y<34M}. \tag{4}
$$

Suppose $Y\ge34M=34aC$. Then $8aX=CtY-e\ge34aC^2t-1$ implies $X>4C^2t$, since $2aC^2t>1$. Denote the exceptional transform missing at $XY$ by $G$. If $G$ also vanishes at $tXY$, then $Y$ divides its values at pure $X$ and at $tX$. Its value at pure $t$ is zero because $t$ is a column prime. Its principal value $\pm d$ is divisible by $Y$ as well.

Fold this word to $tX$ positions and divide by $Y$. As for (1) the entries are nonzero Eisenstein integers. The principal power is $C^2t^2$, and only $t(X-1)$ other characters can contribute. This gives
$$
 tY^2(X^2-C^2)\le (X-1)L
 \le (X-1)(tXY^2+2),
$$
where the last inequality uses $Y\ge34aC$. Hence $tY^2(X-C^2)\le 2(X-1)$, impossible since $X-C^2>X/2$ and $tY^2>4$.

Thus $G$ returns at $tXY$. That order must meet the active pair at $XY$, so it has both exceptional transforms active. The assignments at $Xt,XY$ must be opposite. Indeed if they agreed then $X$ would isolate $C$, giving $X<3.3 C^2$ by the table, contrary to $X>4 C^2t$.

Let $A_i$ be the ordinary transform active at $XY$, hence absent at $Xt$. It must be active at $tY$ as well. Otherwise the nonzero ordinary transform $A_i$ at pure $t$ would be divisible by $XY$ by reducing from $Xt$ and $tY$. Every conjugate has squared modulus at most $L/16<18a^2 X^2$, so the norm of the nonzero integral quotient forces $Y^2<18a^2$, impossible for $Y\ge34aC$.

The other ordinary transform is now absent at all three orders $XY,tY,tXY$. In the fold to $n=tXY=p/M$, it can contribute only at characters trivial on $Y$ or characters supported on $Y$ alone. Their fraction is at most $1/Y+1/(tX)$. Since $a$ is a product of two primes below $t$, we have $tX>4 C^2 t^2>4CM$. Consequently
$$
 \frac{16}{35M}
 <\frac{16}{(34+2/p)M}
 \le \frac1Y+\frac1{tX}
 <\frac1{34M}+\frac1{4CM},
$$
a contradiction since $C\ge5$. Here the middle inequality follows by Parseval since all $n$ folded entries are nonzero and the power cap $L/16$ applies even at the principal character ($4k^2<L/16$). The first inequality uses $34+2/p<35$. This proves (4) independently of the column-pair tests.
