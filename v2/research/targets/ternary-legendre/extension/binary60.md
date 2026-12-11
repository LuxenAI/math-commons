# A binary length-60 code from the period-59 obstruction

The [reciprocal-difference code](reciprocal59-code.md) has a binary self-dual image with parameters **[60,30,10]**. Exactly 58 words have minimum weight. They span the code, and no binary self-dual neighbor has greater minimum distance. This connects the difference obstruction to a concrete coding-theory example. The binary minimum and the minimum number of changed positions in a possible ternary pair measure different things.

## Binary coordinates and self-duality

Keep the center $c=D_0$ and primitive factor fixed as in the census. For $1\le j\le29$, write
$$
 D_j=u_j\omega+v_j\omega^2,\qquad D_{-j}=v_j\omega+u_j\omega^2 .
$$
The extra binary coordinate is $s=D(1)=c+\sum_j(u_j+v_j)$. The binary word is $(u_1,\dots,u_{29},v_1,\dots,v_{29},c,s)$. Its 30-dimensional linear span follows from the injective change of coordinates on the centered code. Dilation by four acts as a permutation of order 29, with two 29-cycles and two fixed coordinates.

For two words $D,E$, consider $D(Z)E(Z^{-1})$ modulo $Z^{59}-1$. Inversion exchanges the two primitive factors over $\mathbb F_4$, since $-1$ is a nonsquare modulo 59. The product vanishes on both factors, and its value at 1 is $s_Ds_E$. Hence the product equals $s_Ds_E J$. Equating its constant coefficient gives
$$
 c_Dc_E+\sum_{j=1}^{29}\mathrm{Tr}_{4/2}(D_j E_j)=s_Ds_E .
$$
The basis $\omega,\omega^2$ is orthonormal for this trace pairing. After adding the center and the last coordinate, every two binary words are orthogonal. Dimension 30 now proves self-duality.

## The minimum and its neighbors

A nonzero field-coordinate pair costs at least one binary bit. Consequently any binary word of weight at most 10 must come from a centered word of full support weight $c+2k\le20$, where $k$ counts nonzero position pairs. The [verified short-orbit catalog](reciprocal59-code-data.txt) covers this range. Exactly one orbit of centered weight 14 and one of weight 15 give binary weight 10. Both have 29 members. There is no smaller positive binary weight. The [checker](binary60.py) expands the two orbits and verifies that all 58 binary words have exactly one of the final two coordinates set. Their binary rank is 30.

Now let $C'$ be any binary self-dual neighbor of this code $C$, so $K=C\cap C'$ has dimension 29. To improve the minimum distance, $K$ must avoid every weight-10 word. Its defining linear functional on $C$ must then be 1 on all 58. Since they span $C$, there is at most one such functional. The preceding coordinate check exhibits it as $c+s$. Thus $K=\{c=s\}$.

The quotient $K^\perp/K$ has binary dimension two, so there are just three one-dimensional choices. One gives $C$. Exchanging the last two coordinates gives a second self-dual code containing $K$ and having the same minimum 10. It is distinct, since otherwise $C$ would contain the difference of a minimum word and its transposition, a word of weight two. The third code contains the sum of the final two unit vectors and has minimum two. Thus **no self-dual neighbor of $C$ has minimum distance 12 or more**, even if the neighbor does not preserve the order-29 symmetry.

## Relation to published work and replay

Binary self-dual [60,30,10] codes were studied previously. [Harada's classification](https://arxiv.org/abs/1706.01694) includes 113 inequivalent four-circulant examples with these parameters and examines neighbors of binary length-60 codes. [Theorem 6 of Bouyuklieva, de la Cruz and Villar](https://www.mdpi.com/2227-7390/10/5/748) classifies the three extremal binary [60,30,12] codes admitting an order-29 automorphism. The code here has minimum 10. An [explicit coordinate permutation and independent neighbor calculation](binary60-neighbors.md) identify this particular code as the Brualdi–Pless shadow extension of Conway and Sloane’s $D_{12a}$. Their published weight formulas already imply its 58 minimum words. Its full permutation automorphism group is dihedral of order 58. The same calculation excludes all two-step paths to a distance-12 code whose first hyperplane has a weight-two or weight-four representative, and those with a reflection-fixed weight-six representative.

Run `python3 -IB binary60.py` for the generator, minimum-word span and neighbor checks. For a second measurement of the distance, the following optional single-thread traversal visits all $2^{30}$ binary words and reproduces the [complete weight table](binary60-counts.txt).

```sh
D=$(mktemp -d)
python3 -IB binary60.py --basis "$D/basis"
c++ -std=c++17 -O3 -Wall -Wextra binary60-count.cpp -o "$D/count"
"$D/count" < "$D/basis" > "$D/weights"
cmp "$D/weights" binary60-counts.txt
```
