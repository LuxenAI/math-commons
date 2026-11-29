# Candidate theorem for eight roots

Every cyclotomic integer of minimum root-of-unity length eight has intrinsic cyclotomic deficiency at most **36**. Equality occurs at conductor 1820. The argument uses the seven-root upper bound and the eight-term bound for rotations of sums in $\mu_{330}$. Both are dependencies of this candidate.

Write $F_n=\mathbb Q(\zeta_n)$, let $c(x)$ be the smallest conductor with $x\in F_{c(x)}$, and put $D(x)=[F_{c(x)}:\mathbb Q(x)]$. Define $d(k)$ as the maximum of $D(x)$ at exact length $k$, allowing roots of arbitrary orders and repetitions. The upper bounds used at lengths one through seven are $1,2,4,6,12,12,24$. The local review supplies the corrected triple-stabilizer argument used below. [Five- and six-root upper bounds and review](../reviews/universal-bound/README.md) · [Seven roots](../seven-root/README.md) · [Eight roots in one coset of $\mu_{330}$](one-coset.md)

## An example of deficiency 36

Let $P=\zeta_7+\zeta_7^2+\zeta_7^4$. Set
$$
u=i(P-\zeta_5-\zeta_5^{-1})
  =i(\sqrt{-7}-\sqrt5)/2,\qquad
v=\zeta_{13}+\zeta_{13}^3+\zeta_{13}^9 .
$$
The field $\mathbb Q(u)=\mathbb Q(\sqrt7,\sqrt{-5})$ has degree four. Indeed $u$ is a half sum of signed generators and has four distinct conjugates. Its conductor is $\operatorname{lcm}(28,20)=140$ by the quadratic conductor formula. The powers of $\zeta_{13}$ at the twelve nonzero residues form a rational basis. Thus the stabilizer of $v$ consists exactly of the multipliers preserving the subgroup $\{1,3,9\}$, and has order three. The field $\mathbb Q(v)$ has degree four and conductor 13.

The conductor fields $F_{140},F_{13}$ intersect in $\mathbb Q$. For any automorphism fixing $x=u+v$, the difference $\sigma u-u=v-\sigma v$ is rational, and its trace is zero, so both summands are fixed. The fixed field is consequently the compositum of the two degree-four fields. It has degree 16 and conductor $140\cdot13=1820$, since it contains both summand fields and is contained in $F_{1820}$. Thus $D(x)=576/16=36$. The displayed eight terms realize the minimum length by the upper bounds through length seven.

## Bounds for packets permuted by the stabilizer

Fix an eight-term shortest presentation. A *packet* is a nonempty subset of its terms, counted with multiplicity. Its sum is nonzero and has minimum length equal to its term count by substitution. Suppose every automorphism of a cyclotomic field containing the terms and fixing $x$ permutes the distinct packet sums in a partition of the presentation. Let $L$ be the compositum of their intrinsic conductor fields. It contains $F_{c(x)}$, and each element of $G=\operatorname{Gal}(L/\mathbb Q(x))$ lifts to the original field. On an orbit of $r$ packets of length $s$ the effective permutation group has order $r$, since it is abelian and transitive. All sums in the orbit generate the same field and have the same conductor. The subgroup fixing all sums thus injects into the product of their individual stabilizers, using one representative per orbit. We obtain
$$
D(x)\le |G|\le\prod_{\text{orbits}} r\,d(s).
$$

The following bounds maximize this product over the possible orbits within each size class. In particular the only unrefined bound above 36 occurs at $5+3$.

| Term counts | Upper bound |
|---|---:|
| $7+1,\ 6+2,\ 6+1+1,\ 5+2+1$ | 24 |
| $5+3$ | 48 before the common-field restriction |
| $5+1+1+1,\ 4+4$ | 36 |
| $4+3+1,\ 4+2+2,\ 4+2+1+1,\ 4+1+1+1+1$ | 24 |
| $3+3+2,\ 3+3+1+1$ | 32 |
| $3+2+2+1$ | 16 |
| $3+2+1+1+1,\ 3+1+1+1+1+1$ | 24 |
| $2+2+2+2,\ 2+2+2+1+1,\ 2+2+1+1+1+1$ | 16 |
| $2+1+1+1+1+1+1,\ 1+1+1+1+1+1+1+1$ | 18 |

At $5+3$ both packets are fixed. Their individual deficiencies have product at most 36 unless the triple has deficiency four and the five-term packet has deficiency at least ten. A five-term packet of deficiency above eight lies in a single coset of $\mu_{210}$ by the five-root argument. After rotation its sum lies in $F_{105}$. For $x=\epsilon B\ne0$, $B\in F_n$, restriction injects the stabilizer fixing $x$ in $F_n(\epsilon)$ into $\operatorname{Gal}(F_n/\mathbb Q)$. Indeed, fixing $B,x$ fixes $\epsilon$. The intrinsic deficiency divides the size of that stabilizer by the tower law. Consequently the five-term deficiency divides $48$, and the upper bound 12 leaves exactly 12 here. The five-term classification places $F_5$ in its conductor field. Alternatively, by the shortest-expression conductor lemma, if five were absent from its conductor, all term ratios would belong to $\mu_{42}$. The full-group argument below with $n=21$ and five terms gives deficiency at most six, a contradiction. A triple of deficiency four has stabilizer acting faithfully on $F_5$ by the repaired triple argument. An automorphism fixing the five-packet's conductor field pointwise therefore fixes the triple's conductor field pointwise as well. The joint stabilizer has order at most 12. This proves the ceiling 36 whenever the presentation partitions into at least two such packets. [Five-term multiple-coset bound](../README.md#4-several-cosets-of-the-210th-roots) · [Five-term equality classification](../exact-symmetry/five-root.md) · [Shortest-expression conductor lemma](../exact-symmetry/equality.md#why-the-conductors-are-minimal) · [Repaired triple argument](../reviews/universal-bound/README.md#the-two-triple-repair)

## Three reductions

**Comparisons.** Work in a cyclotomic field containing all terms. For every automorphism fixing $x$, decompose the signed multiset $x-\sigma x$ into minimal vanishing blocks. Each block has equally many terms from both sides, since otherwise substituting the shorter side shortens one of the two presentations. By Mann's theorem, all ratios within a block of weight $w$ have order dividing the product of the primes at most $w$. Record a decomposition for every automorphism. If every chosen block lies in a coset of $\mu_M$ for a common $M$, comparing within each coset shows that the sums of the occupied cosets are permuted. Distinct occupied cosets give distinct sums for each $M$ used below. Indeed, an equality between two such sums would give a relation of weight at most eight, whose minimal blocks all lie in cosets of $\mu_{210}$ by Mann, forcing each of the two sums to vanish. If two or more cosets are occupied, the packet bound applies. If one is occupied, write $x=\epsilon B$ with all terms of $B$ in $\mu_M$. [Mann's theorem as stated by Poonen–Rubinstein, Lemma 1](https://math.mit.edu/~poonen/papers/ngon.pdf#page=7)

**Sparse columns.** Suppose $M$ is square-free and $p\mid M$ is odd. Group the normalized terms of $B$ by exponent at $p$, obtaining coefficients $C_i\in F_{M/p}$. Let $t$ be the number of occupied columns. If $2\le t$ and $2t<p$, the actual sums $\epsilon C_i\zeta_p^i$ form packets permuted by every automorphism fixing $x$. Indeed the induced automorphism $h$ of $F_M$ satisfies $hB=\rho B$ for the root of unity $\rho=\epsilon/\sigma\epsilon$ in $F_M$. Here $M$ is even, so write $\rho=\theta\zeta_p^j$ with $\theta\in\mu_{M/p}$ for the values of $M$ used below. At most $2t<p$ positions occur among the two sides. Their coefficient differences are constant by the sole $F_{M/p}$-linear relation $1+\cdots+\zeta_p^{p-1}=0$. An empty position makes this constant zero. Multiplying back by $\sigma\epsilon$ gives an equality of actual sums separately in matched slots. Two distinct slots have distinct sums, since $\zeta_p^{i-j}\notin F_{M/p}$ for $i\ne j$. We may apply the preceding packet bound. Enlarging the term field by $F_M$ for this argument is allowed since lifts still fix $x$.

**Full Galois group.** For odd square-free $n$, suppose all units act projectively on a sum of $k$ signed $n$-th roots. One can rotate it so that each unit acts by a sign. If the sign character is trivial on a pure prime factor at $p$, the rotated sum lies in $F_{n/p}$. If every factor acts nontrivially, the rotated sum is a nonzero integral multiple of the product of the quadratic Gauss sums for $p\mid n$. Applying the tensor product of the Legendre-symbol functionals forces $k\ge\varphi(n)$. The [single-coset lemma](one-coset.md) proves these assertions and handles arbitrary rotations. In particular, for $n=21$, a five-term sum cannot give deficiency 12. A proper subgroup has order at most six. If the whole group acts, a prime must drop, leaving degree at most six. For $n=65,77,105$ the degrees are $48,60,48$, so a stabilizer of order above 36 would have to be the full group. With eight terms a prime must drop, leaving degree at most 24.

## Blocks involving thirteen

Initially Mann gives $M=30030=2\cdot3\cdot5\cdot7\cdot11\cdot13$. Apply the multiple-coset bound if needed. In the remaining one coset, suppose a chosen block has a relative order divisible by 13. The block has weight 14 or 16. We use $R_p$ for a rotated regular $p$-gon relation. Poonen–Rubinstein's Lemma 3 describes a minimal block of weight $w<2p$ and largest relative prime $p$ by replacing separate terms of $R_p$ with sums equal to those terms. Each replacement comes from a smaller minimal relation $T_i$. The excess $w-p$ equals $\sum_i(w(T_i)-2)$. For excess one only $R_3$ occurs. For excess three the possibilities are three $R_3$'s or one $R_5$, since there is no minimal relation of weight four. [Poonen–Rubinstein, Lemma 3 and Table 1](https://math.mit.edu/~poonen/papers/ngon.pdf#page=8)

* At weight 16 the block uses all eight terms on each side. The normalized terms lie in $\mu_{78}$ for three triangle replacements or $\mu_{130}$ for one pentagon replacement. The first field has degree 24. The second is $F_{65}$, handled above.
* At weight 14 the block uses seven terms per side, normalized into $\mu_{78}$. There is one spare term. The normalizing rotation can be chosen in the common coset of the presentation, since the block is normalized by a term of its signed relation and all block ratios are in $\mu_M$. Thus the spare also lies in $\mu_M$ after that rotation. If it involves a prime $p=5,7,11$, there are two $p$-columns with $4<p$, so the sparse-column argument applies. Otherwise all eight terms lie in $\mu_{78}$, giving degree at most 24.

If no chosen block involves 13, every comparison respects cosets of $\mu_{2310}$. Apply the packet bound if there is more than one. Otherwise normalize into this smaller group.

## Blocks involving eleven

A chosen block with relative order divisible by 11 can now have weight 12, 14 or 16.

* **Weight 16.** The excess five splits as $1+1+1+1+1,\ 3+1+1,\ 4+1,$ or $5$. The weight-three and weight-five smaller relations are $R_3,R_5$, the weight-six one uses only primes $2,3,5$, and the weight-seven relations are $R_7$ and a pair of triangle replacements in $R_5$. Thus the normalized eight terms lie in $\mu_{330}$, except when the unique smaller relation is $R_7$. In that case they lie in $\mu_{154}$, whose field $F_{77}$ was handled above. In the former case the [single-coset lemma](one-coset.md) gives $D(x)\le36$. [Small relation types, Table 1](https://math.mit.edu/~poonen/papers/ngon.pdf#page=8)
* **Weight 14.** The block has three triangle replacements or one pentagon replacement. Its seven terms on the chosen side all normalize into $\mu_{330}$. The spare term, after this normalization, lies in $\mu_{2310}$. If it has a nontrivial seventh-root component, the two occupied seven-columns satisfy $4<7$. Otherwise all eight terms lie in $\mu_{330}$.
* **Weight 12.** There is one triangle replacement. Its six terms on either side normalize into $\mu_{66}$. With two spare terms there are at most three occupied seven-columns. If seven occurs, there are at least two and $2\cdot3<7$, so the sparse-column argument applies. If seven is absent all eight terms belong to $\mu_{330}$.

In the last two cases the same single-coset lemma covers the $\mu_{330}$ alternative. If no chosen block involves 11 either, all comparisons respect cosets of $\mu_{210}$. Two or more give the packet bound. One gives a rotation in $F_{105}$, covered by the full-group argument. This exhausts all cases and gives the stated sharp bound.

The argument and its dependencies remain subject to independent review.

## Reproduce the arithmetic

Run `python3 research/six-root-conductor/eight-root/check.py` from the repository root without Python's optimization flag. The checker verifies the displayed eight roots in the cyclotomic power basis, their conductor 1820, degree 16 and index 36. It also enumerates the 21 multiple-packet partitions before applying the mathematical restriction at $5+3$.
