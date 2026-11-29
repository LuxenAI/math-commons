# Ten signed roots at level 1155, with any common rotation

**Lemma.** Suppose $x=\epsilon B\ne0$, where $\epsilon$ is any root of unity and $B$ is a sum of at most ten signed $1155$th roots. Then $[F_{c(x)}:\mathbb Q(x)]\le72$, where $F_n=\mathbb Q(\zeta_n)$ and $c(x)$ is its least cyclotomic conductor. The expression need not be shortest.

## The group and its phases

Put $m=1155=3\cdot5\cdot7\cdot11$, $E=F_m(\epsilon)$ and $A_p=\mathrm{Gal}(F_p/\mathbb Q)$. The restriction of $\mathrm{Gal}(E/\mathbb Q(x))$ to $F_m$ is injective, since fixing $B$ and $x$ fixes $\epsilon$. Denote its image by $H\le G=A_3\times A_5\times A_7\times A_{11}$. The intrinsic conductor field lies in $E$ by cyclotomic intersection, so
$$
D(x)=|H|/[E:F_{c(x)}].
$$
Assume $D(x)>72$. The possibilities for $|H|$ dividing $480$ are $80,96,120,160,240,480$.

For $h\in H$ the ratio $hB/B$ is a root of unity in $F_m$. After one internal rotation of $B$, all its $p$-components with nontrivial $H$-projection at $p$ vanish. Indeed if $c_p(h)$ is the phase exponent, commutativity gives $(a(h_0)-1)c_p(h)=(a(h)-1)c_p(h_0)$, with $a(h)$ the multiplier modulo $p$. Rotate by the power $-c_p(h_0)/(a(h_0)-1)$ of $\zeta_p$ for any $a(h_0)\ne1$. At a prime with trivial projection, the remaining phase is a homomorphism. Absorb the inverse rotation into $\epsilon$ each time.

If $B$ then lies in $F_{m/q}$, $H$ projects nontrivially at $q$, and the $q$-phase vanishes, the order of the new $\epsilon$ is prime to $q$. Indeed each lift fixes the $q$-part of $\epsilon$ since its phase there is trivial. A nontrivial $q$-part would force every lift to fix $F_q$. Thus $F_{c(x)}\subseteq F_{m/q}(\epsilon)$ and $[E:F_{c(x)}]\ge q-1$ by coprimality. We will use the bound $D(x)\le |H|/(q-1)$ in this situation.

Write $g_p=\sum_{a=1}^{p-1}\chi_p(a)\zeta_p^a$ for the quadratic Gauss sum and let $f_p(\zeta_p^a)=\chi_p(a)$ with $f_p(1)=0$. If a product of pure groups $A_p$ acts by its nontrivial signs on an integral vector, that vector is $\prod g_p$ times an algebraic integer in the complementary cyclotomic field. This follows coefficient by coefficient in the tensor integral basis of nontrivial prime powers. Applying the tensor product of the $f_p$ multiplies the complementary coefficient by $\prod(p-1)$. Each signed root contributes zero or a root of unity after this operation. These rules, and the field-reduction maps preserving a signed-root length bound, are proved in the [eight-root note](../eight-root/one-coset.md#roots-phases-and-length-under-field-reduction).

We will also use $D(x)\le72$ whenever $B$ rotates into $F_{165}$. Project a short expression to a sum of at most ten signed $165$th roots by the field-reduction maps. The new ambient group has order 80. A group above 72 would have to be the full group. After removal of phases, either a prime drops, leaving a supporting field of degree at most 40, or the tensor test requires at least 80 terms. A rotation into $F_{105}$ gives the simpler bound 48.

## Two exceptional projections

If $5\nmid|H|$, then $|H|=96$ and $H=A_3\times A_5\times A_7\times\{\pm1\}_{11}$, the unique subgroup containing only the 2- and 3-parts of $G$ with that order. All odd phases vanish. If any pure $A_q$ for $q=3,5,7$ has trivial sign, the field-drop bound gives $D(x)\le48$. Otherwise $B=g_3g_5g_7 U$, with $U$ integral in $F_{11}$. The tensor test gives $48|\sigma U|\le10$ for every embedding $\sigma$ of $F_{11}$. The norm of a nonzero algebraic integer cannot have absolute value below one.

Suppose $5\mid|H|$ but the projection at 5 is trivial. Because the kernel of projection has order 120 and $H$ is larger than 72, $H=A_3\times A_7\times A_{11}$. The residual fifth-root phase is a homomorphism, trivial on the pure groups $A_3$ and $A_7$ of orders two and six. A trivial sign on either again drops that factor and gives $D(x)\le60$. With both signs nontrivial, $B=g_3g_7U$ and $12|\sigma U|\le10$ for every embedding of the complementary field $F_{55}$, the same contradiction.

## Five-element orbits at 11

In every remaining case the unique subgroup $K$ of order five in $G$ lies in $H$ and is supported at 11. The projections at 5 and 11 are nontrivial (the kernel at 11 has order 48), so their phases are gone. The sign and the remaining phases, if present, are trivial on $K$, since they have orders prime to five and $K$ fixes the corresponding roots. Hence $K$ fixes $B$.

Write $B=\sum_{j=0}^{10}C_j\zeta_{11}^j$, with coefficients in $F_{105}$. The only relation among the powers over $F_{105}$ is their sum, so $K$ permutes the coefficients with zero discrepancy: the discrepancy would be constant in all slots and is zero at slot 0. The ten nonzero slots form two orbits of five. Let $P,Q$ be their period sums; $P+Q=-1$, and $P,Q$ are linearly independent over $F_{105}$ by the tensor basis. Ignore slots whose coefficient vanishes.

* If both orbits vanish, $B\in F_{105}$.
* If both occur, each of their ten slots is a singleton. An internal rotation in $F_{105}$ gives $B'=P+rQ$, with $r$ a root in $F_{105}$. Its phases remain in $F_{105}$. If $r=1$, $B'=-1$. Otherwise coefficient comparison shows that $h(r)=r$ for $hP=P$, and $h(r)=r^{-1}$ when $hP=Q$. In $F_{11}(r,\epsilon')$ the stabilizer injects on restriction to $F_{11}(r)$, and every element lifts to $E$. Its action on $r$ is determined by its action at 11, hence its size is at most 10.
* Suppose one orbit occurs and none of its five slots is a singleton. All ten terms are then used, with two in each slot and none at zero. The common coefficient is a sum of two roots. After internal rotation $B'=(1+r)P$, $r$ a root in $F_{105}$, $1+r\ne0$. Phases lie in $F_{105}$. Swapping $P,Q$ would give $Q/P\in F_{105}$, contradicting their linear independence. Thus $P$ is fixed, and $|1+h(r)|=|1+r|$ gives $h(r)=r^{\pm1}$. Restriction to $F_{11}(r)$ as above gives at most $5\cdot2=10$ choices.
* Otherwise the occupied orbit has a singleton, so its common coefficient is a root in $F_{105}$. Divide by it and write $B'=P+C$, with $C$ a sum of at most five signed $105$th roots (zero terms are allowed). For $h\in H$ all phases of $B'$ lie in $F_{105}$. Comparing $1,P$ coefficients gives phase $+1$ and $hC=C$ if $hP=P$, and phase $-1$ and $hC=1-C$ if $hP=Q$. Since $C$ is integral, $C\ne1/2$. It follows that the kernel of $H\to\mathrm{Gal}(F_{105}/\mathbb Q)$ is exactly $K$. The sign descends to a character $\theta$ of the image $J$, and $T=2C-1$ transforms by $\theta$.

Here $|J|=|H|/5>14$ and divides $48$, so it is $16,24$ or $48$.

## The three possibilities for the tail

**Order 48.** $J=A_3\times A_5\times A_7$. If $S$ is the set of pure factors on which $\theta$ is nontrivial, then $T=t\prod_{p\in S} g_p$ with $t$ an integer. For $S\ne\varnothing$, it is nonzero and
$$
|t|\prod_{p\in S}(p-1)\le 2\ell(C)\le10
$$
by the tensor test applied to $2C-1$. Thus $S$ is empty, a singleton, or $\{3,5\}$. The normalized $P+C$ lies in a field of degree at most 60, or in $F_{165}$, already handled.

**Order 16.** Here $J=A_3\times A_5\times\{\pm1\}_7$. If $\theta$ is trivial on $A_3$ or $A_5$, that factor fixes $C$, and the field-drop bound after the $P+C$ normalization gives $D(x)\le80/2$. Otherwise $T=g_3g_5 U$ for $U\in\mathbb Z[\zeta_7]$. In the integral tensor basis at 3 and 5, $1$ has all coefficients $+1$ and $g_3g_5$ has coefficients $\pm1$. Thus $U\equiv1\pmod{2\mathbb Z[\zeta_7]}$. Applying $f_3\otimes f_5$ to $2C-1$ gives $8|\sigma U|\le10$ for every embedding of $F_7$. Since $(U^2-1)/4$ is integral and every conjugate has absolute value at most $((5/4)^2+1)/4<1$, its norm forces $U=\pm1$. Then $P+C\in F_{165}$.

**Order 24.** The pure subgroup of order three at 7 belongs to $J$. Its odd order forces it to fix $C$. In the seven-column expansion of $C$ over $F_{15}$ the discrepancy again vanishes at slot 0, so the two three-element orbits have constant coefficients. Both cannot be nonzero with five terms. If neither is nonzero then $P+C\in F_{165}$. Otherwise at least one of the three occupied slots is a singleton, so
$$
 C=A P_7+C_0,
$$
where $A$ is a signed $15$th root, $P_7$ is one of the two three-element periods at seven, and $C_0$ uses at most two signed $15$th roots. Set $G_7=2P_7+1$, which changes sign by the quadratic character $\eta_7$. In the $F_{15}$-independent directions $1,G_7$ one has
$$
 T=A G_7+R,\qquad R=2C_0-1-A.
$$
Comparing coefficients shows $hA/A=\theta(h)\eta_7(h)$. The left side is an odd-order root, so $A$ is fixed by $J$, $\theta=\eta_7|_J$, and $R$ transforms by that sign.

The kernel of $J\to A_3\times A_5$ is a subgroup of $A_7$ containing its order-three subgroup. If it has order six, some element in it changes the sign of $G_7$ and fixes $R\in F_{15}$, so $R=0$. Now $A=2C_0-1\equiv1\pmod 2$. A signed odd-order root with this congruence is $\pm1$: its odd part reduces to 1 at a prime above 2, where reduction is injective on odd-order roots (if a nontrivial odd-order root of order $b$ reduced to 1, $1+z+\cdots+z^{b-1}=0$ would reduce to $1=0$). Hence $P+C\in F_{77}$, of degree 60.

If the kernel has order three, $J$ projects onto $A_3\times A_5$, hence $A=\pm1$. The sign $\eta_7|_J$ descends to a character of the full group on $F_{15}$. Put $U=R/2=C_0-(1+A)/2$, integral in $F_{15}$. If this character is nontrivial on both factors, $U=tg_3g_5$ for integral $t$, and $8|t|=|(f_3\otimes f_5)(C_0)|\le2$, so $U=0$. Otherwise the trivial pure factor fixes $U$. In either case $P+C$ omits 3 or 5; its phases are signs and the projection at each of those primes is nontrivial. The field-drop bound gives $D(x)\le120/2=60$. This exhausts the cases.
