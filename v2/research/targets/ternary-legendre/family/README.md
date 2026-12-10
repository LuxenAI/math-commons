# A cyclic ternary pair at 275 and a restriction on multipliers

<!-- digest -->
A single ternary word has exactly 91 matches against each nonidentity cyclic shift. Its conjugate is a Legendre partner. [Direct check](check.py)
The [affine classification](symmetry.md) covers every pair with more than ten affine multiplier residues on each word. Exactly 40 ordered pairs survive after normalization and centering.
An odd prime-order multiplier of order $p$ fixing exactly $p$ positions forces any further multiplier action on those positions to have order dividing four.
<!-- /digest -->

## A short certificate

Use zero-based indices modulo 275. The symbol $a_j$ denotes an exponent modulo three, representing $\omega^{a_j}$ for a primitive cube root $\omega$. Set $a_{28j}=-a_j$. The following 16 seeds determine the word.

| $j$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 11 | 12 | 14 | 15 | 21 | 25 | 41 | 55 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $a_j$ | 0 | 1 | 0 | 0 | 2 | 2 | 2 | 0 | 1 | 1 | 2 | 2 | 0 | 0 | 1 | 2 |

Take $b_j=-a_j=a_{28j}$. For a word $x$ put $M_x(s)=\#\{j:x_j=x_{j+s}\}$. Direct counting gives $M_a(s)=91$ at all 274 nonzero shifts. To check by hand, it suffices to test the 15 positive representatives in the table. Multiplication by 28 permutes positions and preserves equality, so $M_a(28s)=M_a(s)$. Run `python3 -IB check.py` here for all shifts, the orbit partition, the symbol counts and both words' combined difference counts.

For any ternary word of length $n$, each matching comparison contributes 2 to the combined periodic autocorrelation of the word and its conjugate. Each mismatch contributes $\omega+\omega^2=-1$. Thus the combined correlation is $3M_x(s)-n$. At length 275 this gives $3\cdot91-275=-2$ at every nonzero shift, proving existence under [Kotsireas, Liu and Winterhof, equation (1)](https://arxiv.org/pdf/2611.31067v1#page=1).

## The optimal matching condition

For every $n=3h-1$ with $n\ge2$, the word and its conjugate are a ternary Legendre pair if and only if the maximum nonzero-shift match count attains the averaging bound $h-1$.

Indeed, for symbol frequencies $f_0,f_1,f_2$,

$$\sum_{s\ne 0} M_x(s) = \sum_i f_i(f_i-1) \ge (h-1)(h-2)+2h(h-1)=(n-1)(h-1).$$

Moving one occurrence from a larger class to a smaller one strictly decreases the sum when their sizes differ by at least two. Equality therefore requires the three sizes $h-1,h,h$ up to permutation. If the maximum attains $h-1$, each summand equals $h-1$. Conversely, the correlation equation $3M_x(s)-n=-2$ forces this constant value. The three color classes at 275 consequently form a partitioned difference family on the cyclic group, with block sizes 91, 92, 92 and each nonzero ordered difference occurring 91 times within blocks.

## All pairs with the specified symmetry

The [stronger theorem](symmetry.md) derives this symmetry when each component has more than ten affine multiplier residues. Its [compression argument](noncyclic.md) also excludes a noncyclic subgroup of order 20 on either component.

Impose $x_{28j}=-x_j$ on **both** exponent words, with their origins fixed at zero and each having symbol counts $(91,92,92)$. These are the normalized frequencies in [Theorem 4](https://arxiv.org/pdf/2611.31067v1). No relationship between the two words is imposed.

Multiplication by 28 has cycle lengths $1,4,10$ and thirteen copies of 20. The fixed point is zero-colored. The zero class is a union of cycles, and $91-1=90$ forces it to contain the length-10 cycle and four length-20 cycles. Each of the other ten cycles alternates 1 and 2. This gives $\binom{13}{4}2^{10}=732{,}160$ possible words.

**Finite classification.** Exactly 40 ordered pairs satisfy these conditions. Their 20 possible first words are all transforms $x_j=\pm a_{uj}$ for units $u$ modulo 275. The two mates for each $x$ are its conjugate $-x_j$ and its reversal $x_{-j}$. Reversal conjugates periodic autocorrelation, so both choices work whenever the matching condition holds.

Run `python3 -IB search.py` with [the checker](check.py) alongside it. The [search](search.py) encodes three difference counts for each of 15 shift representatives as base-1024 digits. The target per shift is $(182,184,184)$, since the three counts sum to 550 and $1+\omega+\omega^2=0$. Each digit of a sum of two profiles is at most 550, so addition creates no carries. Replacing a shift by 28 times that shift interchanges difference classes 1 and 2 in both words, preserving the target. For speed, each ordered comparison contributes its digit when both cycle labels have been assigned. Each word's exact integer profile is stored with all labels yielding it. Looking up the target minus each profile covers every ordered pair, including repeats. The script checks equality of the complete solution set with the two forms above. The existence proof only uses the short certificate.

## A limitation that holds at other lengths

Let $n=3h-1$ and let $x$ be a normalized ternary word of composition $(h-1,h,h)$. Let $G$ be the group of units $u$ modulo $n$ such that $x_{uj}=\epsilon_u x_j$ for all $j$, with $\epsilon_u$ equal to $1$ or $-1$ modulo three. Suppose a subgroup $P\le G$ of order a power of an odd prime $p$ fixes exactly $p$ positions in common.

**Claim.** Then $p\equiv2\pmod 3$. The order $d$ of the image of $G$ acting on those fixed positions divides four. If $d>1$, the origin has color zero. Transitivity on the nonzero fixed positions forces $p=5$.

The fixed positions form a subgroup $F$ of the additive cyclic group, so $p\mid n$ and $p\ne3$. Since signs multiply and $P$ has odd order, $P$ preserves each color. Its other orbits have size divisible by $p$. Thus the three counts on $F$ are congruent modulo $p$ to $h-1,h,h$. If $p\equiv1\pmod3$, the least nonnegative residue of $h$ is $(2p+1)/3$, too large to fit twice. If $p\equiv2\pmod3$, the counts are forced to be $((p-2)/3,(p+1)/3,(p+1)/3)$.

Every element of $G$ preserves $F$ because multipliers commute. On $F$ the image is a scalar subgroup of the units modulo $p$ and acts freely away from the origin. Write $\delta=1$ if the origin has color zero and $0$ otherwise. The zero class is invariant even under sign changes. Therefore $d$ divides both $p-1$ and $(p-2)/3-\delta$, so $d\mid 1+3\delta$. Transitivity gives $p-1=d\mid4$, proving the claim.

The construction at 275 attains $d=4$. The unit 28 has order 20, its fourth power fixes precisely the five multiples of 55, and 28 reduces to 3 modulo 5, of order four. In particular the same transitivity on an odd prime fixed subgroup cannot extend to larger primes under these hypotheses.

An [independent analytical classification at 119](product119.md) uses a different multiplier argument for the punctured column factor.

## Scope and sources

This local result concerns a particular length and symmetry class. The broader existence question appears as [Conjecture 10](https://arxiv.org/pdf/2611.31067v1#page=13). [Blackthorn's December 9 census](https://github.com/benblackthorn/formalizations/tree/2b65ec37034d704c99a80e1992bdfea35cb6968d/cyclic-ternary-census) reports counterexamples at other lengths. The match-count argument also connects this case to [partitioned cyclic difference packings](https://arxiv.org/abs/1008.1615). A targeted December 9 search for ternary Legendre pairs, partitioned difference families and zero-difference balanced functions at 275, including parameters $(275,3,91)$, located no prior instance. The search leaves priority and independent acceptance unresolved.
