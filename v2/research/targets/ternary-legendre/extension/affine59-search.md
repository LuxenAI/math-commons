# Exact peak Hamming autocorrelation at length 59

<!-- digest -->
Among all cyclic words of length 59 on three symbols, the smallest possible maximum number of agreements with a nontrivial shift is **20**. A word attaining 20 is given below. A complete finite search excludes 19. Consequently **no ternary Legendre pair of length 59 consists of affine copies**, even allowing a symbol permutation. Two unrelated words might still form a pair.
<!-- /digest -->

## From a bound to one composition

Let $M(s)=\#\{i:w_i=w_{i+s}\}$ for indices modulo 59. For symbol counts $n_0,n_1,n_2$,
$$
 \sum_{s=1}^{58} M(s)=\sum_{i=0}^2 n_i(n_i-1)\ge19\cdot58 .
$$
Moving one symbol from a class of size at least two more than another decreases the sum. Thus equality requires counts $(19,20,20)$ up to a permutation. A peak at most 19 forces equality and $M(s)=19$ for all $s\ne0$. This applies also to words that omit one of the symbols. In design terminology the equality case would partition the cyclic group of order 59 into three blocks of sizes 19,20,20, with each nonzero difference occurring 19 times within blocks.

For a pair of affine copies the [agreement argument](affine59.md#the-reduction-to-constant-agreement) gives $M(s)-19=-(M(us)-19)$ for a unit $u$ modulo 59. Since $u^{29}=\pm1$ and $M(-s)=M(s)$, equality at every shift follows. Thus ruling out the single constant-agreement word suffices for all affine-copy pairs, without an assumption on either word's own symmetry.

## The exact modular search space

Normalize the small class to digit zero and write $f(Z)=\sum_{i=0}^{58}w_iZ^i$ over $\mathbb F_3$, $J=\sum_{i=0}^{58}Z^i$. Then $f(1)=0$. Squaring a digit difference modulo three detects inequality. The [cyclic correlation identity](../length38/README.md#the-modular-constraint) gives the necessary condition
$$
 f(Z) f(Z^{-1})=20(1+J)\quad\bmod Z^{59}-1 .
$$
For a primitive 59th root $z$ over $\mathbb F_3$, the order of 3 modulo 59 is 29. The two Frobenius orbits of nonidentity roots are exchanged by inversion. Thus evaluation at $1,z,z^{-1}$ identifies the group ring with $\mathbb F_3\times F\times F$, $F=\mathbb F_{3^{29}}$. The solutions have coordinates $(0,\alpha,-1/\alpha)$, with $\alpha\in F^\times$. No other projection of a word is lost. The principal-coordinate equation holds since $20(1+59)=0$ in this field.

Use the quadratic character of the indices modulo 59 as the seed $f_0$, with $f_0(0)=0$ and $-1$ represented by digit two. Its coefficient correlation is 58 at zero and $-1$ elsewhere before reduction modulo three. For a nonzero shift the latter follows by summing the quadratic character of $j/(j+s)$, which runs over all residues except one. This gives the required modular product. Every other solution is $f_0$ times a multiplier with coordinates $(1,\beta,\beta^{-1})$, since the first nonzero-frequency coordinate fixes the word. This multiplier group is cyclic of order
$$
 3^{29}-1=2\cdot59\cdot28537\cdot20381027 .
$$
The last two factors are distinct primes. Translations multiply by $z$, of order 59. Exchanging digits one and two negates $\alpha$. These actions preserve all the match counts and the required composition, and give the subgroup of order 118. A representative of each coset therefore has the form
$$
 f_0 A^i B^j,\qquad 0\le i<28537,\quad 0\le j<20381027 .
$$
Here $A,B$ have the indicated distinct prime orders. The [checker](affine59_search.cpp) obtains them by taking $h=1+Z-Z^3$, $v=h(Z)/h(Z^{-1})$ and raising $v$ to $(3^{29}-1)/28537$ and $(3^{29}-1)/20381027$ respectively. It verifies the inverse, the two orders and both primality tests. The value at 1 of these multipliers is one.

Applying a position multiplier which is a power of three fixes $f_0$ and raises each group coordinate to the same power. Reversing positions negates the odd seed and inverts both group coordinates. Negation of the digits absorbs the sign. Thus $(i,j)$ can be replaced by $(\pm3^k i,\pm3^k j)$ with the same sign and $k$. The 28,536 nonzero values of $i$ give 492 orbits of size 58. The checker builds the orbits and verifies their sizes, and $i=0$ adds one more. For each of these **493** representatives all **20,381,027** values of $j$ are tested, including when $i=0$. This deliberately counts extra representatives in that batch. We do not reduce the two coordinates independently.

## Complete scan

Two 59-bit masks encode digits one and two. Their disjointness leaves digit zero implicit. The code multiplies polynomials modulo both three and $Z^{59}-1$ using tables for consecutive groups of five positions. Samples from each batch are cross-checked by ordinary cyclic convolution, and the large generator's powers are checked against repeated squaring. For each candidate first count the two masks, then compare the word with rotations by $1,\ldots,29$. The other lags follow from reversal. The number of mismatches at lag $s$ is the population count of the union of the two masks' differences with their rotations.

| Exact filter passed | Entries left |
|---|---:|
| All batches | 10,047,846,311 |
| Twenty digit ones | 3,277,295,433 |
| Also twenty digit twos | 1,232,659,137 |
| 19 matches at lag 1 | 409,014,848 |
| Every lag through 5 | 4,953,590 |
| Every lag through 10 | 20,536 |
| Every lag through 15 | 86 |
| Every lag through 18 | 3 |
| Every lag through 19 | 1 |
| Every lag through 20 | **0** |

These are work counts for the 493 batches, including the extra representatives. At $(i,j)=(214,16929642)$ and $(497,18548277)$ lag 19 has 22 matches. At $(793,15045625)$ lag 20 has 22 matches. The [independent polynomial calculation](affine59_control.py) reconstructs all three from the group coordinates. The [short replay](fhs59.py) checks their binary masks and their first failing lags directly.

The [prior-art search](affine59-literature.md) found the general Lempel–Greenberger lower bound and a length-59 ternary construction with 28 agreements. It found no prior result fixing the minimum peak at these parameters. Priority remains unconfirmed.

## Attainment and replay

The following word has counts $(19,20,20)$. Its 58 nonzero shifts give 17 matches four times, 18 matches eight times, 19 matches thirty times and 20 matches sixteen times.

~~~text
02101011101222011210211022201012212010000221220222120110001
~~~

This is an explicit ternary frequency-hopping sequence attaining the proved peak 20. The word came from a local swap search. The upper bound relies only on enumerating its 58 shifts. It does not give a Legendre pair.

From this directory run

~~~sh
python3 -B fhs59.py
python3 -IB affine59_control.py
c++ -O3 -std=c++17 -pthread -Wall -Wextra affine59_search.cpp -o /tmp/affine59
/tmp/affine59 --controls | shasum -a 256
/tmp/affine59 0 493 20381027 5
~~~

The two control calculations agree on the SHA-256 digest `7722616794487f7cbc4ccf635ecdd735eae8350f1fa2e2c94c157b5f36429954` for 384 complete records. The Python implementation multiplies ordinary polynomials modulo $\Phi_{59}$, restores the principal coordinate, and compares literal digits at every shift. The full C++ command checks every counter above, plus all intermediate lags, and uses roughly 312 MiB for the large factor's powers. The four arguments are the first and excluded last batch, the size of the prefix of the large factor, and the number of worker threads. A prefix is useful for debugging. Only the full interval certifies the exclusion. The full run was reproduced locally with pinned counters. This is a computational proof subject to independent review.
