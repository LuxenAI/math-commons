**Review verdict: pass for the class count and the deduction from the signed-filter census.** The checks below recover **461,151,277** monomial equivalence classes and **17** distinct classes containing weight-12 words. Each of these 17 codes contains exactly **212** such words. The exhaustion below weight 12 uses the exhaustive inputs in the [filter census](short-filters53.md).

## Target and fixed-coordinate checks

The reviewed [classification at its original commit](https://github.com/LuxenAI/math-commons/blob/2828b94d/v2/research/targets/ternary-legendre/extension/codes108.md) has SHA-256 `30e0302266700cc4a1410f7595033df08977a4e7713b204883bb5b3d76132e07` and its [checker](codes108.py) has SHA-256 `7cbe6c26447aba168a70e1838d7d2958e954596d65313346d66a36f8da555873`. The target is all Euclidean self-dual ternary codes on 108 coordinates with an order-53 **monomial** automorphism, up to full monomial equivalence. No assumption on minimum distance is needed to normalize the code.

Signs around each 53-cycle have product $+1$, and signs on fixed positions must be $+1$. Thus diagonal conjugation makes the order-53 element a genuine permutation. The nontrivial irreducible summand of one 53-cycle has dimension 52 over $\mathbb F_3$ and dimension one over $K=\mathbb F_{3^{52}}$. A self-dual constituent on that single summand would have dimension 26 over $\mathbb F_3$, impossible for a $K$-linear space. Averaging over the cyclic group splits off the constants orthogonally, so the two-cycle conclusion also holds when the automorphism has many fixed points in the initially proposed cycle type.

On the two cycles and the two fixed positions the fixed constituent has quadratic form $-a^2-b^2+c^2+d^2$, in coordinates given by the two sums and the two isolated entries. Projection onto either pair is injective on a totally isotropic subspace since $x^2+y^2=0$ forces $x=y=0$ in $\mathbb F_3$. Its dimension is two, hence it is the graph of an orthogonal transformation. All such transformations are signed permutations, since a norm-one vector has exactly one nonzero entry. Each of the eight graphs occurs for each primitive slope.

## Full equivalence and the orbit count

Here is a second Sylow argument. A 53-subgroup of the signed permutation group injects into $S_{108}$. A subgroup of order $53^2$ would map onto an ambient Sylow subgroup, conjugate to two independent disjoint 53-cycles. One of its order-53 elements would then project to a single 53-cycle, contradicting the one-cycle exclusion just proved. Thus any two order-53 subgroups of the same code automorphism group are conjugate in that group. This justifies comparing slopes by the normalizer even for codes having other large automorphism subgroups.

A normalizing monomial transformation gives a common decimation on the two long cycles, separate translations and separate constant signs, with a possible exchange. Its action on fixed coordinates can retain the two chosen sum coordinates. Swapping blocks inverts the slope, already accounted for by $r^{-1}=-\bar r$. All generators of the stated scope preserve code equivalence.

An independent orbit count avoids selecting a quadratic-character base slope. Write $q=3^{26}$ and choose a generator $\eta$ of the subgroup of $K^\times$ of order $2(q+1)$. The norm of $\eta$ is $-1$, so the admissible slopes are exactly its odd powers. Multiplying by $\pm z^t$ identifies exponents differing by a multiple of $2L$, where $L=(q+1)/106=23{,}979{,}866{,}305$. Since $L$ is odd, the odd residues modulo $2L$ correspond bijectively to all residues modulo $L$. Frobenius acts by multiplication by 3. For $d=1,2,4,13,26,52$, the numbers fixed by its $d$th power are $\gcd(L,3^d-1)$, respectively $1,1,5,1,1,L$. Subtracting the proper-divisor counts gives one orbit of length 1, one of length 4 and 461,151,275 of length 52.

## Independent check on the weight-12 exceptions

For a word with combined cyclic weight $u$, let $H=AA^*+BB^*$ in the ternary cyclic ring. If $A(z)=rB(z)$, then $H(z)=0$, so $H=u(1+Z+\cdots+Z^{52})$ from its constant coefficient. At $u=12$, evaluation at 1 forces $A(1)=B(1)=0$; these words retain weight 12 after adjoining the fixed coordinates. The remaining case $A(z)=B(z)=0$ consists solely of constant lists, with positive extended weight at least 54.

The supplied pair and norm receipts passed the filter checker and reproduced 17 boundary rows. The boundary JSON has SHA-256 `244ccdcd50d2991b918da9ed02c40d55ea19d2e27a4c08b5b84f92158a53ba26`. Literal signed counts on these rows give zero combined correlation at every lag modulo three. I checked the slope partition a second way, using only addition and multiplication of sparse polynomials. For each $i\le j$ and $1\le k\le52$, compare
\[
       A_i\,\sigma_k(B_j)\quad\text{and}\quad B_i\,\sigma_k(A_j)
\]
up to sign and cyclic translation. Compute coefficients modulo three by direct cyclic convolution on 53 positions and take the lexicographically least of the 106 signed rotations. Equality in the primitive field is equivalent to equality of these normalized coefficient lists, since the products have zero augmentation and $\Phi_{53}(1)\ne0$. Every one of the 136 off-diagonal pairs gave zero matches. For each diagonal pair only $k=1$ matched. Thus all 17 primitive slope orbits are distinct and of size $106\cdot52=5{,}512$.

To check the incidence multipliers independently, normalize each signed support by taking each nonzero entry in turn to position zero with sign $+1$, then retain its least signed list. For every pair, exactly one of the 52 common dilations and two possible block orders preserves both normalized supports. No nontrivial signed shift fixes a sparse nonzero filter at prime length. Each of the 17 input pairs therefore has a labeled orbit of size $2\cdot4\cdot53^2\cdot52=1{,}168{,}544$. Every incidence in one orbit determines a unique slope, and the map to its slope orbit has equal fibers. This gives 212 words in each code and an independent total of $19{,}865{,}248$ weight-12 incidences across all normalized slopes.

## An all-weight congruence

Write $S$ for simultaneous shift and $J(A,B,a,b)=(B^*,-A^*,b,-a)$ in sum-normalized coordinates. This signed reversal preserves $C_r$ by $-1/\bar r=r$. Thus $J^2=-I$ and $JSJ^{-1}=S^{-1}$. The resulting group has order 212 and unique involution $-I$. Indeed, each $S^jJ^{\pm1}$ squares to $-I$, while the unique involution in $\langle S,-I\rangle$ is $-I$. A nonzero word outside $\operatorname{Fix}(S)$ has trivial stabilizer: an even stabilizer would contain $-I$, and a nontrivial odd stabilizer would contain $S$. The fixed constituent has four words of weight 54 and four of weight 108. Consequently every code in the family has ordinary weight enumerator
\[
          W_C(y)\equiv 1+4y^{54}+4y^{108}\pmod{212}.
\]
The signed reversal on two pure circulant blocks already occurs in Alahmadi, Özdemir and Solé, Theorem 3. Their hypotheses concern odd-dimensional pure double circulants. Here $J$ acts also on the two fixed coordinates, which account for the terms surviving reduction. [On self-dual double circulant codes](https://arxiv.org/pdf/1603.00762#page=4)

## Full automorphism groups at distance 12

**Each of the 17 distance-12 codes has full monomial automorphism group $\langle S,J\rangle$ of order 212.** In a minimum support, two distinct lines of codewords would give a nonzero linear combination vanishing at a chosen nonzero coordinate, contrary to minimality. Thus the 212 words give exactly 106 supports. They are one orbit of $\langle S,J\rangle$ by the free-action argument above. The two isolated positions are precisely the coordinates omitted by all minimum supports.

Take the 106 moving positions and these 106 supports as the two parts of a bipartite incidence graph. The coordinate group on the moving positions has a transitive subgroup of order 106 generated by the simultaneous shift and exchanging the blocks with reversal. To bound it from above, fix the first point and refine vertex colors by the colors of their neighbors. Each coordinate automorphism fixing the first point must preserve every color at every stage. In each of the 17 graphs all 106 point colors become distinct. Therefore the permutation action on the moving points has a trivial point stabilizer.

The incidence graph is connected in each case. A monomial automorphism acting trivially on the moving points can only multiply each minimum word by its own overall sign, so its coordinate signs are constant across each support. Connectedness forces one common sign on the moving points. The two freely varying sums then determine the signs and permutation at the remaining positions. The kernel is exactly $\{I,-I\}$, proving the claim.

The following standalone check takes the JSON exported by the [filter checker](short-filters53.py). Its two support families come from $S^j$ and $S^jJ$.

~~~python
import json
import sys

with open(sys.argv[1]) as stream:
    rows = json.load(stream)
assert len(rows) == 17
for row in rows:
    a, b = ([j for j, v in enumerate(row[key]) if v] for key in ("A", "B"))
    pairs = [(a, b), ([-j for j in b], [-j for j in a])]
    blocks = [tuple(sorted([(j+t) % 53 for j in x] +
                           [53 + (j+t) % 53 for j in y]))
              for x, y in pairs for t in range(53)]
    assert len(set(blocks)) == 106
    neighbors = [[] for _ in range(212)]
    for block_id, support in enumerate(blocks, 106):
        for point in support:
            neighbors[point].append(block_id)
            neighbors[block_id].append(point)
    reached = {0}
    queue = [0]
    while queue:
        for v in neighbors[queue.pop()]:
            if v not in reached:
                reached.add(v)
                queue.append(v)
    assert len(reached) == 212
    colors = [0] + [1]*105 + [2]*106
    while len(set(colors[:106])) < 106:
        signatures = [(colors[v], tuple(sorted(colors[w] for w in adj)))
                      for v, adj in enumerate(neighbors)]
        classes = {key: i for i, key in enumerate(sorted(set(signatures)))}
        assert len(classes) > len(set(colors)), "refinement stalled"
        colors = [classes[key] for key in signatures]
print("Trivial rooted point stabilizer in all 17 connected incidence graphs.")
~~~

## A necessary normalizer for distance 30

The mod-212 weight congruence allows the formal extremal weight enumerator. To check this with integers, set $t=y^3$, $f=1+8t$ and $g=t(1-t)^3$. Cancel the coefficients of $t,\ldots,t^9$ successively in $\sum_{j=0}^{9}a_j f^{27-3j}g^j$. The resulting coefficients $a_j$ are
\[
(1,-216,18360,-780264,17440056,-198354528,1029136392,
 -1948087152,834839352,-161827872).
\]
All 37 coefficients of this polynomial agree modulo 212 with $1+4t^{18}+4t^{36}$.

The two classes of Frobenius period below 52 can nevertheless be excluded from the distance-30 question by witnesses. Let $H=\langle 3^4\rangle\subset\mathbb F_{53}^\times$ of order 13. For the partition $(\{0\},H,2H,4H,8H)$, write two cyclic ternary polynomials by their coefficients on the five sets:
\[
         R_1=(0,1,2,1,2),\qquad R_2=(0,0,1,1,2).
\]
Direct cyclic convolution gives $R_1R_1^*+1=2\Phi_{53}$ and $R_2R_2^*+1=\Phi_{53}$ modulo three. They are admissible slopes and are fixed by the fourth Frobenius, so lie in $\mathbb F_{81}$. Within this field a relation $R'(z)=\pm z^a \sigma_k(R(z))$ forces $a=0$ since $53\nmid80$. After fixing the coefficient at the origin to zero, the equivalence operation is therefore rotation of the four cosets and an overall sign. The two patterns have respective periods 1 and 4 up to sign and exhaust the two short orbits by the class count.

Here are direct witnesses with $A=R_i B-c\Phi_{53}$ in the cyclic ring. All listed coefficients of $B$ are $+1$, and all its other entries are zero. The last two coordinates are the sums modulo three.

| Slope | Support of $B$ | $c$ | Populations of $(0,1,2)$ in $A$ | $(A(1),B(1))$ | Extended weight |
|---|---|---:|---|---|---:|
| $R_1$ | $0,1,2,5,50$ | 1 | $(33,6,14)$ | $(1,2)$ | 27 |
| $R_2$ | $0,2,5$ | 0 | $(29,15,9)$ | $(0,0)$ | 27 |

Consequently every possible extremal code in this family belongs to a period-52 slope orbit. For such a slope a block-preserving normalizer element must induce multiplier 1, because its multiplier fixes the slope up to signed translation. A block-exchanging one must induce multiplier $-1$ by $r^{-1}=-\bar r$. Composing with $J^{-1}$ in the latter case reduces to multiplier 1 without block exchange. Then $\pm z^{a-b}r=r$ requires equal shifts and equal signs on the two long cycles. The fixed-coordinate action is determined by those signs. Thus the Sylow-53 normalizer of any putative distance-30 code equals the order-212 group $\langle S,J\rangle$. This leaves open the existence of such a code in the period-52 classes.

## Prior results and distance at the high end

* Huffman's constituent decomposition, in the form of Theorems 3–4 of Bouyuklieva, de la Cruz and Villar, directly applies to the primitive field here. Their Theorem 5 gives sufficient normalizer operations; Theorem 7 uses the analogous Frobenius action at length 60 with an automorphism of order 29. [Bouyuklieva, de la Cruz and Villar (2022)](https://doi.org/10.3390/math10050748)
* Nebe and Villar, Theorem 10 and Remark 11 on p. 163, already give $\mathcal V_3(53)$ of length 108, distance 24 and automorphism group containing $\mathrm{SL}_2(53)$. [An analogue of the Pless symmetry codes (2013)](https://www.math.rwth-aachen.de/~Gabriele.Nebe/papers/villar.pdf#page=6)
* Grassl's ternary $[108,54]$ code-table entry gives the extended length-107 quadratic-residue code with minimum distance 27. It belongs to the order-53 family. For the underlying cyclic code the zero exponents are the 53 nonzero squares modulo 107; these are stable under multiplication by 3. Since $-1$ is a nonsquare, the dual's zero exponents are those same squares together with zero. Thus the dual is the zero-sum subcode. The constant word complements it, and extending by the coordinate sum makes this complement isotropic since $107+107^2=0\bmod3$. Multiplication by 4 preserves the defining set, has order 53 and fixes positions $0$ and $\infty$. Hence the family maximum is either 27 or 30 by the usual ternary self-dual upper bound. The table supplies the distance-27 computation. [Grassl's code and construction](https://www.codetables.de/BKLC/BKLC.php?k=54&n=108&q=3) · [Ternary upper bound, §1](https://doi.org/10.3390/math10050748)

The targeted search found these constructions and the general decomposition, without locating the 461,151,277-class enumeration or weight-12 spectrum in a primary source. Grassl and Gulliver's 2009 paper was accessible only at abstract level; its Table 3 was unavailable. The review used the supplied exhaustive filter receipts and did not independently traverse the support search. The mathematical verification is a same-owner review, and the literature search establishes no priority. [Grassl and Gulliver (2009)](https://link.springer.com/article/10.1007/s10623-009-9267-1)
