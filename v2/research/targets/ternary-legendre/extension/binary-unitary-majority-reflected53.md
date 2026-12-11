# Reflected majority colors for the seven minimum-weight quotients at period 53

The [minimum-weight census](binary-unitary-53-census.md) gives seven quotient supports, each binary after removal of a global phase and a translation. For each support \(S\), consider a hypothetical ternary Legendre pair \(X,Y\) whose quotient in the characteristic-two cyclic ring is the indicator of \(S\). The search here marks one reflected 18-site color of the first row and allows all other colors in both rows to vary.

## Centering the marked majority color

Removing the monomial factor from the second word and applying a common site dilation fixes the normalized quotient. The principal value 1 makes the deficient letters of both normalized words agree. Applying a common alphabet permutation can name the marked majority color first and the deficient color second: a permutation of the three field letters is a phase multiplication or such a multiplication followed by field conjugation, which fixes a binary quotient. These operations preserve the pair equations. Thus either majority color can serve as the marked mask \(A\).

A reflection \(j\mapsto 2c-j\) preserving \(A\) fixes its centroid \(c=18^{-1}\sum_{j\in A}j\pmod{53}\). A common translation moves this center to zero without changing \(S\). The origin is absent: every other site occurs in an antipodal pair and the total size is even. Choose nine of the 26 pairs, giving \(\binom{26}{9}=3,124,550\) centered masks for each of the seven supports.

Form the corresponding mask \(B=S A\) by binary cyclic convolution. Physical output requires \(|B|=18\). Count all masks with this output size and keep the least bit mask under the dilation stabilizer of \(S\). The stabilizer is trivial on six supports and has order 13 on the fourth-power subgroup, where it acts freely since 13 does not divide 18. There is no restriction on the center or symmetry of \(B\).

| Support mask | Centered masks with output size 18 | Canonical cases |
|---:|---:|---:|
| 738835574146 | 89,682 | 89,682 |
| 8976818252114 | 89,640 | 89,640 |
| 81536280954894 | 90,106 | 90,106 |
| 97001837431075 | 89,648 | 89,648 |
| 140808433329410 | 89,734 | 89,734 |
| 175925667430658 | 89,531 | 89,531 |
| 796115423306754 | 89,713 | 6,901 |

The [enumerator](binary-unitary-majority-reflected53.cpp) uses the marked majority mask and its image directly. All 545,242 cases proceed to completion. The centered second-moment test for deficient sets is inapplicable to this inventory.

## Physical completion and directed lag tests

The unknown 17-site deficient mask \(F\) is supported on the 35 sites outside \(A\). Its image \(G=S F\) must avoid \(B\). The columns of this system of binary linear equations are \((j+S)\cap B\) for \(j\notin A\). Its row sum is zero because \(\langle SF,SA\rangle=\langle F,A\rangle=0\) for a binary unit. The physical kernel therefore has dimension at least 18. The image of the remaining mask is the complement of \(B\cup G\) since \(|S|\) is odd and the masks are disjoint. This accounts for every physical output with the marked colors.

Enumerate every kernel vector, keep \(|F|=|G|=17\), and count cyclic differences in both rows at each nonzero lag. The joint target is \((34,36,36)\). A surviving word receives a separate literal digit check. If the marked reflected color was originally in the second row, exchange the rows first: the inverse quotient has support \(-S\), in the same dilation orbit.

## Replay

Run from the extension directory. The [driver](binary-unitary-majority-reflected53.py) interleaves the seven inventories and checks the identities of the source and executable when resuming the same work directory. Use a fresh output filename for a new receipt.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 binary-unitary-majority-reflected53.cpp -o "$D/majority"
python3 -IB binary-unitary-majority-reflected53-control.py "$D/majority"
python3 -IB binary-unitary-majority-reflected53.py "$D/majority" run "$D/cases" "$D/results.json.gz"
~~~

The [independent control](binary-unitary-majority-reflected53-control.py) enumerates the choices using two blocks of 13 antipodal pairs, reconstructs each admitted output, and compares the full expanded inventory. For one representative per support it also splits the 35 free sites into 17 and 18 and joins their powersets on the forbidden output coordinates. This checks the kernel and per-lag counters through a different enumeration.
