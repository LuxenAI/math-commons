# Separation after reversing or relabeling either word

At periods **53 and 59**, any two rows of a ternary Legendre pair must differ at **three or more sites**, even after independently shifting, reversing and permuting the three digits in each row. In a pair-preserving alignment the [earlier lower bound](three-mixed.md) is four. This result allows the comparison with one row read backwards or with just its two nonreal phases exchanged. A relative decimation other than \(+1\) or \(-1\) is outside the bound.

## Which comparisons need a new proof?

A rotation of the phase alphabet preserves periodic autocorrelation. Conjugation or reversal alone conjugates it, and performing both together preserves it. Every permutation of the three phases is a rotation possibly followed by conjugation. Thus after such changes the problem reduces either to the established pair-preserving comparison or to comparing \(X\) with \(P=\overline Y\) for a genuine pair \(X,Y\).

Identical words in the latter comparison would be affine copies, excluded at [53](affine53-words.md) and [59](affine59-search.md). If one or two edits between \(X,P\) all exchange the same two labels, the third label occupies precisely the same positions in both words. Rotate that label to digit zero in each. It also occupies the same sites in \(X,Y\), and outside it the number of positions where \(X,Y\) agree equals the number of edits in \(X,P\). The [shared-color bound](common-color-phase.md) requires at least five.

There remains the case of two edits using different unordered pairs of labels. The two histograms each consist of \(h-1,h,h\), for \(p=3h-1\). Two distinct directed edges must form a path on the labels, since a shared source or shared destination would change its count by two. A common label permutation on \(X,P\) and a common affine change of positions normalize the edits to \(0\to1\) at position 0 and \(1\to2\) at position 1. On all other sites \(X,P\) coincide, with each digit occurring \(h-1\) times. We consider every possible choice of these exterior digits.

## Equal winding restricts the exterior

Write \(A,B,C\) for the exterior indicators of digits 0, 1, 2 respectively, each zero at the edited sites. The signed winding counts forward minus backward digit transitions, divided by three. A pair requires equal signed winding for \(X,P\). Changing a source label \(a\) to \(a+1\) changes the forward-minus-backward difference of an outgoing edge to \(b\) by \(3\mathbf1_{b=a-1}-1\); the incoming contribution has the opposite sign. At lag 1 the edge joining the two edits has unchanged digit difference, and the two remaining constants cancel. At all lags the winding condition becomes
\[
 C_s+A_{1+s}=C_{-s}+A_{1-s}.
\]
Let \(m=(p-1)/2\). At the opposed sites \((-j,1+j)\), \(1\le j<m\), let \(b_l,b_r\) be the middle memberships and \(K_j\) the number of zeros. The preceding equation is exactly the following three-state recursion. Begin at \(u_1=1\), impose \(K_j=u_j-b_l\), and pass to \(u_{j+1}=K_j+b_r\). At the final singleton \(m+1\), \(u_m=2A_{m+1}+B_{m+1}\). At an interior stage the digit-zero count minus the digit-two count is \((u_j-1)+(u_{j+1}-1)\). Including the singleton gives total difference \(2\sum_{j=1}^m(u_j-1)\), which must vanish.

Let \(k\) count pairs with \(b_l\ne b_r\). Their unordered set of radii determines when the state leaves 1 and when it returns. It must stay either at 0 or at 2 during each excursion from 1. Positive and negative excursion lengths must sum to the same total. A closed excursion starting at \(j\) and returning at \(l\) has length \(l-j\); a final unfinished one has length \(m-j\). Thus \(k=1,2\) are impossible. When \(k=0\), reflection interchanges the exterior digits 0 and 2 and fixes 1; including the edits gives an affine-copy comparison. The search also includes this case directly.

At an unchanged state 1 a pair of exterior digits is \(02\), \(20\) or \(11\). At an unchanged state 0 it is \(22\), and at an unchanged state 2 it is \(00\). At a transition, the digit assignments are forced by its direction. If the singleton is middle, count it once. The required number of \(11\) choices is then \((h-1-k-\mathbf1_{k\ \mathrm{even}})/2\). These rules are exact for winding and composition. They leave the ordinary lag-agreement equations to test.

## A binary equation for an entire set of radii

Use the primitive binary ring \(R=\mathbb F_2[Z]/\Phi_p\), with star reversing positions. At the two target primes it is a field because 2 is primitive. Work also with the free \(R\)-algebra on \(w^2+w+1=0\). Rotate the alphabets of \(X,P\) by minus one digit and still use \(Y\) for the pointwise conjugate of the rotated \(P\). In primitive coordinates \(J=0\) and, writing \(L=1+Z\),
\[
 X=A+w^2B+1+w^2 Z,\qquad
 Y=A+wB+w,\qquad D=X+Y=B+w^2L .
\]
The characteristic-two target is \(YD^\dagger=DX^\dagger\), where \(\dagger\) combines star and coefficient conjugation. Comparing the two basis coefficients gives
\[
 B^*A+(B+L)A^*=Z^{-1}B+LB^*+L,\qquad
 L^*A+LA^*=B+B^*+Z+Z^{-1}.
\]
The second equation also follows by reducing the integer winding condition. Set \(Q=B+ZB^*+L\). Multiply the first equation by \(L\) and add \(B+L\) times the second to eliminate \(A^*\). Using \(L^*=Z^{-1}L\) gives
\[
 \boxed{\quad LQ A=L(B+L)^2+L^2B+Q(ZL+B).\quad} \tag{1}
\]
Since \(L\ne0\), (1) together with the winding condition recovers both primitive equations. Every term of (1) has augmentation zero, so it can be tested directly modulo \(Z^p-1\). In a balanced physical pair the principal component of the binary correlation also vanishes.

The polynomial \(Q\) equals \(L\) plus the two site monomials for each of the \(k\) asymmetric pairs. Its endpoint coefficients are 1, and its coefficient at the reflection midpoint is 0. Hence it is neither zero nor \(J\), and it is a unit in \(R\). For a specified exterior middle mask \(B\) equation (1) determines \(A\) uniquely in \(R\); the zero endpoint fixes its physical lift. More generally, for fixed **unsigned radii** even the excursion directions can remain unknown. Both sides of (1) are affine linear in the binary masks \(A,B\) because squaring is additive. Switching an excursion's sign swaps its forced assignments, including the singleton if needed. Each choice at an unchanged state 1 can be represented by two binary switches from baseline \(02\); the simultaneous choice is discarded. This gives one binary linear system per set of radii.

The [native search](conjugate-two-polynomial.cpp) includes the parity of the signed-area and middle-count equations, enumerates the full affine solution space, and checks the allowed choices and the exact integer compositions. The involution \(X'_i=2-P_{1-i},\ P'_i=2-X_{1-i}\) on digit labels preserves the template and the target. It flips every excursion sign. Thus for \(k>0\) the first sign can be fixed and the counts doubled. Each surviving word is tested at the integer lag agreements of \(X,P\). Any success is also checked at every directed unequal-transition count. The agreement equations and equal winding together are the full physical pair test.

| Period | Signed geometries admitting balanced fills | Balanced words with equal winding | Passing the binary test and balance | Exact pairs |
|---:|---:|---:|---:|---:|
| 53 | 273,825,041 | 6,438,157,670,808 | 188,337 | 0 |
| 59 | 3,685,638,923 | 295,993,105,385,560 | 1,089,671 | 0 |

## Reproduction

The [53](conjugate-two-polynomial53.json) and [59](conjugate-two-polynomial59.json) receipts include every split count and all sixteen shards. The [receipt checker](conjugate-two-polynomial.py) counts signed walks independently by terminal state, area and number of free pairs for each shard, and checks the number of unsigned supports against binomial coefficients. Adding the supplied executable regenerates every shard. The [literal controls](conjugate-two-transfer.py) check winding equivalence, the polynomial inverse and the complete small binary and integer matches directly at 5 and 11. Direct enumeration at 17 gives six binary candidates at \(k=4\); all six fail an integer lag. A genuine length-five pair passes the complete pipeline.

A [second enumeration](conjugate-two-search.md) uses literal agreement counts modulo four and keeps the excursion signs fixed per geometry. Its column derivation uses the actual physical digit comparisons. Its [full 53 and partial 59 replay](conjugate-two-search-higher.md) agrees on every geometry count, physical filling count, balanced binary count and exact count for all eighteen classes at 53 and all thirteen classes through \(k=12\) at 59. Reproducibility and a different-owner review are separate steps.

~~~sh
D=$(mktemp -d)
c++ -O3 -std=c++17 -Wall -Wextra conjugate-two-polynomial.cpp -o "$D/binary"
python3 -IB conjugate-two-transfer.py --controls --period 59
python3 -IB conjugate-two-polynomial.py controls "$D/binary"
python3 -IB conjugate-two-polynomial.py replay conjugate-two-polynomial53.json --binary "$D/binary"
python3 -IB conjugate-two-polynomial.py replay conjugate-two-polynomial59.json --binary "$D/binary"
~~~
