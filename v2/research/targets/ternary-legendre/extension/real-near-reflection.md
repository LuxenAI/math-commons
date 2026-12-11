# How close can a real component be to its own reflection?

A period-59 word whose periodic autocorrelations are real and which could occur in a ternary Legendre pair differs from **each** of its ordinary positional reflections in at least **twelve positions**. With a reflection center fixed, this means at least six opposed pairs carry unequal letters. A separate [reflection theorem](replay59.md) covers zero unequal pairs. The proof below covers one through five and allows the mate to be arbitrary. The same calculation at 53 gives an independent restriction on individual words.

## The skew of each color

Translate the reflection center to zero at an odd prime \(p=3h-1\). With \(Z^p=1\), use \(A_i=\sum_{x:\,w_x=i} Z^x\) for the color indicators and \(U_i=A_i-A_i^*\), where \(Z^*=Z^{-1}\). Relabel the deficient color as 0. The sizes are \(h-1,h,h\). Conservation of each color along a cyclic shift shows that the three directed color imbalances coincide. Therefore reality at every shift is equivalent to \(A_iA_j^*=A_jA_i^*\) for any one pair of distinct colors, and equivalently
\[
 A_i U_j=A_j U_i
\]
for every two colors. If \(U_i=0\) for one color, all \(U_j\) vanish. Indeed \(A_i(\zeta_p)\ne0\) because its coefficients are nonconstant and \(\Phi_p=1+\dots+Z^{p-1}\). A zero \(U_j(\zeta_p)\) then forces every coefficient of \(U_j\) equal, and its constant coefficient is zero. This rules out exactly one unequal opposed pair.

Write \(m_i=\sum_{x:\,w_x=i}x\bmod p\). At \(Z=1\) the derivative of \(U_i\) is \(2m_i\) modulo \(p\). The preceding identity gives \(|A_i|m_j=|A_j|m_i\bmod p\). In particular \(m_1=m_2\). For a pattern of unequal opposed pairs with digits \(a_j,b_j\) at \(j,-j\), this last condition is
\[
 \sum_j j\bigl(s(a_j)-s(b_j)\bigr)=0\bmod p,\qquad (s(0),s(1),s(2))=(0,1,-1).
\]
All equal opposed pairs and site zero contribute zero. Every individual coefficient is one of \(\pm1,\pm2\), so all but one chosen site and the oriented digits determine the last site.

## Two unequal pairs give an explicit shape

The two exchanges must involve all three colors, or a color would have \(U_i=0\). The two colors appearing in exactly one exchange have size ratio equal modulo \(p\) to the ratio of their oriented positions. They cannot have equal size, since their sites would then coincide up to sign. Call the size-\(h\) singleton-exchange color \(B\) and the size-\(h-1\) color \(C\). Scale positions so \(U_B=Z-Z^{-1}\). Because \((h-1)/h=-2\bmod p\), the other skew satisfies \(U_C=-(Z^2-Z^{-2})\). Hence
\[
   C=J-(Z+Z^{-1})B .
\]
Indeed the two sides agree at a primitive root by skew cancellation, and their sizes agree since \(2h+(h-1)=p\).

Thus \(B+1\) and \(B-1\) are disjoint and cover the complement of \(C\). Every member of \(B\) has exactly one neighboring member of \(B\), since \(B\) and \(C\) are disjoint. The set \(B\) consists of adjacent pairs separated by gaps of at least two. It contains \(1\) and excludes \(-1\), with all other memberships symmetric. If site 2 were present, so would \(-2\). The latter would need neighbor \(-3\), forcing 3 and contradicting the ban on distance two from 1. This proves the forced adjacent pair \(\{0,1\}\) for both target primes.

At 53 the remaining eight adjacent pairs consist of four reflected pairs of blocks. Their positive representatives lie in \([4,25]\). At 59 one more block occupies the opposed end sites \(\{29,-29\}\), since the total number of blocks is even. Four representative blocks lie in \([4,26]\). In an interval of length \(L\), four length-two blocks separated by at least two empty sites have \(\binom{L-10}{4}\) placements, giving 495 and 715 respectively. All are real words, as also follows from the displayed formula for \(C\). None satisfies the necessary Fourier ceiling at its prime.

## Reconstruction and exhaustive check

Normalize one unequal pair to radius one by dilation. The [pattern generator](real-near-reflection.py) enumerates increasing positive radii and every ordered pair of unlike digits, uses the first-moment equation for the last radius, and accounts for dilation and exchange of colors 1 and 2. The single center digit is forced by the three parities of the remaining counts. Every actual pattern occurs. Real rows can have multiple reflection centers, so counts here are indexed by a chosen center and normalized pattern.

Reduce the skew equation modulo two. At both 53 and 59 the order of two modulo \(p\) is \(p-1\), as the [enumerator](real-near-reflection.cpp) checks. Hence \(\Phi_p\) is irreducible over \(\mathbb F_2\). Each color involved in an unequal opposed pair has a nonzero skew modulo \(\Phi_p\). For fixed skews and one completed binary indicator \(A_i\), the second indicator is uniquely specified in the primitive factor by \(A_j=A_i U_j/U_i\). Its size parity specifies the trivial factor. The third color is the complement of the first two.

The implementation chooses the class with the fewest possible symmetric fillings. Two half-lists of opposed sites are indexed by size and binary agreement on all prescribed sites. Each join yields a first color, its reconstructed second color and therefore an entire word. Exact disjointness, size and all integer skew equations follow. For a real word with \(e(s)\) matches at lag \(s\), its power at frequency \(j\) is
\[
 p+\sum_{s=1}^{(p-1)/2}(3e(s)-p)\cos(2\pi j s/p).
\]
Every pair has individual powers at most \(2(p+1)\). Rationally certified cosine grids and an outward error of \(\sum_s|3e(s)-p|/2^{24}\) preserve borderline candidates. [Cosine grid proof](winding-construction.md#complete-single-color-check-up-to-four-runs)

| \(p\) | Unequal opposed pairs | Normalized patterns | Matched binary assignments | Correct sizes and disjoint | Integer-real rows | Pass power |
|---:|---:|---:|---:|---:|---:|---:|
| 53 | 2 | 1 | 735,471 | 495 | 495 | 0 |
| 53 | 3 | 71 | 4,790,590 | 20,296 | 4,241 | 0 |
| 53 | 4 | 2,531 | 51,803,032 | 104,830 | 11,759 | 0 |
| 53 | 5 | 68,529 | 352,128,772 | 789,370 | 12,344 | 0 |
| 59 | 2 | 1 | 4,686,825 | 715 | 715 | 0 |
| 59 | 3 | 80 | 34,051,181 | 55,535 | 5,931 | 0 |
| 59 | 4 | 3,238 | 419,406,758 | 386,625 | 22,333 | 0 |
| 59 | 5 | 99,699 | 3,246,202,760 | 3,411,857 | 30,110 | 0 |

At 5 and 11, literal enumeration checks the fillings inside each selected pattern. A second control exhausts all balanced digit words, computes integer autocorrelations and compares the complete set of occurring patterns under all units. The period-5 two-exchange control and the period-11 three-exchange control both retain real rows within the Fourier bound.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -Wall -Wextra -pedantic real-near-reflection.cpp -o "$D/near"
python3 -IB real-near-reflection.py "$D/near" --period 5 --splits 2 --controls
for k in 1 2 3 4 5; do python3 -IB real-near-reflection.py "$D/near" --period 11 --splits "$k" --controls; done
for p in 53 59; do for k in 2 3 4 5; do python3 -IB real-near-reflection.py "$D/near" --period "$p" --splits "$k"; done; done
~~~
