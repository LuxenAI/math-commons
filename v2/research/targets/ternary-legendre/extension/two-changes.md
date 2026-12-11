# How closely can the two ternary words agree?

<!-- digest -->
At 53 and 59, two complementary ternary words **must differ at least three times** after any independent translations, phase rotations, or conjugate reversals. At 53 their difference over the four-element field cannot have conjugate-reflection symmetry at any center, regardless of the number of differences. At 59 the finite-field minimum is 14. An [exact completion test modulo eight](reciprocal59-completion.md) excludes the five shortest orbits. Its [extension through weight 19](reciprocal59-code.md#exact-completion-results) shows that a difference with that symmetry in an actual pair must have **at least 20** nonzero positions. The complete weight distribution and all masks through weight 21 have a separate dual check.
<!-- /digest -->

## From a sparse difference to a reflection

Identify $1,\omega,\omega^2$ with the three nonzero elements of $\mathbb F_4$ by reducing the Eisenstein integers modulo 2. For a cyclic polynomial put $T^\dagger(Z)=\overline{T}(Z^{-1})$, where the bar squares each coefficient. The Legendre equations reduce to $XX^\dagger+YY^\dagger=0$ at every coefficient. Writing $D=X+Y$ gives
$$
     YD^\dagger=DX^\dagger.
$$
The support of $D$ is precisely the set of positions at which the original words disagree.

If $D=AZ^i+BZ^j$ with $i\ne j$, then $D^\dagger=(AB)^{-1}Z^{-i-j}D$. Consequently $D(Y-AB Z^{i+j}X^\dagger)=0$. For prime period $p>3$ this binomial cannot vanish at any primitive root since $\zeta^{j-i}$ has order $p$ whereas $A/B$ has order dividing three. More generally it is nonzero at every nontrivial $n$th root for odd $n$ coprime to three when $j-i$ generates $\mathbb Z_n$. A monomial $D=AZ^i$ gives the same conclusion with $j=i$, $B=A$. Thus
$$
    Y=AB Z^{i+j}X^\dagger+cJ,\qquad J=1+Z+\cdots+Z^{p-1}
$$
for a constant $c\in\mathbb F_4$. Here the cyclic ring is square-free and the difference vanishes at every nontrivial root. Since $X$ uses all three nonzero letters, a nonzero $c$ would give a zero digit somewhere in $Y$. Hence $c=0$.

Multiplication of nonzero field elements is the original multiplication of cube roots, so this identity lifts to an actual conjugate reversal. Such a reversal preserves the complex autocorrelation at every lag. The pair equations would therefore force $C_X(s)=-1$ and $M_X(s)=(p-2)/3$ at every nonzero lag. The [minimum Hamming peaks](hopping.md) exclude this at both 53 and 59. If the words agree everywhere the conclusion about constant agreement is immediate. These arguments apply to translations and phase rotations of the individual words and to conjugating and reversing either word together. A general relative decimation changes the pair equations. The claim about one or two edits does not assume those equations survive such a change.

The [small direct check](two-changes.py) enumerates all full-color words at 5 and 7 and all of their distance-one and distance-two neighbors. Every neighbor pair with equal autocorrelations modulo two has the claimed conjugate reversal. The test includes positive cases at both distances.

## Dense differences with the same symmetry

More generally suppose $D^\dagger=\lambda Z^tD$ for some scalar and shift. If $D$ is nonzero at all primitive roots, the preceding argument gives an actual conjugate reversal for the pair, and hence the same impossible constant agreement at 53 or 59.

At 53 there is no primitive-zero exception. If $D(\zeta^j)=0$, then $D^\dagger(\zeta^{-2j})=D(\zeta^j)^2=0$. The symmetry propagates this zero under multiplication of $j$ by $-2$, of order 52 modulo 53. Thus $D$ would be a multiple of $J$, which must be zero because both words use all three nonzero letters. The [constant-agreement exclusion](hopping.md) again applies.

A related fact holds for a single word at 53. The primitive roots split into two orbits under the Frobenius $j\mapsto4j$. Multiplication by $-2$ interchanges them. If $X$ has a primitive zero, $XX^\dagger$ therefore vanishes on both orbits. At 1 the balanced composition makes $X(1)$ a nonzero field element. It follows that $XX^\dagger=J$. Comparing the three oriented difference counts at each lag gives an odd agreement count and even counts for each nonzero difference. In particular, every winding is even. Any complementary mate has the same parity condition. This includes both words in the search over even windings.

## Precisely how the obstruction can fail at 59

At 59 the order of $-2$ is only 29. Normalize the symmetry of a nonzero $D$ by translating its center to zero and rescaling so $D^\dagger=D$. This is possible since two is invertible on positions and the scalar map $a\mapsto\bar a/a$ permutes $\mathbb F_4^\times$. The center is then 0 or 1. Each pair of positions $\{j,-j\}$ has coefficients $(d_j,\bar d_j)$. To vanish at a primitive root the centered polynomial must satisfy one linear equation
$$
    D_0+\sum_{j=1}^{29}(d_j\zeta^j+\bar d_j\zeta^{-j})=0.
$$
Either choice of primitive Frobenius orbit is equivalent by a positional dilation. The following are **all** nonzero solutions for one fixed orbit using at most eight nonzero pairs of positions.

| Nonzero pairs | Center 0 | Center 1 |
|---:|---:|---:|
| 0 through 6 | 0 | 0 |
| 7 | 29 | 29 |
| 8 | 29 | 58 |

For the minimum, the positive positions with coefficient $1$ are $1,10$. Those with coefficient $\omega$ are $16,19,24,29$ and the one with coefficient $\omega^2$ is 6. The negative positions have conjugate coefficients. Its support size is 14. Multiplication by 4 acts transitively on the 29 pairs of positions, so a set with seven such pairs has no nonidentity stabilizer in this order-29 action. The 29 minimum words constitute one orbit. The other choice of primitive factor doubles their number, since a weight-14 word cannot vanish on both. Translation and the three nonzero scalars give $59\cdot3\cdot58=10{,}266$ labeled differences, all equivalent. A nonconstant word of weight 14 cannot have two reflection centers since the resulting translation would fix its support.

The [C++ checker](reciprocal59.cpp) enumerates every assignment on at most four pairs, including the empty assignment, then joins disjoint assignments at equal or unit-separated values. Every support of size at most eight splits into two of size at most four. Field addition is bitwise XOR. In its representation of a primitive 59th root in $\mathbb F_{2^{58}}$, the quadratic period $\sum_{j\text{ square}}\zeta^j$ is $\omega$; the program checks its quadratic identity.

A [second checker](reciprocal59.py) instead verifies a degree-29 factor of $\Phi_{59}$ over $\mathbb F_4$ and computes polynomial remainders. It orders the position pairs by the powers of 4. In any cyclic support of size $k\le8$ the weight of a moving window of length 14 has average $14k/29$ and changes by at most one. There is therefore a translate splitting the support with at most four positions in each half. For $k=8$ the required window count 4 is the ceiling of the average; for $k=7$ either 3 or 4 suffices. For smaller $k$ the same floor-or-ceiling argument applies. The checker joins 91,771 possibilities on one half with 123,841 on the other and expands the successful assignments by all 29 rotations. It recovers exactly the table and the same minimum witness. Thus a hypothetical reciprocal difference in a length-59 pair must use at least 14 positions. Whether any of these differences lifts to an actual pair is separate.

~~~sh
python3 -IB two-changes.py
python3 -IB reciprocal59.py
c++ -O3 -std=c++17 reciprocal59.cpp -o /tmp/reciprocal59
/tmp/reciprocal59
~~~
