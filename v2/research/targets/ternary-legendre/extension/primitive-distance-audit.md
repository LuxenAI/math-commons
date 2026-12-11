# Quaternary quadratic-residue codes at 53 and 59 and the shapes of short differences

The odd-like codes have parameters **[53,27,15] and [59,30,14]** over the four-element field. Both minima follow from published extended-code distances. We independently recover them using quadratic-residue information sets and supply a word attaining each distance. At 59 every minimum word is conjugate-reciprocal up to a translation and scalar. The existing completion obstruction therefore implies that **any nonzero primitive-zero difference between the words of an actual ternary Legendre pair at 59 must have weight at least 15**, with no assumed symmetry. The primitive-unit branch remains open. [Completion obstruction](reciprocal59-completion.md)

## What was already published

Erwin Hendradi’s 2007 Eindhoven MSc thesis *Lower bound on the minimum distance of cyclic codes*, Table 6.3 on printed page 76 (PDF page 85), shows the defining coset representative 1 in both rows and a bare 13 under the heading $d$ at both lengths. The rendered page has no inequality or footnote at either entry. The separate BCH, HT, Roos, shift and QR columns contain other numbers. Since 4 generates the squares in both cases, the defining set is exactly one primitive Frobenius orbit. The two 13s are lower bounds numerically but disagree with the minima identified by the table caption. We found no explanation of how these entries were obtained. PDF SHA-256 `41936faabe0796aa425c10b9556dc974422649e4d9a5f20a2aa711bf071a7d91`. [Original table](https://pure.tue.nl/ws/portalfiles/portal/47041302/631514-1.pdf#page=85)

P. Gaborit and A. Otmani, *Experimental constructions of self-dual codes*, **Finite Fields and Their Applications** 9 (2003), 372–394, report extended GF(4) QR distances 16 at length 54 and 15 at length 60. Section 9, Table 13 in their author-hosted preprint gives both as completed computations. The text also identifies length 54 as a correction to an earlier table in Karlin, Bhargava and Tavares (1978). The authors’ tables separately identify the former code as Hermitian self-dual and the latter as Euclidean self-dual. Author-preprint SHA-256 `c69e4477a382a7713a0fb466e1a1db946a2778c2c85880c3eeb62119b9cbdfaf`. [Article](https://doi.org/10.1016/S1071-5797(03)00011-X) · [Author preprint, PostScript](https://www.unilim.fr/pages_perso/philippe.gaborit/SD/sd-fin.ps) · [Hermitian table](https://www.unilim.fr/pages_perso/philippe.gaborit/SD/GF4H/GF4H.htm) · [Euclidean table](https://www.unilim.fr/pages_perso/philippe.gaborit/SD/GF4E/GF4E.htm)

Puncturing the extension in its parity coordinate gives the odd-like code. The extended QR code is transitive on coordinates by the Gleason–Prange theorem. A minimum word can therefore be moved so a nonzero coordinate is punctured. The lower bound follows since puncturing decreases weight by at most one. At 53, Zurel et al., *High-threshold magic state distillation with quantum quadratic residue codes*, also give the expurgated [53,26,16] weight enumerator in Table 4 and the corresponding quantum distance 15 in Table 1. Their proof of Theorem 2 identifies the Hermitian dual of the expurgated code with the odd-like code here. [Transitivity and puncturing, §3.2](https://mzurel.github.io/files/papers/Quantum_Sci._Technol._11_045052.pdf#page=11) · [Weight enumerator](https://mzurel.github.io/files/papers/Quantum_Sci._Technol._11_045052.pdf#page=32)

## An independent finite proof

Let $Q\subset\mathbb F_p^\times$ be the nonzero squares and $J=1+Z+\cdots+Z^{p-1}$. The checker verifies that 2 has order $p-1$, so $J$ is irreducible over the binary field. In the resulting field let $z$ be the residue of $Z$. Write $q(Z)=\sum_{i\in Q}Z^i$. Since 2 is a nonsquare and $J(z)=0$, $u=q(z)$ satisfies $u^2=u+1$. For digit polynomials $a,b$ over the binary field, the word $a+u b$ vanishes at $z$ exactly when $a+q b$ in the binary *cyclic* ring is zero or $J$. This is the odd-like code $C$. Its other primitive-factor choice is equivalent by conjugating digits.

A binary spanning list is $J$ and the $p$ cyclic shifts of $q+u$. Any $b$ can be chosen, and the two possible values of $a$ differ by $J$. Thus the dimension over GF(4) is $(p+1)/2$. The enumerator reduces that list over GF(4), pivoting the nonzero squares first and then 0. It checks that $I=Q\cup\{0\}$ is an information set, that the identity appears in its columns, and that all resulting basis vectors and their scalar multiples meet the syndrome. This construction needs no predetermined GF(4) generator polynomial or consecutive-coordinate information set.

Every affine permutation of the positions acts on the code supports. Translations preserve each primitive zero. For a square multiplier, multiplying exponents preserves the orbit of $z$ under fourth powers. For a nonsquare multiplier, additionally squaring the digits preserves membership: it suffices to check multiplier 2, where the whole polynomial value is squared.

For a support $S$ of size $0<w<p$, put $c_t=1_{t\in S}$, and let $L_t=\sum_{j\in S}\chi(j-t)$ for the quadratic character with $\chi(0)=0$. The intersections with the two affine images of $I$ centered at $t$ have sizes $(w+c_t\pm L_t)/2$. The diagonal sum of $\chi(j-t)^2$ is $p-1$; for distinct $i,j$ the sum of $\chi(i-t)\chi(j-t)$ is $-1$, since $(i-t)/(j-t)$ runs over every element except 1 as $t\ne j$ varies. Hence
$$
\sum_t L_t^2=w(p-w).
$$
If both intersections were at least $r+1$ at every center, $g=w-2(r+1)$ would have to be nonnegative at centers outside $S$, and
$$
w(p-w)\le (p-w)g^2+w(g+1)^2 .
$$
The code checks this obstruction at every claimed weight. For $r=6$ it covers all weights through 17 at both primes. For $r=7$ it covers through 19. Consequently every target word can be transformed to have at most $r$ nonzeros in $I$. We enumerate the support of its nonzero information digits, scale its first such digit to 1, assign all remaining nonzero digits and compute the unique codeword. There are exactly $\sum_{j=1}^r \binom{|I|}{j}3^{j-1}$ candidates. A zero information word gives only the zero codeword.

| Length | Radius | Candidates | Minimum | Attaining word in increasing position, digits $0,1,u,1+u$ |
|---:|---:|---:|---:|---|
| 5 | 3 | 21 | 3 | `01210` |
| 11 | 6 | 1,365 | 5 | `01100003302` |
| 53 | 6 | 78,970,815 | 15 | `01301000300000100022100200020030002000010000300000200` |
| 59 | 6 | 156,608,121 | 14 | `31000030000001000020003030000000202000300001000000200001200` |

The first two runs exhaust their whole codes up to scalars. A second program obtains the defining polynomial directly as the monic polynomial gcd of $J$ and $q+u$ over GF(4), then checks the four witnesses by polynomial division.

## Every short primitive-zero word up to affine symmetry

For each captured word shift its support centroid to zero. This is unique because $p\nmid w$. Under all position multipliers, conjugating the alphabet when the multiplier is a nonsquare, and all three global scalars, keep the least pair of binary digit masks. Each centered orbit gives $p$ translates for each of its distinct words. To test conjugate-reciprocity, compare with each scalar multiple of the conjugate reversal centered at zero. A different reflection center would move the support centroid, so the test exhausts every center. All counts below apply to one primitive factor. Their union over the two factors doubles the counts of labeled words since a word of weight between 1 and $p-1$ cannot vanish on both.

| Weight | 53 orbits / words | 59 conjugate-reciprocal orbits / words | 59 other orbits / words |
|---:|---:|---:|---:|
| 14 | 0 / 0 | 1 / 5,133 | 0 / 0 |
| 15 | 10 / 82,680 | 1 / 5,133 | 3 / 30,798 |
| 16 | 26 / 196,365 | 1 / 5,133 | 5 / 51,330 |
| 17 | 62 / 504,348 | 2 / 10,266 | 26 / 266,916 |
| 18 | 122 / 1,008,696 | 12 / 61,596 | 76 / 780,216 |
| 19 | 6,758 / 55,643,640 | 6 / 30,798 | 433 / 4,445,178 |

All 6,978 length-53 orbits in this table lack conjugate-reflection symmetry. Every length-53 count can be checked directly against the published shortened enumerator. At even weight $j$, let $A_j$ count the extended words. Hermitian self-orthogonality makes all extended weights even. Coordinate transitivity gives a fraction $(54-j)/54$ of these words with the punctured coordinate zero: this is exactly the shortened mass $B_j$ relative to $A_j$. The contributions to the punctured distribution are $B_j$ at weight $j$ and $j B_j/(54-j)$ at weight $j-1$. The three published entries used here are $B_{16}=196365, B_{18}=1008696, B_{20}=94594188$. At 59 the symmetric bins agree with the independently enumerated centered reciprocal code. [Published 53 weights](https://mzurel.github.io/files/papers/Quantum_Sci._Technol._11_045052.pdf#page=32) · [59 reciprocal spectrum and its dual check](reciprocal59-code.md)

## Implication for actual mates

For a pair let $D=X+Y$ after reduction to GF(4). Suppose $D\ne0$ vanishes at a primitive factor at 59. All its weight-14 possibilities, even allowing arbitrary support and symbols, lie in the orbit already excluded by the mod-eight completion check. The second verifier matches the published weight-14 orbit representative directly. The higher-weight symmetric bins through weight 19 are also covered by the earlier completion. All group operations used to collect the orbits preserve pair existence: the two words undergo the same decimation, translation, and phase multiplication; global coefficient conjugation preserves their required real autocorrelation sum. This leaves the following three asymmetric weight-15 masks. The two mask integers encode the polynomials $a,b$ used above.

| $a$ | $b$ | Counts of missing letters $1,u,1+u$ | $D(1)$ |
|---:|---:|---|---|
| 111820669440 | 46443646220763649 | 4, 8, 3 | $1+u$ |
| 158984209152 | 144117623523672064 | 5, 5, 5 | 0 |
| 1657925847424 | 9906681036928 | 4, 4, 7 | $1+u$ |

The deficient letter is the uniquely less frequent letter of a balanced word. The field sum of the word equals its deficient letter at 59. Thus a zero $D(1)$ means that the two deficient letters agree. All five asymmetric orbits at weight 16 have $D(1)=0$. A word occurring in the ambient code supplies only a candidate difference. [Physical completion and its scope](reciprocal59-code.md#exact-completion-results)

At 53 there is an additional restriction. At a primitive zero of a nonconstant $D$ its conjugate reversal $D^\dagger$ is nonzero because the dagger swaps the two primitive factors. If both factors vanished, $D$ would be constant across the positions. The pair equation $YD^\dagger=DX^\dagger$ gives $Y=0$ at that factor and hence $X=0$ there as well. Both words then have even winding at every lag. A nonzero constant $D$ cannot occur between full-color words, since adding its common digit to $X$ would create a zero in $Y$. Thus all primitive-zero differences at 53 belong to the even-winding branch, regardless of their weight. Ordinary sparse differences can be primitive units at either prime. [Pair equation](two-changes.md) · [Even-winding tests](even-windings53.md)


## Replay

From this directory, the following commands use a C++17 compiler and standard-library Python. The C++ modes regenerate the orbits from the information sets. The Python check tests supplied orbit rows for polynomial membership, exact orbit size, centroid, canonicalization and reciprocity. It also compares the 53 bins with the published distribution and the 59 reciprocal bins with the earlier enumeration.

~~~sh
D=$(mktemp -d)
c++ -std=c++17 -O3 -Wall -Wextra -pedantic primitive-distance-audit.cpp -o "$D/audit"
"$D/audit"
"$D/audit" --orbit53 > "$D/c53"
"$D/audit" --orbit59 > "$D/c59"
python3 -IB primitive-distance-audit.py --catalog53 "$D/c53" --catalog59 "$D/c59"
shasum -a 256 "$D/c53" "$D/c59"
~~~

Full-catalog stdout SHA-256 at 53 is `604ec4687fc0bd3b0cf50b23777d9ad793f17b7a27b13f98dbb80dd62888b786`. At 59 it is `2b1016895adee80624f1f65b4a472ff717756e15dc47e76da4ea46226a660fdf`. The radius-seven runs enumerate 726,344,685 and 1,640,706,321 normalized information assignments, respectively.
