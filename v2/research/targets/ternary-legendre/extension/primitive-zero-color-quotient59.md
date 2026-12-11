# A binary quotient for two singular rows at 59

The [projective census](singular59-census.md) now excludes the case of singular rows in a physical pair at 59. The conditional calculations below describe the local restrictions.

Suppose the rows of a period-59 ternary Legendre pair vanish modulo two at a common primitive factor. Rotate their alphabets separately to name each deficient letter 1, and write \(A,B\) for the binary indicators of their 19-site deficient classes. Then
\[
                         AA^*=BB^*
\]
in the binary cyclic ring, where star reverses the sites. In other words, the two sets have the same intersection parity at **every lag**. Moreover there is a unique **binary** unitary convolution operator \(U=B/A\) carrying the first row to the second over the four-element field. The order of \(U\) is divisible by the prime **3,033,169**.

## Reading both primitive values from the deficient mask

In the two primitive components use the notation of the [single-color reconstruction](primitive-zero-colors59.md). For the first row name the majority masks \(F,G\) in the order of the letters \(\omega,\omega^2\). At either primitive root, \(G=A+F\), so the row evaluates to \(\omega A+F\). At the singular factor, \(F=\omega A\). At the other factor, the square and nonsquare period values exchange places, and \(F=\omega^2 A\). The row value there is exactly \(A\). Its principal value is 1. The second row likewise has primitive values zero and \(B\), and principal value 1.

Reducing the pair norm equation modulo two gives \(AA^*=BB^*\) at the second primitive factor. Reversal implements the residue-field involution on these binary masks. Since \(\Phi_{59}\) is irreducible over the binary field, this single primitive evaluation determines the whole binary primitive component. The principal values already agree. Conversely, for two balanced singular rows at the same factor, this mask identity gives the pair norm identity modulo two at every factor. The integer lag equations still have to be checked.

The odd weight makes \(A\) and \(B\) units at 1, and their nonconstant binary masks are units at the binary primitive factor. Thus \(U=B/A\) exists in the full binary ring, has \(U(1)=1\), and satisfies \(UU^*=1\). Multiplication by \(U\) carries the three components of the first row to those of the second. Its value at the nonzero primitive component and at 1 establishes uniqueness among binary operators. It also sends each corresponding color mask to its counterpart, because it commutes with the two period convolutions and fixes the all-ones mask.

## Excluding the small subgroup

On the binary primitive field, reversal is the \(2^{29}\)-power map. The binary unitary group therefore identifies with the cyclic norm-one group of order
\[
                         2^{29}+1=3\cdot59\cdot3{,}033{,}169 .
\]
Write \(Q,N\) for the square and nonsquare indicators. In the full binary ring \(Q^2=N\), and \(Q^3=1\) by its primitive values and augmentation. The 177 products \(Z^a Q^e\) for \(0\le a<59\), \(0\le e<3\), form the subgroup of order 177. For \(e=1,2\), \(Q^e A\) is the complement of a majority mask and thus has size 39, whereas \(B\) has size 19. For \(e=0\), a shift relating the deficient masks would make the rows affine copies by the reconstruction, already [excluded at 59](affine59-search.md). Therefore the order of \(U\) must contain the remaining prime factor.

The same reasoning at period 11 gives a small-period distinction. Its group of binary norm-one operators has just \(2^5+1=33=3\cdot11\) elements, all in the shift and period subgroup. Thus any two balanced singular rows with matching deficient-mask parities must have translated deficient sets. Once their deficient letters and singular factor are fixed the rows themselves are translates. They cannot be a pair: their identical autocorrelations would require each physical row to have primitive energy 12, which vanishes modulo two at both primitive factors, forcing a constant row.

## Parities of the other four colors

For a majority class \(F=J+QA\) or \(J+NA\), binary cyclic convolution gives \(FF^*=J+AA^*\). Indeed \(Q^*=N=Q^2\), and both period masks have norm one and odd weight. Thus all four majority masks of a singular pair have the same overlap parities. Both deficient masks have the same parities as one another. All six masks still have to belong to distinct affine orbits.

One elementary consequence concerns comparisons after translations and reflections. If two sets with the same binary cyclic autocorrelation differ at exactly two sites, write them as \(S\cup\{r\}\) and \(S\cup\{s\}\). Cancelling their single-site diagonal terms gives
\[
       (Z^r+Z^s)\bigl(S^*+Z^{-r-s}S\bigr)=0.
\]
The first factor is nonzero at a primitive root. The second factor has even augmentation, so cancelling at the primitive factor and checking at 1 gives \(S=Z^{r+s}S^*\) in the whole ring. Reflection about \((r+s)/2\) therefore exchanges the two sets. Because translations and reflections preserve binary autocorrelation, any two *different* equal-size color classes among the six must still differ in at least four sites after arbitrary translations or reflections. The [distinct affine orbits](primitive-zero-colors59.md) exclude both distance zero and the single exchange.

The same cancellation works at the primitive factor for unequal sizes. In fact the [symmetric difference of any two distinct color classes](primitive-zero-mask-differences59.md) must have trivial affine stabilizer after independent translations or reflections.

## Replay

A [direct check](primitive-zero-color-quotient59.py) grouped the 55 balanced singular partitions of period 11 into five deficient-mask norm classes of size 11. It tested all 3,025 ordered comparisons. All 605 equal-norm comparisons, including 55 diagonal cases, have translated masks. None gave an exact pair. At period 59 the check multiplies all 177 shift-and-period operators into a physical 19-mask. Exactly the 59 shifts preserve its size. A separate unit of maximum order sends this mask to weight 31, illustrating the remaining physical constraint.

~~~sh
python3 -IB primitive-zero-color-quotient59.py
~~~
