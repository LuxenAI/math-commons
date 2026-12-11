# Cancelling the windings when one deficient set has order-four symmetry at 53

Suppose the deficient color of one word of period 53 is invariant under an affine map of order four. In any ternary Legendre mate of that word, every color must have an asymmetric indicator under all reflections. The centers can differ. The result permits asymmetric words and arbitrary fillings outside the two selected classes. Pairs in which neither selected class has these symmetries remain open. [General constraints on runs](winding-construction.md)

## Geometry and frequencies

Translate each word independently to put its selected symmetry center at zero. An affine map of order four has a nontrivial slope and a unique fixed center. Its slope generates $\{1,23,-1,-23\}$ modulo 53. Its nonzero orbits are 13 quadruples. The deficient set $A$ of size 17 consists of zero and four such orbits, giving 715 masks. Common dilation of both words preserves the target. Thus the first mask can be chosen among 55 representatives (the rotation group on the 13 quadruples has prime order and acts freely on four-element subsets). Keep all 17- or 18-element reflection-symmetric second anchors $C$. A cyclic rotation of the three symbols can place each selected anchor at digit zero without changing its autocorrelation.

For each nonprincipal frequency the [two-color bound](winding-construction.md#a-four-term-convolution-bound-for-arbitrary-length) gives $9(a^2+c^2)\le432$, where the centered anchor transforms $a,c$ are real. The checker uses an outward grid. It can retain a false positive at this stage. Exactly 27 first-anchor classes pass the individual test. Across their 126,544,275 ordered choices of the second anchor, 593,996 pass this joint test.

## The signed integer equation

Let $B,F$ be the secondary-color indicators. The signed orientations of the opposed positions are $e_j=B_j-B_{-j}$ and $f_j=F_j-F_{-j}$, each in $\{-1,0,1\}$. Coordinates on an anchor are zero. The positively indexed variables, with their values extended to negative indices by antisymmetry, determine $B-B^*$ and $F-F^*$. The imaginary part of the summed autocorrelation is zero exactly when
$$
A(B-B^*)+C(F-F^*)=0.
$$
For positive lag $k$, the column of the integer system for $e_j$ is $A_{k-j}-A_{k+j}$; for $f_j$ replace $A$ with $C$. There are 26 rows. Equations on the negative lags follow by antisymmetry.

Gaussian elimination over a prime field expresses each pivot variable in terms of the free variables. Every integer solution must be on this list. Split the free variables into halves and enumerate all ternary assignments on each half. Join their contributions to two pivot coordinates at all nine possible signed target pairs modulo the prime, and check each remaining pivot is also $0,\pm1$. Recheck all original equations over the integers. Simultaneous reversal of both words replaces $(e,f)$ by $(-e,-f)$, so take one sign on the first nonzero free variable. If all free variables vanish then all pivots vanish as well. That pattern would make both entire words reflection-symmetric and is covered by the prior one-reflection exclusion. [Period-53 arbitrary-mate reflection result](replay53.md)

The direct elimination uses 65,521. The audit option uses 32,749 and the opposite variable order. The solver stops if it encounters pivots or a free dimension outside its supported range. Both computations cover the same 593,996 integer systems. There are 102 nonzero signed solutions across these systems after the sign normalization. Filling the center and enforcing an integral number of like-color site pairs leaves 50 orientation and size branches. In the more restrictive case where the second deficient set is also quartic-invariant, 1,646 geometries pass the Fourier test, and none has a nonzero integer winding solution.

## Physical completion modulo two

For one fixed signed solution, the two digits at a split pair are prescribed. At an unsplit opposed pair outside the anchor choose either two copies of the secondary digit or two of the third digit. The center digit, when free, is fixed by the prescribed cardinality modulo two.

In the cyclic ring over $\mathbb F_4$, let $\dagger$ reverse positions and conjugate digits, $\omega^2=\omega+1$, and let $b=B+B^*$ be the binary split mask. The field word for the first row is $\omega^2J+\omega A+B$. Toggling one unsplit site pair adds its symmetric binary mask $K$. The change to the autocorrelation modulo two is
$$
K^2+K(A+b).
$$
Indeed $J K=0$ for this two-site mask, the cross terms with $A$ add to $A K$, and those with $B$ to $b K$. These changes add over multiple toggles because their masks are symmetric and squaring is additive. The same formula holds with $C,F$ on the second row.

The integer combined autocorrelation is real for all fillings. If its agreement count is $M_k$ at lag $k\ne0$, its error relative to the target $-2$ is $3(M_k-34)/2$. Hence the baseline field residual is the binary parity of $(M_k-34)/2$. Solving for the toggles requires this residual to lie in the span of their columns. Every one of the 50 branches is inconsistent before enforcing the final subset sizes. The Python checker obtains the same columns by physically flipping digits and recounting directed differences. At period 11 the same signed-linear and filling pipeline gives four exact completions for the specified control anchors. One returned pair is `12010220201`, `00211221210`. Its directed differences sum to $(6,8,8)$ at every nonzero lag and the individual autocorrelations are nonreal.

## Replay and checks

From this directory, the full search can be divided into disjoint half-open intervals of the 55 normalized first-anchor indices. The audit mode also writes the orientation and baseline masks of every lift. The Python replay checks the reported counts and all 50 individual parity obstructions from the digits. Regenerating the enumeration verifies coverage. The archived 51-line certificate has SHA-256 `548609d9bef712bdc4374ef10afc8bfd5a664cdecbc8b1252e8cf4bcfdf65614`. [Full list of surviving orientations](winding-construction-lifts.txt)

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -Wall -Wextra -pedantic winding-construction-quarter.cpp -o "$D/quarter"
"$D/quarter" --control11
"$D/quarter"
"$D/quarter" --anchors 0 55
"$D/quarter" --anchors 0 55 --audit > "$D/lifts"
cmp "$D/lifts" winding-construction-lifts.txt
python3 -IB winding-construction.py --lifts winding-construction-lifts.txt
~~~
