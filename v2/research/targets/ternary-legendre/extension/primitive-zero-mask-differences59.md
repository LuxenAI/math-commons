# Asymmetry of differences between color masks in the singular case at 59

Suppose a period-59 ternary Legendre pair is singular at a primitive factor over the four-element field. Take any two distinct color classes among its six, translate or reflect each independently, and form their symmetric difference. **This difference has trivial affine stabilizer.** The result covers two colors of different sizes, two colors of one row, and colors of different rows.

Write \(M,T\) for the two aligned masks, with \(M^*\) denoting reversal. At the binary primitive factor their overlap norms agree, even when the two colors have different sizes. For deficient masks this is the [binary quotient identity](primitive-zero-color-quotient59.md). The primitive value of any majority mask is \(Q\) or \(N\) times the value of the deficient mask, where \(Q,N\) are the nonzero square and nonsquare indicators. These multipliers have norm one. Translations and reflections preserve the overlap norm as well. The [single-color reconstruction](primitive-zero-colors59.md) shows that the six classes belong to distinct affine orbits. Therefore \(D=M+T\) is nonempty, and \(|D|\le40\) makes it proper.

## Reflections

For any two binary masks with equal primitive overlap norms, suppose \(D\) is nonempty, proper and fixed by \(j\mapsto t-j\). In the primitive field write \(m,b,d\) for the three mask values. Since \(d^*=z^{-t}d\), expansion of \(mm^*=bb^*\) with \(m=b+d\) gives
\[
                         d(z^{-t}b+m^*)=0.
\]
The binary cyclotomic polynomial is irreducible, so \(d\ne0\). Hence \(b=z^tm^*\). Lifting from the primitive component, \(T\) is either the reflected image of \(M\) or its complement. For distinct classes the first possibility contradicts the separation of their affine orbits. The complement would have size 39 or 40, exceeding either color size.

A consequence used below needs no distinct-orbit assumption. Two masks of sizes 19 and 20 with equal primitive overlap norms can never differ in a single site. A singleton is reflected, whereas a reflected image has the original size and its complement has size at least 39.

## A subgroup of odd order

Every affine symmetry of \(D\) fixes its centroid because \(0<|D|<59\). Translate both masks to move this centroid to zero. The stabilizer is then a subgroup of the multiplicative group of order 58. Every even-order subgroup contains the reflection \(-1\). The only other nontrivial subgroup has order 29, with nonzero orbits precisely the squares and nonsquares. Apart from the already excluded constant or reflected masks and the cases of size above 40, the only invariant differences are
\[
                        D\in\{Q,N,1+Q,1+N\}.
\]

At the primitive factor, these four masks have value \(q\) or \(q^2\), where \(q=Q(z)\) has order three. Multiplication by one of the two periods therefore sends \(d\) to 1. Select this same multiplier for each of \(M,T\). By reconstruction there is an actual companion color in each aligned partition with the indicated primitive value. Their difference has primitive value 1, so it is a singleton or the complement of a singleton. A difference of size 58 is impossible for two colors of at most 20 sites. A difference of size one would require opposite size parities, hence sizes 19 and 20, which the preceding argument excludes. This rules out the subgroup of order 29.

## The norm determines the multiplier up to sign

For **every** 19- or 20-site mask $A$ at period 59, its primitive overlap
norm $AA^*(z)$ has degree exactly 29 over $\mathbb F_2$. This conclusion
requires no singularity or pair assumption.

Write $n_d=|A\cap(A+d)|$ and $w=|A|$. The binary coefficients at opposite
differences agree. If they were constant on all 58 nonzero differences,
their common parity would equal $\binom{w}{2}\bmod2$, since one
representative of each of the 29 sign classes counts every unordered pair
once. The two counts are 171 for $w=19$ and 190 for $w=20$. In both
cases this parity equals the central coefficient $w\bmod2$. The entire
binary overlap mask would then be $J$ or zero. Both vanish at $z$, whereas
$A(z)$ and $A^*(z)$ are nonzero by irreducibility.

As 2 generates the units modulo 59, squaring at the primitive factor acts
as dilation by 2. Applying 29 squarings reverses positions. Thus
the norm lies in $\mathbb F_{2^{29}}$. If it were fixed by any multiplier
other than $\pm1$, that multiplier would cycle through all 29 sign classes.
A primitive equality of two dilates of the overlap mask lifts to an actual
mask equality: the dilates have the same augmentation, and adding $J$
changes the augmentation. The resulting constant parity is impossible by
the preceding count. The multiplier stabilizer is therefore exactly
$\{1,-1\}$, and the Frobenius orbit has size 29, proving the degree.

In a singular pair, all six colors start with this same primitive norm.
After independent affine site changes, their norms agree exactly when
their multipliers agree up to sign. One norm comparison can therefore
determine the relative multiplier up to reversal before testing
translations. Across the six distinct affine orbits, the $6\cdot59\cdot58=20{,}532$ images
split into 29 norm classes, each containing
$6\cdot59\cdot2=708$ masks. The difference theorem above applies to
distinct underlying colors within each class after a common dilation.

## Controls

At period 11, a [direct check](primitive-zero-mask-differences59.py) groups all masks of sizes 3, 4, 7 and 8 by primitive overlap norm. Among pairs within each group with a nonzero proper reflected difference, it finds 5,280 reflected-image and 5,280 reflected-complement cases. These are all the outcomes. At period 59 the check multiplies every translated exceptional mask by both periods and confirms the singleton or complementary case at all 59 centers. It also tests the multiplier stabilizer and Frobenius degree on all 495 masks of sizes three and four at period 11 and on the three colors of the explicit singular-row fixture at 59.

~~~sh
python3 -IB primitive-zero-mask-differences59.py
~~~
