# Eight roots in one coset

**Lemma.** If a nonzero cyclotomic integer $x$ is a sum of at most eight roots of unity in a single coset of $\mu_{330}$, then $D(x)\le36$. The same bound holds for cosets of $\mu_{210}$, $\mu_{130}$, and $\mu_{154}$.

Write $F_m=\mathbb Q(\zeta_m)$ and $D(x)=[F_{c(x)}:\mathbb Q(x)]$, where $c(x)$ is its least cyclotomic conductor. Field intersection gives $F_{c(x)}\subseteq E$ for every cyclotomic field $E$ containing $x$. If $x=\epsilon B\ne0$ with $\epsilon$ a root of unity and $B\in F_m$, set $E=F_m(\epsilon)$. Restriction embeds $\operatorname{Gal}(E/\mathbb Q(x))$ in $\operatorname{Gal}(F_m/\mathbb Q)$, since fixing $B$ and $x$ fixes $\epsilon$. Each element $h$ of its image $H$ has $hB/B$ a root of unity in $F_m$. Thus $D(x)$ divides $|H|$. We can repeat this argument with a smaller $m$ whenever multiplying $B$ by an internal root puts it in a smaller cyclotomic field, absorbing the inverse root into $\epsilon$.

## Roots, phases, and length under field reduction

For odd square-free $m$, the roots in $F_m$ are $\mu_{2m}$. Write $c_p(h)\in\mathbb F_p$ for the exponent of the $p$-component of $hB/B$, for $p\mid m$. The cocycle rule and commutativity give
$$
(h_0-1)c_p(h)=(h-1)c_p(h_0)\pmod p,
$$
using residue actions at $p$. When some $h_0\in H$ acts nontrivially there, multiplying $B$ by $\zeta_p^{-c_p(h_0)/(h_0-1)}$ cancels that component for all of $H$. Rotations at different primes can be made together. If $H$ projects trivially at $p$, the remaining $p$-component is a homomorphism. The sign component is always a character.

A field drop preserves the short-expression bound used below. For $p\mid m$, choose the $F_{m/p}$-linear map $F_m\to F_{m/p}$ that takes $1$ to $1$, $\zeta_p$ to $-1$, and the other nontrivial $p$-powers to zero. It exists since the one relation among the $p$ powers over $F_{m/p}$ is their sum. It fixes $F_{m/p}$ and sends every signed $m$-th root to a signed $(m/p)$-th root or zero. If $B\in F_d$ for $d\mid m$, apply these maps successively for primes dividing $m/d$ to any short expression. Whenever an internal rotation is used first, rotate its expression before applying the maps. In particular, sums initially written with signed $105$th, $165$th, or $1155$th roots keep their term bound upon descent to any such divisor field containing their value.

For an odd prime $p$, set $A_p=\operatorname{Gal}(F_p/\mathbb Q)$, let $\chi_p$ be its quadratic character, and put
$$
g_p=\sum_{j=1}^{p-1}\chi_p(j)\zeta_p^j.
$$
The nontrivial powers are an integral basis permuted regularly by $A_p$, so a simultaneous sign eigenvector for all the pure factors of $\operatorname{Gal}(F_m/\mathbb Q)=\prod_{p\mid m} A_p$ has the following alternatives. If one pure factor acts trivially, the vector belongs to $F_{m/p}$. If every factor acts by the nontrivial sign character, the vector equals $t\prod_{p\mid m}g_p$. Indeed the products of the nontrivial powers are a rational basis by coprimality and the cyclotomic degree formula. They also span $\mathbb Z[\zeta_m]$ over $\mathbb Z$, since the all-ones relation replaces the trivial power in each tensor factor. All their coefficients in that product of Gauss sums are $\pm1$, so integrality of the vector gives $t\in\mathbb Z$. The rational functional $f_p(\zeta_p^j)=\chi_p(j)$, with $\chi_p(0)=0$, respects the all-ones relation. Its tensor product has absolute value at most one on each signed root and takes the value $\varphi(m)t$ on $t\prod g_p$.

In particular, for $m=35,55,65,77,105$, if the image $H$ equals the full group, rotate away all odd phases, leaving only signs. Either a prime drops, allowing us to repeat the twist argument in a field of degree at most 24, or the expression has at least $\varphi(m)$ terms. For $m=35$ the degree itself is already 24. For $m=55,65,77,105$, the degrees are respectively $40,48,60,48$, and every proper subgroup has order at most 30. These observations settle the stated cases $\mu_{130},\mu_{154},\mu_{210}$ and give the $\mu_{110}$ case needed below.

## The field of 165th roots

Write $x=\epsilon B$ with $B$ a sum of at most eight signed $165$th roots. Suppose $D(x)>36$. The image $H\le A_3\times A_5\times A_{11}$ has order 40 or 80. It contains the pure subgroup $K$ of order five at 11, and it projects nontrivially at 5 and 11. Remove the corresponding phases. If the projection at 3 is nontrivial, remove its phase as well. Otherwise its residual homomorphism into $\mu_3$ vanishes on $K$ by coprimality. The sign character also vanishes on $K$. Thus $K$ fixes the rotated $B$, and $hB/B\in\mu_{30}$ for every $h\in H$.

Group the given expression as $B=\sum_{j=0}^{10}C_j\zeta_{11}^j$, $C_j\in F_{15}$. The difference between the coefficient array and its permutation by any $k\in K$ is constant across all slots, since the only relation over $F_{15}$ is the all-ones vector. This constant is zero in slot 0. Thus the $C_j$ are constant on each of the two five-element orbits on nonzero indices. If neither orbit has nonzero coefficient then $B\in F_{15}$, giving $D(x)\le8$. Two nonzero orbits would cost at least ten terms. With exactly one, its common coefficient $A$ is a signed $15$th root, since at least one of the five slots must be a singleton. The coefficient at zero uses at most three terms. Therefore, after rotating by $A^{-1}$, we have
$$
B'=P+C,\qquad C\in F_{15}\text{ a sum of at most three signed }15\text{th roots},
$$
where $P$ is the sum of the five $11$th powers in the occupied orbit. Its other conjugate is $-1-P$. They are distinct by linear independence of the ten nontrivial $11$th powers. Also $1,P$ are linearly independent over $F_{15}$ by $F_{15}\cap F_{11}=\mathbb Q$.

The residual phases of $B'$ still belong to $\mu_{30}$, since $A\in\mu_{30}$. Comparing the $P$ and constant coefficients in $hB'=(hB'/B')B'$ gives $hC=C$ for $\chi_{11}(h)=1$ and $hC=1-C$ for $\chi_{11}(h)=-1$. The algebraic integer $C$ is different from $1/2$. Thus no element of $H$ acting trivially on $F_{15}$ can interchange the two periods. The kernel of restriction from $H$ to $\operatorname{Gal}(F_{15}/\mathbb Q)$ is exactly $K$. Consequently $|H|=40$, its projection onto this eight-element group is surjective, and $\chi_{11}|_H$ descends to a character of it. Such a character is $\prod_{p\in S}\chi_p$ for $S\subseteq\{3,5\}$.

It follows that $2C-1$ transforms by this character under the full group on $F_{15}$. For $S=\varnothing,\{3\},\{5\}$, the element $C$ lies in $\mathbb Q,F_3,F_5$, respectively, by fixed fields. Thus $B'$ lies in $F_{11}, F_{33}, F_{55}$, respectively. The first two field degrees are 10 and 20. The field $F_{55}$ is handled by the two-prime argument above, with an expression of at most eight signed $55$th roots from the field-reduction maps (apply the $p=3$ map to the expression for $B'$).

In the remaining case $2C-1=tg_3g_5$, $t\in\mathbb Q$, by the rational basis argument. The quadratic Gauss sum identity gives $(g_3g_5)^2=-15$. Since $C$ is integral, the ring of integers $\mathbb Z[(1+\sqrt{-15})/2]$ gives $t$ an odd integer. But $(f_3\otimes f_5)(C)=4t$ since the functional kills $1$. Its absolute value is at most three on $C$'s three-term expression. This contradiction finishes the proof.
