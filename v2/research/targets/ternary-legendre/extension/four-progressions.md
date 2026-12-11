# Four changed positions in cyclic ternary Legendre pairs

<!-- digest -->
At lengths 53 and 59, the four differing positions of a ternary Legendre pair cannot lie in an affine eight-term arithmetic progression. This includes four consecutive changes for every starting point and every nonzero cyclic step. A separate norm test applies to every possible four-position support and rules out 1,905 of 4,213 balanced change templates at 53 and 2,258 of 5,264 at 59. The [full distance-four calculation](four-frontier-coverage.md) now excludes all supports at length 53. Cases remain at 59.
<!-- /digest -->

## Scope of the finite calculation

An affine progression with $m$ slots is $b+d\{0,1,\ldots,m-1\}$ in $\mathbb Z/p$, for $d\ne0$. The **affine diameter** of a support is the smallest $m-1$ for which it fits. A template specifies both the support and the four ordered letter changes. Each row below is a disjoint diameter tier. The two last columns count complete words that passed the parity, composition and first-two-lag conditions and were checked at all $p-1$ ordered lags. Every final count is zero.

| Minimum affine diameter | Support orbits per prime | Balanced templates per prime | Arithmetic exclusions (53 / 59) | Full joins at 53 | Full joins at 59 |
|---:|---:|---:|---:|---:|---:|
| 3 (four consecutive positions) | 1 | 25 | 11 / 11 | 99,758 | 883,990 |
| 4 | 2 | 64 | 11 / 11 | 337,645 | 3,289,525 |
| 5 | 4 | 128 | 22 / 22 | 629,863 | 6,216,441 |
| 6 | 5 | 181 | 94 / 87 | 580,223 | 7,019,612 |
| 7 | 9 | 309 | 168 / 152 | 827,614 | 9,703,196 |

The first seven support shapes are represented by $0123,0124,0134,0125,0135,0145,0235$, with digits denoting site indices. Diameter six adds $0126,0136,0146,0156,0236$. At that tier the inert-prime test excludes 91 templates at 53 and 80 at 59, followed by three and seven reciprocal-square exclusions respectively. The other 87 and 94 templates were searched directly with the rank filter. Diameter seven adds $0127,0137,0147,0157,0167,0237,0247,0257,0347$. Its arithmetic counts split into 149 inert and 19 square exclusions at 53, and 136 inert and 16 square exclusions at 59. The 21 completed orbits cover 46,852 of 292,825 labeled four-site sets at 53 and 58,174 of 455,126 at 59. All 707 balanced oriented templates within this geometric bound have been settled at each length. Independent shifts or phase rotations of the words may be applied before testing their distance, as may independent conjugate reversals and a common index dilation, since these preserve the pair equations.

## Accounting for orientations and balance

Write $X,Y$ for cyclic words with cube-root entries, $\omega^3=1$, and $J=1+Z+\cdots+Z^{p-1}$. Put $D=(X-Y)/(1-\omega)$ and $\kappa=-\omega$. At any change $D_s=\kappa^e$ with $0\le e<6$. For even $e$ the digits of $(X_s,Y_s)$ are $(e,e+1)\bmod3$, and for odd $e$ they occur in reverse order. As in the [three-change calculation](three-changes53.md), each word has letter counts $(h-1,h,h)$ up to order, $h=(p+1)/3$. Try each deficient digit of $X$. Subtract the four prescribed digits to get the common counts, check nonnegativity, then add the four prescribed digits of $Y$ and verify its composition.

Every four-support orbit has an image containing 0 and 1. Enumerate the two other sites, normalize in turn each ordered pair of sites to 0 and 1, and retain the least normalized tuple. From this tuple every affine image with minimum site 0 comes from moving one site to 0 and choosing a nonzero multiplier. Minimize the largest image coordinate, then minimize lexicographically. This gives 113 support orbits at 53 and 140 at 59, with maximum affine diameters 16 and 17 respectively. The program checks that their orbit sizes sum to $\binom p4$. For each support take the action of **its own** affine stabilizer on the four exponents. A common rotation, word swap and common alphabet conjugation act as $e\mapsto \pm e+c$; these transformations preserve complementarity and generate the claimed phase identifications. Minimizing the exponent tuple under these operations gives the template counts.

## Local norm exclusions

Let $U=X+Y$ and specialize at a primitive $p$th root. Complex conjugation on this specialization is the cyclic involution $T^\dagger(Z)=\bar T(Z^{-1})$. The pair equations imply
$$
 U U^\dagger=4(p+1)-3DD^\dagger.
$$
Two distinct consequences are used.

**Reciprocal binary differences.** Reducing the words modulo 2 gives $B=X+Y$ over $\mathbb F_4$. Its four nonzero coefficients have exponents $e+2\bmod3$. The pair equations give $YB^\dagger=BX^\dagger$. If $B^\dagger$ is a scalar times a monomial times $B$, and $B$ is invertible at all primitive roots, then $Y$ is a scalar conjugate reversal of $X$, up to a constant multiple of $J$. That constant is zero because $X$ uses every nonzero field element, whereas $Y$ has no zero digit. This implies the corresponding exact identity for the original roots of unity; see the [reflection argument](two-changes.md). The checker tests the reflected coefficients and computes $\gcd(B,\Phi_p)$ over $\mathbb F_4$. A common translation and phase rotation then make $Y=X^\dagger$: two is invertible modulo $p$ and squaring permutes the three phases. These normalizations preserve $DD^\dagger$. Now $U=U^\dagger$, so the displayed right-hand side must be a **square** at every specialization to $\mathbb F_q$ with $q\equiv1\pmod{3p}$. A receipt supplies $q$, a primitive $p$th root, a primitive cube root, an exponent, and the nonsquare residue checked by Euler's criterion.

**Inert primes for arbitrary supports.** Choose a proved prime $q\equiv-1\bmod 3p$, and $R=(\mathbb Z/q^2)[\omega]$. Modulo $q$ this is a field. Lift a primitive $p$th root by raising a representative from that field to $q^2$ in $R$; the verifier directly checks its order and $z\bar z=1$. For $1\le j<p$ set
$$
 H_j=4(p+1)/3-4-
 \sum_{a<b}\operatorname{Tr}\!\big(z^{j(s_b-s_a)}\kappa^{e_b-e_a}\big).
$$
Since $3H_j=U(z^j)\overline{U(z^j)}$, reduction to zero modulo $q$ forces $U(z^j)=0\bmod q$ in the residue field and then $H_j=0\bmod q^2$. A nonzero $H_j\equiv0\bmod q$ is a contradiction. The global scan tries every $q\le10^7$ in the stated residue class over the entire template catalog. A separate Python implementation proves the primality of each witness by trial division, reconstructs the lift, and checks each displayed nonzero residue. The JSON pins the SHA-256 of the deterministic witness stream. Counts from the global and short tests can overlap.

## Exact digit join

The remaining finite joins use a packed representation of the finite-field lag equations. At lag $l$, the two-bit right side is $[BB^\dagger]_l$, and the contribution from the unknown digits is
$$
 [XB^\dagger+BX^\dagger]_l=
 \sum_{s\in\mathrm{supp}(B)}(X_{s+l}\bar B_s+B_s\bar X_{s-l}).
$$
Packing all $1\le l\le(p-1)/2$ into one integer makes addition bitwise XOR. The lag-zero equation already holds for the prescribed edits; the negative lags are conjugates. Split the positions into two arcs, growing layers $\{c+i,c-i\}$ with $2c$ the outer support endpoints' sum. The arcs overlap on two layers. In each arc enumerate every allowed digit and check the lag coordinates as soon as they are fully assigned.

A joining key records the common digits in the overlap, the entire packed parity syndrome, the exact digit counts of $X$ and the digit-difference counts 0 and 1 of $X,Y$ at lags 1 and 2. For disjoint accounting the first arc owns all its sites and all lag edges both of whose endpoints it contains; the second owns the rest. The program checks that every second-owned edge has both endpoints inside the second arc. A second-arc syndrome request XORs the target, its own contribution, and the duplicated overlap contribution. Equality in the full joining key therefore enforces precisely the global conditions above. Every hash collision is resolved by comparing every key field. Each joined word is checked against $(2h-2,2h,2h)$ combined digit differences at all nonzero ordered lags. This last check directly verifies the original pair equations.

The optional rank test gives a stronger intermediate filter with exactly the same joined words. Subtract all fixed-site contributions from the parity target. For every unassigned site the three contributions are the nonzero input values of an $\mathbb F_2$-linear map, so their span is generated by the first two. The residual syndrome must lie within the combined span of the unassigned columns. Build a basis first from all outside-arc unknown columns, then insert the arc layers from last to first, extending whenever a column is independent. In these coordinates the span remaining at any depth is the first $r$ basis vectors. Checking that all higher coordinates are zero is necessary for every completion. The complete key and final integer verification remain the same in either mode.

## Replay

~~~sh
c++ -O3 -std=c++17 -Wall -Wextra -pedantic four-progressions.cpp -o /tmp/four-progressions
python3 -IB four-progressions.py --controls /tmp/four-progressions
python3 -IB four-progressions.py --check /tmp/four-progressions
python3 -IB four-progressions.py --replay /tmp/four-progressions --p 53 --shape 0123
~~~

Omit the last two selectors to replay all the completed finite joins. The [per-template receipt](four-progressions.json) gives the seam and the counts of partial left words, partial right words, complete joins and true pairs. Small controls independently enumerate the unchanged digits at lengths 5 and 11, compare every returned word and join count, exercise both parity filters at different cuts, and check the square test never rejects an actual pair. Six genuine length-5 pairs are recovered across the three short shapes. One example on $0123$ has phase changes $0,1,4,3$ and words $02112,11202$.
