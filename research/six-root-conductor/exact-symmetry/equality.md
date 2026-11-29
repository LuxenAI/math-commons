# Where the six-root maximum occurs

**Candidate refinement.** Assume the upper bounds in the [six-root argument](../README.md), including the [sharp single-coset bound](README.md). Exactly five partitions of a shortest presentation into cosets of $\mu_{210}$ attain deficiency twelve. Each partition occurs at infinitely many conductors. The smallest conductor across them all is **140**. At that conductor every maximizer is $1$ or $-1$ plus a Galois conjugate of $i(\sqrt{-7}+\sqrt5)/2$. The [five-term classification](five-root.md) derives this description and gives necessary and sufficient conditions for the entire 5+1 row.

| Coset sizes | Two sums $b,y$ | Required $(D(b),D(y))$ | Least conductor | Field degree of example |
| --- | --- | --- | ---: | ---: |
| 5+1 | five terms and one term | (12,1) | 140 | 4 |
| 4+2 | four terms and two terms | (6,2) | 420 | 8 |
| 4+1+1 | four terms and the sum of the singletons | (6,2) | 924 | 20 |
| 3+3 | the two triples | (4,3), up to exchange | 420 | 8 |
| 3+1+1+1 | three terms and the sum of the singletons | (4,3) | 780 | 16 |

## Equality criterion

For each row let $F_b=Q_{c(b)}, F_y=Q_{c(y)}, I=F_b\cap F_y$, and $K_b=\mathrm{Gal}(F_b/\mathbb Q(b))$, with $K_y$ defined similarly. In addition to the two individual deficiencies in the table, **both groups must fix $I$ pointwise**. Together these conditions are necessary and sufficient for equality.

Indeed, compare any two shortest presentations of a maximizer. An irredundant block involving eleven would use all twelve terms and present six distinct $\mu_{210}$ cosets on each side. This follows from the split eleventh-root relation in [§2](../README.md#2-comparing-a-presentation-with-its-galois-images), since each side must take one of the split pair. The all-singleton type itself has ceiling ten if such a comparison occurs, and otherwise at most nine. Hence a maximizer has a non-singleton and this exception cannot occur. All other blocks stay within one coset, and the two sides have equal numbers of terms in each block by shortestness. Thus the occupied cosets, their sizes, and their sums agree across shortest presentations.

The partition bounds of [§4](../README.md#4-several-cosets-of-the-210th-roots) and the one-coset ceiling eight leave only the five rows above. An automorphism fixing $x=b+y$ permutes the coset sums preserving lengths, so fixes each aggregate $b,y$ except for a possible exchange of two triples. Such an exchange gives deficiency at most eight. Triples with different deficiencies cannot exchange. For three singleton classes, $D(y)\le3$ since every comparison of shortest presentations of $y$ has weight at most six and splits by coset. The term-field stabilizer acts faithfully as an abelian permutation group on the three roots.

In the fixed case take the compositum $F_bF_y$ and lift its automorphisms to a cyclotomic field containing all terms. The stabilizer of $x$ fixes $b$ and $y$, giving $\mathbb Q(x)=\mathbb Q(b,y)$ and $c(x)=\mathrm{lcm}(c(b),c(y))$. Its order counts pairs in $K_b\times K_y$ agreeing on $I$. Consequently
$$D(x)=\frac{D(b)D(y)}{|\mathrm{res}_I K_b\,\mathrm{res}_I K_y|}.$$
In each row the numerator must be divisible by twelve. Even for two fixed triples its maximum is sixteen, so the numerator must be twelve and the denominator one. The three elementary bounds $d(2)=2$, $d(3)=4$, $d(4)=6$ then give the factors in the table. Conversely those factors and trivial restrictions give twelve by the same formula. [Herbig, §§3–5](https://arxiv.org/html/2508.16732v1)

## Examples attaining the entries

Write $h_4=i(\zeta_6+\zeta_7+\zeta_7^2+\zeta_7^4)$ and $h_3=i(\zeta_6+\zeta_5+\zeta_5^{-1})$. Herbig proves that these have exact lengths four and three and deficiencies six and four. Use the following choices.

| Type | Value of $x$ |
| --- | --- |
| 5+1 | $1+\sum_{j\in\{5,7,45,63,125\}}\zeta_{140}^j$ |
| 4+2 | $h_4+\zeta_5+\zeta_5^{-1}$ |
| 4+1+1 | $h_4+\zeta_{11}+\zeta_{11}^{-1}$ |
| 3+3 | $h_3+\zeta_7+\zeta_7^2+\zeta_7^4$ |
| 3+1+1+1 | $h_3+\zeta_{13}+\zeta_{13}^3+\zeta_{13}^9$ |

For the first row, adding one preserves the field. The exact trace computation below gives deficiency twelve for the five-term sum. This rules out length four or smaller by Herbig. In the other rows the component conductors are coprime. A symmetry fixing their sum has conjugate differences in the intersection $\mathbb Q$, and those differences have trace zero, so the symmetry fixes both components. The three-term periods have deficiency three because their nontrivial prime-order roots are linearly independent and their exponent sets are orbits of a subgroup of order three. These periods therefore cannot have length two. The two-term real periods have deficiency two and cannot have length one.

A shortening to five terms would compare at most eleven terms in total. Mann's theorem separates its irredundant blocks by $\mu_{2310}$-coset. In each row the first component occupies $i\mu_{2310}$, disjoint from the cosets of every term of the second component. A shorter expression must therefore spend at least the individually minimal number of terms on each component. In the first row all five exponents are odd, so dividing the roots by $i$ leaves 70th roots. The same separation applies. The table classifies the displayed terms using $\mu_{210}$, in which neither 11th nor 13th roots of prime order occur. [Mann, Theorem 1](https://doi.org/10.1112/S0025579300005210)

For any odd prime $q\nmid c(x)$, a symmetry fixing $\zeta_q x$ has $\sigma x/x\in\mu_q\cap Q_{c(x)}=\{1\}$. It therefore fixes both factors. This proves $\mathbb Q(\zeta_qx)=\mathbb Q(\zeta_q,x)$, conductor $qc(x)$, and the same deficiency. Multiplication by the root gives a bijection on shortest presentations and preserves all relative cosets.

## Why the conductors are minimal

**Conductor reduction.** Every root in a shortest expression for an element of $Q_c$ lies in $Q_c$. Start from $N$ a common multiple of $c$ and all term orders. Remove one prime at a time from $N/c$. If $p^2\mid N$, projection to the constant coefficient of the relative power basis of $Q_N/Q_{N/p}$ fixes lower-field roots and sends each other root to zero. For $p$ odd with $p\parallel N$, there is a lower-field linear map on the $p$th roots sending 1 to 1, one chosen nontrivial power to $-1$, and the other powers to zero. This respects their unique relation. Choose the retained nontrivial power different from the exponent of a specified term outside the smaller field. The map fixes the element, kills that term, and sends every term to a root or zero, contradicting shortestness. A final single factor of two changes no field. This proves the assertion by descent.

**The five-term component.** Its field is contained in $Q_{c(x)}$. For its relative order $m\mid210$, restriction gives $12\mid\varphi(m)$ as in the [single-coset argument](README.md). Thus either $21\mid m$ or $35\mid m$, and the corresponding odd divisor divides $c(x)$ by conductor reduction. Below 140 the only such canonical conductors (odd or divisible by four) are 21, 35, 63, 84, 105. At 21, 35 and 105 all roots in the field already lie in $\mu_{210}$, making two cosets impossible. At 63 and 84 the only possible $m$ are 21 and 42. The projective stabilizer is the full twelve-element group of $Q_{21}$. Remove both odd phases by the rotation argument in the [structural proof](structural.md). The result transforms by a sign at each of 3 and 7. If either sign is trivial, it rotates into a field of degree at most six, contradicting deficiency twelve. Otherwise it is $t g_3g_7$ for a nonzero integer $t$, by the primitive integral bases there. The tensor of the two Legendre-symbol functionals has absolute value $12|t|$ on this element and at most one on each of the five signed 21st roots. This excludes the remaining conductors.

**The other components.** Herbig's Theorems 4 and 5 write the deficient triple and quadruple as a common rotation $\epsilon$ of the displayed sixth-root and $p$th-root pattern, for $p=5$ or 7 respectively. The twist order is divisible by four and prime to $3p$. By conductor reduction every displayed shortest term belongs to the component field $F_b$. Ratios recover $\zeta_p$, then the terms recover $\epsilon$ and $\zeta_6$. Thus $60\mid c(b)$ for the triple, and $84\mid c(b)$ for the quadruple. [Herbig, Theorem 4](https://arxiv.org/html/2508.16732v1#S4) · [Herbig, Theorem 5](https://arxiv.org/html/2508.16732v1#S5)

For both triple rows, the generator of the four-element stabilizer moves both $Q_3$ and $Q_5$, as in Herbig's proof. Thus $3,5\nmid c(y)$ by the intersection condition. The factor three in $|K_y|$ must come from an odd prime $q\equiv1\pmod3$ in $c(y)$. This forces $c(x)\ge 60\cdot7=420$. Below 780 the only such conductor divisible by 60 is 420. At 420 an order-three element can act only on the seventh roots. In the singleton row it cycles three distinct singleton terms, and their quotients would have orders dividing seven. This puts them in the same $\mu_{210}$-coset, a contradiction.

For both quadruple rows put $e=v_2(c(b))\ge2$. In $K_b$ there is a unit acting by $1+2^{e-1}$ on the 2-primary part of $\epsilon$, trivially on its odd part, by inversion at 3, and by a nonsquare at 7. These prescriptions are compatible by the Chinese remainder theorem. The two primitive sixth roots sum to one and the two seventh-root periods sum to minus one, so the parenthetical expression changes sign, as does $\epsilon$. Thus $3,7\nmid c(y)$ and $v_2(c(y))<e$ by the intersection condition. The entire 2-primary factor of $F_y$ lies in the intersection and is fixed by $K_y$. Its nonidentity element needs an odd prime other than 3 or 7 in $c(y)$. This forces $c(x)\ge84\cdot5=420$. Below $84\cdot11=924$ only the prime five to the first power is possible. For two singleton terms the involution must exchange them. Indeed a nonzero two-root sum determines its unordered pair (the unit circle and its translate meet at the two terms), and these roots generate $F_y$ by conductor reduction and minimality of the conductor. With the 2-primary factor fixed, their quotient would have order dividing five, contradicting distinct cosets. This proves the five lower bounds in the table.

The [exact arithmetic replay](examples.py) computes the conductors and degrees of all five witnesses. The lower bounds and the equality criterion above also require the proofs. Historical priority and independent-owner review remain open.
