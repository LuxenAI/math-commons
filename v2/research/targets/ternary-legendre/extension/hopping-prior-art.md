# Three-block cyclic partitioned difference families at prime orders through 53

**Prior-art check, 10 December 2026.** Both examples at 53 have published constructions. The same holds for both at 29 and the singleton examples at 5, 17 and 41. I located neither an earlier exhaustive classification at 17, 29, 41 or 53 under the equivalence below, nor a published exclusion of the specific type $(12,19,22;18)$ at 53. At 41 I found earlier results for the same octic classes, but no statement of the particular three-block partition. These are bounded search findings. The [local census](hopping-constant.md) supplies its own evidence for completeness.

## What is being classified

For a surjective word $x\colon\mathbb F_p\to\{0,1,2\}$ let $B_i=x^{-1}(i)$. For every nonzero shift $t$ the number of agreements is

\[
H(t)=\sum_i |B_i\cap(B_i-t)|.
\]

Thus constant agreement $H(t)=\lambda$ means a cyclic **partitioned difference family** of index $\lambda$, equivalently a three-valued **zero-difference balanced function**. The same blocks form a partition-type perfect external difference system of index $p-\lambda$, since each shift has exactly $p$ ordered pairs in total. A result bounding only the largest Hamming correlation can permit unequal values at different shifts. [Wang and Wang, introduction and §6](https://doi.org/10.1016/j.jspi.2010.12.002) · [Ding, Wang and Xiong, §I, eq. (1)](https://cse.hkust.edu.hk/faculty/cding/JOURNALS/it141.pdf#page=1)

The census uses one common coordinate map $j\mapsto uj+t$ with $u\ne0$, and arbitrary symbol relabelling. Ng and Paterson give precisely this single-word equivalence. By contrast, Đoković's equivalence of supplementary difference sets allows a separate translation of one block. That preserves its list of differences and its developed blocks, but can create overlaps in a partition. For example, translating a nonsquare block so one of its members moves to the origin makes it intersect a fixed singleton there. An isomorphism of the developed incidence structure alone also need not preserve the specified cyclic action and starting parallel class. [Ng and Paterson, Definition 5.11 and Theorem 5.12](https://pure.royalholloway.ac.uk/ws/portalfiles/portal/25527552/diff_familyDCC_pre.pdf#page=19) · [Đoković, §2, pp. 3–4, eq. (2.1) and transformation (i)](https://arxiv.org/pdf/0707.2173#page=3)

## Constructions and what their theorems imply

| Prime | Sizes and index from the census | Prior result or direct comparison |
| --- | --- | --- |
| 5 | $(1,2,2;1)$ | Quadratic-residue construction. The all-types classification here also follows by the counting identity below. |
| 17 | $(1,8,8;7)$ | Quadratic-residue construction. The singleton argument below settles its uniqueness within that class. |
| 29 | $(1,14,14;13)$ and $(7,8,14;10)$ | Quadratic residues and Wang–Wang's quartic construction with $b=5$. |
| 41 | $(1,20,20;19)$ and $(5,16,20;16)$ | Quadratic residues and the octic partition checked below. |
| 53 | $(1,26,26;25)$ and $(13,14,26;19)$ | Quadratic residues and Wang–Wang's quartic construction with $b=-7$. |

For the singleton construction take the origin, the nonzero squares and the nonsquares. More generally, all cosets of a multiplicative subgroup of order $f$, together with the origin, give index $f-1$. Indeed, for each ratio $r\ne1$ in the subgroup and each $t\ne0$, the ordered pair $(ry,y)$ with $y=t/(r-1)$ supplies one within-coset difference. For the two-coset case this gives $(p-3)/2$. [Wilson, §3](https://doi.org/10.1016/0022-314X(72)90009-1) · [Li, Wei and Ge, §2.1, Proposition 2](https://doi.org/10.1007/s10623-016-0182-y)

Wang and Wang's 2011 construction at $q=4+b^2$, $b\equiv1\pmod4$, gives sizes $(q-1)/4,(q+3)/4,(q-1)/2$ and index $(3q-7)/8$. Li, Wei and Ge explicitly restate the result and attribute it to Wang and Wang. Both substitutions in the table satisfy the signed congruence for $b$. [Wang and Wang, §4, *J. Statist. Plann. Inference* 141, 1899–1909](https://doi.org/10.1016/j.jspi.2010.12.002) · [Li, Wei and Ge, §2.2, Proposition 6(3), readable text](https://www.academia.edu/101470030/Generic_constructions_for_partitioned_difference_families_with_applications_a_unified_combinatorial_approach)

To verify the finite substitutions, put $C_i=g^i\langle g^e\rangle$, take $A=C_0$, $B=\{0\}\cup\bigcup_{i\in I}C_i$, and let $D$ be the complement of their union. Each triple below counts matches within $A,B,D$, in that order, at $t=g^j$ for consecutive $j$ starting at 0. Multiplication by $g^e$ preserves each block and changing the sign of the shift preserves each count. The displayed shifts and their negatives therefore cover every nonzero shift.

| $p$ | $(g,e,I)$ | Internal counts by shift |
| --- | --- | --- |
| 29 | $(2,4,\{1\})$ | $(2,1,7), (1,3,6)$ |
| 41 | $(6,8,\{1,3,5\})$ | $(0,5,11), (1,6,9), (1,6,9), (0,7,9)$ |
| 53 | $(2,4,\{1\})$ | $(2,4,13), (4,3,12)$ |

At 41 Huczynska and Johnson's Example 5.20 explicitly partitions the **squares** into four blocks of size 5 with index 2. It does not state the three-block result above. The cyclotomic numbers needed to evaluate any specified grouping are classical. Lehmer tabulates them for $p\equiv9\pmod{16}$, the case containing 41. These tables can check a proposed union of cosets but do not force arbitrary partitions to consist of such unions. [Huczynska and Johnson, Theorem 5.19 and Example 5.20, pp. 19–20](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26670/Huczynska_2022_Internal_and_external_partial_DiscreteMath_346_3_113295_CC.pdf?sequence=1#page=20) · [E. Lehmer, pp. 115–117, Case II](https://msp.org/pjm/1955/5-1/pjm-v5-n1-p10-s.pdf#page=15)

## The displayed octic pattern occurs at only one prime

The following deduction from Lehmer's table tests whether the length-41 example extends unchanged. Let $p=8f+1$ be prime and allow **any** primitive generator. Fix the three index sets $J_A=\{0\}, J_B=\{1,3,5\}, J_D=\{2,4,6,7\}$, with field element 0 added to $B$. The block sizes are $f,3f+1,4f$. Counting differences would give index $(13f-1)/4$, forcing $f\equiv1\pmod4$. In particular $p\equiv9\pmod{16}$.

Put $(i,j)=|\{z\in C_i:z+1\in C_j\}|$ and $H_s=H(g^s)$. To reproduce the linear forms below, use indices modulo eight and sum

\[
H_s=\sum_{J\in\{J_A,J_B,J_D\}}\sum_{i,j\in J}(i-s,j-s)
       +{\bf1}_{J_B}(s)+{\bf1}_{J_B}(s+4).
\]

The extra terms are the two comparisons involving 0. Multiplying by a nonzero element of $C_0$ and reversing the shift give $H_{s+4}=H_s$. In Lehmer's notation $p=x^2+4y^2=a^2+2b^2$, with $x,a\equiv1\pmod4$. The signs of $y,b$ depend on the generator. The table entries below are $8(H_s-H_0)$, obtained by summing the Case II coefficients. To reduce arbitrary indices to Lehmer's fundamental entries one may use $(i,j)=(-i,j-i)=(j+4,i+4)$, by inversion and by $z\mapsto-1-z$. [Lehmer, Case II, p. 117](https://msp.org/pjm/1955/5-1/pjm-v5-n1-p10-s.pdf#page=16)

| $s$ | 2 is a nonquartic residue | 2 is a fourth power |
| --- | --- | --- |
| 1 | $15-x+2a+2y+2b$ | $15-5x-2a+2y+2b$ |
| 2 | $-3+x+2a+6y+2b$ | $-3-3x-2a+14y-2b$ |
| 3 | $6+2x+4b$ | $6+2x+8y$ |

In the first column, setting all entries to zero gives $2y=9-x$, $2a=3x-21$ and $2b=-x-3$. Substitution in the two representations of $p$ gives $3(x-5)(x-9)=0$. The associated values of $p$ are 41 and 81, of which only 41 is prime. In the second column the same equations yield $x=-3-4y$, $a=9+12y$ and $b=y-6$. The norm identity now requires $21y^2+28y+24=0$, whose discriminant is negative. The direct count above supplies sufficiency at 41. This implication of the 1955 tables concerns the specified grouping of the eight classes. Other groupings require their own calculation.

## Why the singleton orbit is already forced

Here is a short prime-order argument, also covering unequal proposed sizes. Translate the singleton to 0. Write $A$ for a second block, $a$ for its indicator, $k=|A|$, and $C_A(t)=|A\cap(A-t)|$. Expanding the overlap of the third block, the complement of $A\cup\{0\}$, gives for every $t\ne0$

\[
2C_A(t)+a(t)+a(-t)=\lambda-p+2k+2.
\]

Let $\zeta$ be a primitive $p$th root of unity and $X=\sum_{j\in A}\zeta^j$. If the right side is $2c$, then $a(t)=a(-t)$ and $C_A(t)=c-a(t)$. Fourier evaluation gives $X=\bar X$ and $X^2=k-c-X$. If the right side is $2c+1$, then $a(t)+a(-t)=1$, $C_A(t)=c$, $X+\bar X=-1$, and $X\bar X=k-c$. In either case $X$ satisfies a rational quadratic equation. It is irrational because rationality, by the minimal polynomial $1+z+\cdots+z^{p-1}$, would make all nonzero coefficients of the indicator equal. Both remaining blocks are nonempty.

The stabilizer of $X$ in the cyclic Galois group $\mathbb F_p^\times$ has index two, hence contains exactly the squares. For each square $u$, the coefficient polynomial for $uA$ minus that for $A$ vanishes at $\zeta$ and has constant coefficient zero, so it is identically zero. Therefore $A$ is one of the two square cosets. This derives the singleton part of the census by classical Fourier theory. For inverse-closed blocks it is also the prime-circulant partial-difference-set case. [Marušič, *Strong regularity and circulant graphs*, pp. 119–125](https://doi.org/10.1016/0012-365X(89)90168-4)

## Which exclusions need more than parameter counting

Summing $H(t)$ over $t\ne0$ gives $\sum_i k_i(k_i-1)=(p-1)\lambda$. Enumerating $1\le a\le b\le c$, $a+b+c=p$, gives respectively **1, 6, 6, 14 and 11** integer-index size triples for the five primes in the table. At 53 the proposed $(12,19,22)$ gives $132+342+462=936=52\cdot18$. The identity permits it. Neither the Wilson nor the Wang–Wang existence theorem excludes it.

I searched the terms *cyclic partitioned difference family*, *zero-difference balanced function*, *partition-type perfect disjoint difference family*, *perfect difference system of sets*, *constant periodic Hamming autocorrelation*, *cyclic equidistant constant-composition code*, and the specific sizes and orders. The La Jolla Difference Set Repository indexes single subsets. Nakić's Hadamard PDF condition is $p=2\lambda$, impossible for these odd prime orders. The search also inspected an online project on geometric-block PDFs, whose cyclotomic and design citations concern other size patterns. Wang–Wang's publicly accessible preview exposed section descriptions rather than the full quartic proof, so the parameter statement above was checked in the later full-text restatement and directly at every shift. No comprehensive bibliographic or design-catalogue coverage is asserted. [La Jolla Difference Set Repository](https://math.ccrwest.org/diffsets.html) · [Nakić, pp. 54–55](https://bica.the-ica.org/Volumes/100/Reprints/BICA2023-34-Reprint.pdf#page=2) · [Geometric-block PDF project and scope](https://github.com/jeff-kline/geometric-difference-families)
