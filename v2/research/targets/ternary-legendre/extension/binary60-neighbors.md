# The bordered extension of Conway and Sloane’s $D_{12a}$

The reciprocal binary $[60,30,10]$ code is permutation-equivalent to the Brualdi–Pless shadow extension of the named $[58,29,10]$ code $D_{12a}$. The code’s full permutation automorphism group is dihedral of order 58. An extremal code two neighbor steps away would have to use a first hyperplane whose defining coset has minimum weight at least 6, and its intersection with the original code would have to contain a singly-even word. The existence of such an endpoint remains open here. [Exact matrix check](binary60-neighbors.py) · [Finite neighbor check](binary60-neighbors.cpp)

## The coordinate identification

Conway and Sloane give the pure double-circulant matrix $[I_{29}\mid R]$ for $D_{12a}$ by its hexadecimal circulant first row `2DD1D3`. It has weight 13. Write $J_{29}$ for the all-ones matrix and $j$ for the all-ones word of length 29. In systematic coordinates $(q,A\mid p,B)$ the 60-point generator is $[I_{30}\mid S]$ with

$$
 S=\begin{pmatrix}0&j\\j^t&R+J_{29}\end{pmatrix}.
$$

This is the standard bordered form of the Brualdi–Pless extension in Gulliver and Harada, Theorem 2.1 and Lemma 2.2. The $D_{12a}$ rows have weight 14, hence the parity of the number of rows in a sum gives half its weight modulo two. The even sums receive tails $00$, the odd sums receive $11$, and the two shadow cosets receive $01,10$. This identifies the length-60 construction of this specific named code. The sources checked supply $D_{12a}$ as the length-58 name. Conway and Sloane’s separate length-60 entry $D_{13}$ has distance 12. [Conway and Sloane, Table II, p. 1327](https://neilsloane.com/doc/Me158.pdf#page=9) · [Gulliver and Harada, pp. 142–144](https://doi.org/10.1023/A:1008276604233)

The minimum and its multiplicity also follow from the published enumerators. Conway and Sloane assign $(\beta,\gamma)=(0,58)$ in their length-58 formula to $D_{12a}$. Its weight-10 and weight-12 coefficients are 203 and 3,248. Its shadow begins in weight 9 with multiplicity 58 and has 23,548 words of weight 13. In the extension the weight enumerator is $W_{D_0}+y^2W_{D_2}+yW_{\rm shadow}$, where $D_2$ is the singly-even coset of $D_0$ in $D_{12a}$. Thus the first three nonconstant coefficients at length 60 are 58 at weight 10, 3,451 at weight 12, and 23,548 at weight 14. [Conway and Sloane, length-58 enumerators, pp. 1326–1327](https://neilsloane.com/doc/Me158.pdf#page=8) · [Gulliver and Harada, Theorem 2.1](https://doi.org/10.1023/A:1008276604233)

Use coordinates $(A,B,p,q)$ for the displayed permutation, indexing from zero and taking bit $i$ to be the $i$th circulant coefficient. Reversing the cyclic indexing on both blocks gives the equivalent opposite row convention. In the reciprocal input the 29 pairs occupy positions $k-1,29+k-1$, $1\le k\le29$, with final coordinates $p,q$ for the center and augmentation. For $0\le i<29$, put $s=4^i\bmod59$ in $1,\ldots,58$ and $k=\min(s,59-s)$. Select the two old pair positions in their original order for $s\le29$ and reversed order otherwise. Write them into the new positions $A_{20i},B_{20i+8}$ with subscripts modulo 29. Leave the two tails in order. For each original basis row the checker applies this permutation and the systematic reordering. The original and published-border matrices each have rank 30, and their stacked rank is exactly 30. The reciprocal binary source audited has SHA-256 `8c88c9fde5b5ce48f5bcc71f6c88c75a8d5ca9b37a486d864adc893508642c02`. [Reciprocal binary generator](binary60.py) · [Permutation and full-span verification](binary60-neighbors.py)

## The full group and the three order-29 extremal codes

The simultaneous cyclic shift on $A,B$, together with $(A_i,B_i,p,q)\mapsto (B_{-i},A_{-i},q,p)$, gives a dihedral group of order 58. Both generator permutations are checked on the full code. To bound its order from above, form the bipartite incidence graph on the 60 coordinates and the 58 minimum words, with an edge when the word has a 1 in that coordinate. The two tails have degree 29 and the other coordinates have degree 9. With ordinary coordinate 0 distinguished, repeatedly refine the vertex classes by previous class and by the multiset of neighbor classes. The numbers of classes are $3,5,10,27,67,106,118$. Every vertex is then distinguished, so the point stabilizer is trivial. The orbit of an ordinary coordinate has size at most 58, which proves the upper bound. In particular the code admits no element of order 15. A pure double-circulant length-60 code admits a simultaneous shift of order 30. The same group-order obstruction also excludes equivalence to the four-circulant $[60,30,10]$ codes classified by Harada, all of which admit the simultaneous shift on four blocks of length 15. [Complete shortest-word and refinement check](binary60-neighbors.py) · [Harada, Section 3](https://arxiv.org/pdf/1706.01694)

The order-29 classification by Bouyuklieva, de la Cruz and Villar lists three inequivalent binary **extremal** codes, and gives a structural description also covering the present distance-10 code. Fix the actual labeled permutation $\sigma$ with two 29-cycles and two singleton cycles. The ambient split by the projector $1+\sigma+\cdots+\sigma^{28}$ is orthogonal. Its fixed space has dimension 4 with the ordinary binary dot product on four compressed coordinates, since each orbit is odd. A self-dual invariant code splits into a two-dimensional self-dual fixed part and a 28-dimensional nonfixed part. Since ${\rm ord}_{29}(2)=28$, that nonfixed part is one irreducible module inside the direct sum of two copies of this module. Distinct such submodules meet only in zero. [Order-29 classification, Theorems 1, 2 and 6 and Lemma 3](https://www.mdpi.com/2227-7390/10/5/748)

If another code shares the nonfixed part of our code, its only choices are the three self-dual $[4,2]$ fixed parts, the matchings of the two long cycles and the two tails. They yield our code, its tail swap and a code containing the isolated tail pair of weight 2. Thus an extremal code invariant under the same labeled permutation meets ours in at most two dimensions. Its fixed matching cannot pair the tails together, and a tail swap, which commutes with $\sigma$, can align its matching with ours. The intersection then has dimension exactly two. As a direct example the matrix from the `3EF6B77` entry for $D_{13}$ in Conway and Sloane’s table has stacked rank 58 with ours in the indicated orientation. Its systematic word `0xe084a4440000003` has weight 12, and an exact short-word check excludes every weight through 10. This gives labeled codimension distance 28. The bound uses a common labeled order-29 permutation. [Table II](https://neilsloane.com/doc/Me158.pdf#page=9) · [Matrix and distance check](binary60-neighbors.py)

## An obstruction from the subtracted code

Write $C$ for the bordered code and $H=C_0$ for its doubly-even subcode. The two tail coordinates agree exactly on $H$. Indeed, both their difference and half the weight are linear functionals on the self-orthogonal code, and they equal 1 on every minimum word, whose span has dimension 30. Subtracting the two tails on $H$ gives $D_{12a}$. More explicitly its words are $(w,f(w),f(w))$ with $w\in D_{12a}$ and $f(w)$ the parity of the first 29-coordinate block.

Let $e$ have ones on the two tails alone. The three self-dual extensions of $H$ are $C$, its tail swap and $M=H+\langle e\rangle=D_{12a}\oplus\langle11\rangle$. They are distinct. Swapping the unequal tails of a minimum word adds $e$, which lies outside $C$. To obtain an extremal neighbor of $C$, its intersection hyperplane would need a defining linear functional equal to 1 on every weight-10 word. Those words span all 30 dimensions, so the sole possible hyperplane is $H$, and its two alternative extensions have distances 10 and 2. Permuting the tails gives the same conclusion for the other distance-10 code. [Base neighbor check](binary60.py)

The decomposable code $M$ also has no extremal neighbor. An eligible intersection hyperplane misses $e$, so is the graph $(w,g(w),g(w))$ of a linear functional on $D_{12a}$. To keep weight-10 words out of the graph, $g$ must be 1 on every weight-10 word of $D_{12a}$. There are exactly 203 and their span has dimension 29. The first-block parity works on all 203 and therefore is the unique such functional. Its graph is $H$, whose three extensions have already been determined. The counts follow by enumerating words $(a,aR)$ with ${\rm wt}(a)\le5$ and then using the transpose $R^t=R^{-1}$ to enumerate the other half. Any word of weight at most 10 occurs in at least one direction. [Short-word replay](binary60-neighbors.py)

Suppose an extremal self-dual endpoint $N$ at distance two from $C$ has $D=C\cap N\subseteq H$. Here distance means the codimension of the intersection, so $D$ has dimension 28. Choose $s\in H\setminus D$ and put $L=N\cap s^\perp$. Since $s\notin N=N^\perp$, $L$ has dimension 29. The code $K=L+\langle s\rangle$ is self-dual, neighbors $N$, and contains $H=D+\langle s\rangle$. It cannot be $C$, which meets $N$ in only 28 dimensions. Its other two choices are the swapped code and $M$, both of which have no extremal neighbor. Consequently any distance-two extremal endpoint must meet $C$ in a subcode containing a word of weight 2 modulo 4.

## All first hyperplanes with a weight-two or weight-four representative

A neighbor meets $C$ in $H_v=C\cap v^\perp$. Its defining even vector is determined up to the coset $v+C$. For $0<{\rm wt}(v)\le4$ every such coset has a unique representative of weight at most 4 since $C$ has distance 10. Also $v\notin C$. The two self-dual neighbors through $H_v$ are

$$
 M_0=\{w+(w\cdot v)v:w\in C\},\qquad M_1=H_v+\langle v\rangle .
$$

For $M_0$, any word of weight at most 10 comes from $w\in C$ of weight at most 14 by the triangle inequality. For $M_1$, its short words are $w$ and $w+v$ of weight at most 10 for $w\in H_v$ of weight at most 14, including $w=0$. The exact source shell has 58 words of weight 10, 3,451 of weight 12 and 23,548 of weight 14, and is generated in both systematic directions up to input weight 7.

For either intermediate $M$, work in 30 input bits for a generator of $M$. A possible second hyperplane is the kernel of a functional $f$ equal to 1 on every word of $M$ with nonzero weight at most 10 and equal to zero on the all-ones word. The latter is necessary for any binary self-dual endpoint. For $M_0$ use the input labels of $w$ unchanged by the transvection. For $M_1$, choose a source row $u$ with $u\cdot v=1$. The linear bijection $w\mapsto w+(w\cdot v)(u+v)$ fixes $H_v$ and sends $u$ to $v$, giving labels to both cosets. Inconsistent systems reject the intermediate. For every solution compute an ambient $z$ inducing $f$ by dot product. It is even because $f(\mathbf1)=0$. The two extensions other than $M$ are obtained by adjoining $z$ or $z+m$ to the kernel, for any $m\in M$ with $f(m)=1$. Reduce each generator to systematic form and certify a short word by testing both information sets. The search implements these steps with exact binary arithmetic.

| Weight of $v$ | Labeled vectors | Dihedral orbits | First neighbors tested | First neighbors admitting a possible hyperplane | Possible hyperplanes | Second extensions tested | Extremal |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1,770 | 46 | 92 | 62 | 62 | 124 | 0 |
| 4 | 487,635 | 8,625 | 17,250 | 4,500 | 4,500 | 9,000 | 0 |

Burnside’s lemma separately gives the two orbit counts. The 28 nonidentity rotations each fix just the tail pair at weight 2 and nothing at weight 4. Each of the 29 reflections pairs all 60 coordinates and fixes 30 and $\binom{30}{2}=435$ words at those weights. In a positive control, start from the known $D_{13}$, form each of its two intermediate codes using the same fixed weight-four vector, plant its original intersection hyperplane, and recover the original $D_{13}$ code by equality of generator spans in both cases. The census excludes every two-step path whose first functional has an even coset representative of weight at most four. Larger coset minima and general singly-even intersections remain unclassified. [Complete single-threaded census](binary60-neighbors.cpp)

## Weight-six representatives fixed by a reflection

For a fixed reflection the 60 coordinates split into 30 transposed pairs. Its weight-six fixed vectors are unions of three of these pairs, giving 4,060 vectors. The 29 reflections are conjugate. A weight-six vector cannot be fixed by two distinct reflections, since their product is a nontrivial rotation and only the two tails lie outside its 29-cycles. The 4,060 vectors therefore give exactly one representative per dihedral orbit of vectors in this subclass. Different vectors can still give the same hyperplane.

For a representative $v$, its 30 inner products with the original systematic rows give its syndrome. This identifies its entire coset $v+C$. None of the examined syndromes comes from a vector of weight 0, 2 or 4. Taking the least syndrome over all dihedral images removes 350 repeated hyperplane orbits, leaving 3,710. The same second-step test uses the extended source shell through weight 16, containing another 336,081 words. Of the 7,420 first neighbors, 3,092 admit a total of 3,094 possible hyperplanes. Each of the 6,188 second extensions has a nonzero word of weight at most 10.

Consequently a first coset of minimum six on a two-step path to an extremal code must have every weight-six representative moved by every reflection of the original code. An involution could preserve a coset while permuting its minimum representatives without fixed points. This computation concerns the representatives themselves. [Optional reflection-fixed census](binary60-neighbors.cpp)

Run from this directory.

```sh
python3 -IB binary60-neighbors.py --permutation
c++ -O3 -std=c++17 binary60-neighbors.cpp -o /tmp/binary60-neighbors
/tmp/binary60-neighbors
/tmp/binary60-neighbors --fixed-six
```
