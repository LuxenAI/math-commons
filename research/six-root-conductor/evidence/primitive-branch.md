# A sharp bound for an irredundant six-against-six comparison

**Result for independent review.** Suppose a cyclotomic integer α has minimal length six. Fix one shortest presentation. If a Galois automorphism fixing α gives an irredundant twelve-term relation when this presentation is subtracted from its image, then the intrinsic cyclotomic deficiency of α is at most **10**. An explicit example attains 10. In particular, the known six-term lower bound of 12 must come from comparisons with proper vanishing subrelations. This result holds independently of the proposed five-term upper bound.

Here an automorphism acts in a cyclotomic field containing the presentation roots. An irredundant relation sums to zero and has no nonempty proper zero subsum. We absorb the minus sign into the conjugate roots.

## Source and coverage

Poonen and Rubinstein's Theorem 3 and Table 1 classify minimal relations through weight 12. Christie, Dykema and Klep's Theorem 3.3 and Table 1 also list the five types at weight 12, with relative orders 66, 42 or 210. Their theorem gives height one, so all twelve roots in a relation are distinct. Both halves still need to be chosen with their signs and the same Galois automorphism. [Poonen and Rubinstein](https://math.mit.edu/~poonen/papers/ngon.pdf) · [Christie, Dykema and Klep](https://arxiv.org/html/2008.11268v2#S3)

For a type written as a polygon with subsidiary relations, a replacement at vertex x is constructed by rotating a chosen term of the subsidiary relation to x, removing it, then taking negatives of the remaining terms. Their sum is x. The script generates every marked position for the subsidiary triangles and every possible canceled term of a composite subsidiary relation. Rotation puts one distinguished outer marked vertex at 1. A regular pentagon's vertices are interchangeable under rotation. We retain a representative under shifts and multiplication by units of the indicated order m, which account for rotation and Galois conjugation. Both operations preserve the possible values of the projective stabilizer and preserve compatibility of the halves. Since each normalized relation has relative order m, any rotation between two representatives supported in the m-th roots already lies in that group.

Let S be a subset of six exponents in the normalized relation and C its complement. A necessary condition for a true comparison is that C equals uS+t modulo m for a unit u and a shift t. Indeed the automorphism acts on the normalized m-th roots by their u-th powers. The negative sign and the automorphism's action on the exterior rotation contribute one common phase, which is an m-th root because it is a ratio of matched m-th roots. The script tests this necessary condition and discards S if it contains two vertices of a rotated equilateral triangle. Their sum is one root, so any such side has length at most five. Other surviving sides may still shorten. Keeping them gives an upper bound.

## Exact calculation

Rotate a surviving side by one of its terms. Write its sum as β in Q_m' where m' is the relative order of the side, doubled if odd so that all roots of unity in this field lie in μ_m'. The original α equals θβ. In E=Q_m'(θ), an automorphism fixing α and restricting trivially to Q_m' must fix θ and therefore all of E. The restrictions of automorphisms fixing α belong to the projective stabilizer of β, namely those units u for which u(β) is an m'-th-root rotation of β. The minimal cyclotomic field containing α is contained in E, so the intrinsic deficiency is at most this projective stabilizer size. This argument allows arbitrary orders of θ.

The verifier represents each cyclotomic root in the integer power basis modulo the cyclotomic polynomial. To accelerate exact comparison, it evaluates those coefficient vectors at an integer base bigger than the largest possible coefficient difference between two compared sums. Equality of the encoded sums is equivalent to equality coordinate by coordinate, by reduction modulo this base and induction. No floating-point computations or modular equality heuristics enter. It also checks every generated representative for zero sum and absence of nonempty proper vanishing subsums.

| Relation type | Relative order | Affine classes | Six-subsets | Compatible | Compatible and passes triangle filter | Largest stabilizer after filter |
|---|---:|---:|---:|---:|---:|---:|
| R11 : R3 | 66 | 1 | 924 | 64 | 64 | 10 |
| R7 : 5R3 | 42 | 1 | 924 | 72 | 16 | 2 |
| R7 : (R5 : 2R3) | 210 | 3 | 2,772 | 112 | 64 | 6 |
| R7 : R3, (R5 : R3) | 210 | 2 | 1,848 | 0 | 0 | — |
| R7 : 2R3, R5 | 210 | 3 | 2,772 | 156 | 96 | 4 |

There are 9,240 six-subsets across the ten representatives. The compatibility test leaves 404 and the triangle check leaves 240. The largest remaining projective stabilizer is 10. Run the standard-library verifier with Python 3.9 or later from this directory.

~~~sh
python3 primitive_twelve.py
~~~

All five sets of counts are asserted in the verifier. [Executable check](primitive_twelve.py) · [Complete output](primitive_twelve.txt)

## Attainment

Take the exact six-term sum

    α = i(ζ₆ + ζ₁₁ + ζ₁₁³ + ζ₁₁⁴ + ζ₁₁⁵ + ζ₁₁⁹)
      = −(√3 + √11)/2,

using the usual positive exponential primitive roots and the quadratic Gaussian period of 11. Independent sign changes produce four distinct conjugates, so α generates Q(√3,√11). Its conductor is the least common multiple of the two quadratic conductors, 12 and 44, hence 132. Its deficiency is φ(132)/4 = 10.

Complex conjugation fixes α and changes i to −i. The resulting comparison, divided by i, consists of ζ₆, ζ₆⁻¹, and the ten nontrivial eleventh roots. This is the irredundant R11 : R3 relation.

For exact length, compare the displayed six roots with any presentation with at most five roots. The resulting vanishing relation has at most eleven terms. By the minimal-relation classification, a block with 11 dividing its relative order must be the weight-eleven regular polygon R11. It would occupy the entire relation, which would put every displayed root in a single μ₁₁ coset. The ratio of the sixth root term to one of the eleventh root terms excludes that possibility. Every other block stays in a μ₂₁₀ coset by Mann's theorem. The six displayed terms occupy six distinct such cosets, as their components of order 11 are distinct. A nonzero singleton in each coset requires at least one opposite term there. Thus no five-term presentation exists. [Mann](https://doi.org/10.1112/S0025579300005210)
