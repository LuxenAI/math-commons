# Minimum distances between distinct color classes in the singular case at 59

In a period-59 ternary Legendre pair whose rows vanish at a common primitive factor modulo two, **any two distinct underlying color classes among the six differ at five or more sites**, even after independently translating or reversing the two masks. Equal-size classes differ at six or more sites. Thus the largest possible intersection is 16 for the two 19-site deficient classes and 17 for all other distinct classes. The bounds are necessary conditions. Their attainability is open.

## Marking an arbitrary color

Independently rotate the two alphabets to name the marked letter 1. For a binary marked mask $A$, write $x=|A|\bmod 2$. Write $Q,N$ for the square and nonsquare masks, $J$ for the all-ones mask and $*$ for reversal. Fix the singular factor with $Q(z)=\omega$. The [single-color reconstruction](primitive-zero-colors59.md) gives the three ordered masks
$$
 (A, QA+eJ, NA+fJ),\qquad f=1+x+e .
$$
If $x=1$ then $A$ is deficient and $e=f=1$. If $x=0$ then $A$ is a majority class and $e=0,1$ are the two possibilities. Simultaneous conjugation exchanges the two choices of primitive factor. Nonsquare dilation exchanges the periods and the primitive factors. Following it by simultaneous conjugation restores the chosen factor and exchanges $e,f$ in each row. The enumeration includes both corrections for a marked majority. Row exchange covers either ordering of an unequal-size comparison.

For a second marked mask $B=A+d$ of parity $y$, write $b,c$ for its two corrections. The three membership differences are
$$
 d,\quad Qd+(e+b)J,\quad Nd+(f+c)J.
$$
They XOR to zero. Wherever exactly two bits change, the unflipped mask must be absent in both rows. This is one affine equation in $A$ per changed site. At all sites the final three masks of each row must form a partition with sizes 19, 20, 20 in the order selected by their parities.

The six color masks have the same [primitive overlap norm](primitive-zero-mask-differences59.md). In the full binary ring this gives
$$
  A d^*+d A^*=d d^*+(x+y)J .
$$
On the primitive component, division by $d d^*$ yields $A/d+(A/d)^*=1$. For the nonzero proper differences here the full fibre of parity $x$ is
$$
 A=Qd+yJ+\sum_{i=1}^{29} c_i(Z^i+Z^{-i})d .
$$
The symmetric pairs form a binary basis of the degree-29 fixed field, and $y=x+(|d|\bmod2)$ fixes the principal lift. The [deficient computation](primitive-zero-close-colors59.md) proves the basis claim. Here the checker solves for the coefficients by the unflipped-mask conditions and independently solves the original norm, parity and unflipped-mask equations in all 59 positions. It exhausts each consistent fibre.

## Exhaustion through distance four

The columns use one affine representative for each difference, with both majority corrections counted individually. The accompanying [receipt](primitive-zero-marked-distance59.json) records the input, orbit size, reflection flag, consistency, nullity, filter counts and every successive directed-lag count. The 59-variable solve checks every rank and lift. The size filter requires both marked mask sizes. The physical filter enforces disjointness at every site. Balance additionally tests the remaining four sizes.

| Marked sizes | Distance | Difference orbits | Correction cases | Consistent | Lifts | Correct marked sizes | Physical | Balanced | Balanced with reflected difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 19, 20 | 1 | 1 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| 20, 20 | 2 | 1 | 4 | 2 | 32,768 | 4,004 | 10 | 4 | 4 |
| 19, 20 | 3 | 10 | 20 | 20 | 149 | 25 | 0 | 0 | 0 |
| 20, 20 | 4 | 140 | 560 | 372 | 1,129,172 | 384,264 | 758 | 386 | 386 |
| 19, 19 | 2 | 1 | 1 | 1 | 16,384 | 4,004 | 10 | 4 | 4 |
| 19, 19 | 4 | 140 | 140 | 62 | 282,162 | 52,698 | 258 | 138 | 138 |

The last two rows use the [separate deficient receipt](primitive-zero-close-colors59.json). Distinct classes cannot coincide because they belong to distinct affine orbits. For distances one through four, **every balanced lift has a reflected difference**. A reflected difference of equal-size primitive-norm-matched masks makes one a reflected translate of the other. The [difference theorem](primitive-zero-mask-differences59.md) excludes this for distinct classes among all six, including two colors from a single row. This establishes the distance and overlap bounds without treating a row as its own Legendre mate. Relative shifts preserve primitive norm and singularity. For a relative reversal, combine reversal with conjugation of that row to keep its singular factor and reverse the marked set.

For actual comparisons *across* the two rows the checker also tests the combined directed counts $(38,40,40)$ at all 58 nonzero lags, stopping each candidate at its first mismatch. Of the 386 balanced majority comparisons at distance four, 12 pass lag one, six pass both lags one and two, and none pass lag three. At majority distance two none pass the first lag. Integer lag tests are unnecessary for the same-row conclusion.

## Replay and controls

~~~sh
python3 -IB primitive-zero-marked-distance59.py --verify primitive-zero-marked-distance59.json
python3 -IB primitive-zero-close-colors59.py --verify primitive-zero-close-colors59.json
~~~

At period 11 the checker enumerates all balanced words with a specified deficient letter, evaluates them directly at the primitive factor, then marks each of the three colors of the 55 singular words. These 165 labelled choices provide a direct comparison of all balanced fibres. It also exhausts all $2^{11}$ binary inputs for every low-weight difference and every marked correction. The four distances have respectively 0, 2, 4 and 12 balanced representative lifts. A genuine period-11 pair passes every directed-lag test as a positive control.
